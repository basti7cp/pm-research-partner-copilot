"""FIX-03 regression tests; all inputs synthetic, no external search."""
import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from helpers import approved_case, catalog_fixture, empty_research
from contracts import Problem
from helpers import derive_fixture_final as derive_final
from quality_report import render_completion
from storage import read_json, write_json_atomic, sha256_file

ROOT = Path(__file__).resolve().parents[1]


class CompletionGateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rd = Path(tmp.name)
        self.run, self.research, self.review = approved_case()
        self.catalog = catalog_fixture()
        self.cat_path = self.rd / "catalog.json"
        write_json_atomic(self.cat_path, self.catalog)
        original = self.rd / "original.csv"
        original.write_text("synthetic original", encoding="utf-8")
        self.run["baseline_sha256"] = sha256_file(original)
        self.run["catalog_ref"] = {"path": str(self.cat_path), "sha256": sha256_file(self.cat_path)}
        self.registry = self.rd / "baselines.json"
        write_json_atomic(self.registry, {"schema_version": "1.0", "baselines": [{
            "baseline_id": self.run["baseline_id"], "route_id": "ethernet",
            "as_of": self.run["baseline_as_of"], "original_path": str(original),
            "original_sha256": self.run["baseline_sha256"], "normalized_path": None,
            "approval_state": "legacy_unreviewed"}]})

    def cmd(self, op, *args, expected=0):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/run_pipeline.py"), op,"--technical-test",
                            "--run-dir", str(self.rd), "--catalog", str(self.cat_path),
                            "--baselines", str(self.registry), *args],
                           capture_output=True, text=True, encoding="utf-8",
                           env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(expected, p.returncode, p.stdout + p.stderr)
        return p.stdout

    def prepare(self, with_review=True):
        write_json_atomic(self.rd / "run.json", self.run)
        self.cmd("init")
        write_json_atomic(self.rd / "research.json", self.research, overwrite=True)
        self.cmd("freeze", "--round", "round-001")
        if with_review:
            receipt = read_json(self.rd / "snapshots/round-001.receipt.json")
            self.review["snapshot_sha256"] = receipt["research_sha256"]
            from helpers import synthetic_review_with_assessments
            write_json_atomic(self.rd / "reviews/round-001.json", synthetic_review_with_assessments(self.run,self.research,self.review))

    def validate(self, expected, strict=True):
        return self.cmd("validate", "--round", "round-001",
                        *(["--require-complete"] if strict else []), expected=expected)

    def test_complete(self):
        self.prepare()
        self.assertIn("Completion Gate: COMPLETE", self.validate(0))
        self.cmd("build", "--round", "round-001")

    def test_unstarted(self):
        self.research = empty_research(self.run, self.catalog)
        self.prepare(False)
        s = self.validate(2)
        self.assertIn("Completion Gate: INCOMPLETE", s)
        self.assertIn("nicht begonnen: 1", s)
        self.assertIn("Bearbeitungsfortschritt: 0.0 %", s)

    def test_partial_review(self):
        self.review["decisions"] = []
        self.research["coverage"][0]["review_state"] = "in_review"
        self.prepare()
        self.assertIn("in Prüfung / Abschluss offen: 1", self.validate(2))

    def test_legacy_validate_unchanged(self):
        self.prepare(False)
        self.assertIn("Completion Gate: INCOMPLETE", self.validate(0, strict=False))

    def test_technical_error_precedes_incomplete(self):
        self.prepare(False)
        p = self.rd / "snapshots/round-001.json"
        p.write_bytes(p.read_bytes() + b" ")
        s = self.validate(1)
        self.assertIn("nicht auswertbar", s)
        self.assertNotIn("Completion Gate: COMPLETE", s)

    def test_build_gate_unchanged(self):
        self.prepare(False)
        self.cmd("build", "--round", "round-001", expected=2)
        self.cmd("build", "--round", "round-001", "--allow-partial")
        output = self.rd / "output/round-001"
        self.assertEqual("partial", read_json(output / "manifest.json")["content_release"])
        self.assertIn("Completion Gate: INCOMPLETE", (output / "quality_report.md").read_text(encoding="utf-8"))

    def test_required_reviewer_missing(self):
        self.run["review_policy"] = "independent_required"
        self.prepare()
        self.assertIn("Vorgeschriebene Reviewart nicht erfüllt: ja", self.validate(2))

    def test_criterion_only_incomplete(self):
        self.research["criteria"] = [{"criterion_id": "k1", "candidate_id": "c1", "key": "license_model",
                                      "value": "SYNTHETIC", "unit": None, "evidence_ids": ["e1"],
                                      "provisional_confidence": 95}]
        self.prepare()
        s = self.validate(2)
        self.assertIn("Offene Coverage-IDs: 0", s)
        self.assertIn("Offene verpflichtende Kriterien: 1", s)
        self.assertIn("Completion Gate: INCOMPLETE", s)

    def test_all_open_documented_blocked(self):
        self.research["coverage"][0].update(research_state="blocked", block_reason="synthetic access failure")
        self.prepare()
        s = self.validate(2)
        self.assertIn("Completion Gate: BLOCKED", s)
        self.assertIn("blockiert dokumentiert: 1", s)
        self.assertIn("synthetic access failure", s)

    def test_mixed_open_and_blocked(self):
        self.run["scope"]["principle_ids"].append("pressure")
        extra = empty_research(self.run, self.catalog)["coverage"]
        extra = next(c for c in extra if c["principle_id"] == "pressure")
        self.research["coverage"].append(extra)
        self.research["coverage"][0].update(research_state="blocked", block_reason="synthetic")
        extra["research_state"] = "searching"
        self.prepare()
        s = self.validate(2)
        self.assertIn("Completion Gate: INCOMPLETE", s)
        self.assertIn("blockiert dokumentiert: 1", s)
        self.assertIn("in Recherche: 1", s)

    def test_progress_count(self):
        self.run["scope"]["principle_ids"].append("pressure")
        extra = next(c for c in empty_research(self.run, self.catalog)["coverage"] if c["principle_id"] == "pressure")
        self.research["coverage"].append(extra)
        self.prepare()
        s = self.validate(2)
        self.assertIn("Vollständig bearbeitete Coverage-IDs: 1", s)
        self.assertIn("Offene Coverage-IDs: 1", s)
        self.assertIn("Bearbeitungsfortschritt: 50.0 %", s)

    def test_strict_gate_read_only(self):
        self.prepare()
        paths = [self.rd / "run.json", self.rd / "research.json",
                 self.rd / "snapshots/round-001.json", self.rd / "reviews/round-001.json"]
        before = [p.read_bytes() for p in paths]
        self.validate(0)
        self.assertEqual(before, [p.read_bytes() for p in paths])
        self.assertFalse((self.rd / "output").exists())

    def test_missing_snapshot_context_does_not_invent_blockers(self):
        self.research["coverage"][0].update(research_state="blocked", block_reason="synthetic")
        f, problems = derive_final(self.run, self.research, self.review, self.catalog)
        # Legacy final without additive FIX-06 metadata.
        for key in ("work_state","research_state","review_state","block_reason"):
            f["cells"][0].pop(key,None)
        s = "\n".join(render_completion(f, problems))
        self.assertIn("Completion Gate: INCOMPLETE", s)
        self.assertIn("Arbeitszustand unbekannt: 1", s)

    def test_error_report_no_false_completion(self):
        s = "\n".join(render_completion(None, [Problem("E_SCHEMA", "root", "synthetic")]))
        self.assertIn("nicht auswertbar", s)
        self.assertNotIn("Bearbeitungsfortschritt:", s)
