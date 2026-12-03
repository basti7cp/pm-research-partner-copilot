from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from helpers import approved_case, catalog_fixture, synthetic_review_with_assessments
from review_state import derive_final
from restrictions import capability_record, check_artifact_paths, check_run_path, review_attested
from storage import sha256_file


class RestrictionTests(unittest.TestCase):
    def test_unknown_capabilities_and_invalid_basis(self):
        self.assertEqual("unchecked", capability_record({})["web"]["state"])
        with self.assertRaises(ValueError):
            capability_record({"capabilities": {"web": {"state": "available", "basis": ""}}})

    def test_both_routes_require_documented_visual_access(self):
        for tech in ("ethernet_apl", "verification"):
            run, snapshot, review = approved_case(tech)
            run["restrictions_version"] = 1
            verification = tech == "verification"
            if verification:
                run["route_id"] = "verification"
            review = synthetic_review_with_assessments(run, snapshot, review)
            source = snapshot["sources"][0]
            evidence = snapshot["evidence"][0]
            source["url"] = "https://example.invalid/manual.pdf"
            evidence.update(pdf_visual_check="passed", access_method="text_only", view_basis="table 2")
            with self.subTest(tech=tech):
                final, _ = derive_final(run, snapshot, review, catalog_fixture())
                self.assertIsNone(final["cells"][0]["final_status"])
                evidence["access_method"] = "page_view"
                final, _ = derive_final(run, snapshot, review, catalog_fixture())
                self.assertEqual("available", final["cells"][0]["final_status"])

    def test_redirected_output_and_wrong_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "output").symlink_to(directory.parent, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "E_RUN_PATH"):
                check_artifact_paths(directory, "round-001")
            with self.assertRaisesRegex(ValueError, "E_RUN_PATH"):
                check_run_path(directory, "other-run")

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH required for signed-review acceptance")
    def test_detached_signature_binds_reviewer_run_round_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rd = base / "run"
            (rd / "reviews").mkdir(parents=True)
            (rd / "run.json").write_text("{}")
            run = {"execution_context": {"researcher_identity": "author"}}
            review = {"reviewer_identity": "alice", "review_kind": "human"}
            key = base / "key"
            subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",str(key)],check=True)
            key.chmod(0o600)  # OpenSSH requires an owner-only private key.
            trust = base / "allowed_signers"
            trust.write_text("human/alice " + key.with_suffix(".pub").read_text())
            message = rd / "reviews/round-001"
            message.write_bytes(f"{sha256_file(rd/'run.json')} round-001 abc\n".encode())
            subprocess.run(["ssh-keygen","-q","-Y","sign","-n","pm-research-review","-f",str(key),str(message)],check=True)
            with patch("restrictions.TRUST_FILE",trust):
                self.assertTrue(review_attested(run,rd,"round-001",review,"abc"))
                self.assertFalse(review_attested(run,rd,"round-001",review,"changed"))
                self.assertFalse(review_attested(run,rd,"round-002",review,"abc"))
                review["reviewer_identity"] = "author"
                self.assertFalse(review_attested(run,rd,"round-001",review,"abc"))

    def test_external_review_requires_confirmation(self):
        run, snapshot, review = approved_case()
        run.update(restrictions_version=1, review_policy="independent_required")
        review["review_kind"] = "human"
        review = synthetic_review_with_assessments(run, snapshot, review)
        final, problems = derive_final(run,snapshot,review,catalog_fixture())
        self.assertIn("W_REVIEW_ORIGIN", [p.code for p in problems])
        self.assertFalse(final["coverage_complete"])
