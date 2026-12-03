import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/request-definition/request.json"


class RequestDefinitionTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "data/runs").mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=ROOT / "data/runs")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.request = json.loads(EXAMPLE.read_text())
        self.save()

    def save(self):
        self.request["run_id"] = self.directory.name
        (self.directory / "request.json").write_text(json.dumps(self.request))

    def cli(self, op, *args, expected=0):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/run_pipeline.py"),
                                 op, "--run-dir", str(self.directory), "--run-id", self.directory.name, *args],
                                capture_output=True, text=True)
        self.assertEqual(expected, result.returncode, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result

    def read(self, name):
        return json.loads((self.directory / name).read_text())

    def test_subset_preview_then_initialize(self):
        self.cli("define", "--check-only")
        self.assertFalse((self.directory / "run.json").exists())
        self.cli("define")
        run = self.read("run.json")
        self.assertEqual("request", run["parameter_sources"]["scope.company_ids"])
        self.assertEqual("original-01", run["baseline_id"])
        self.cli("define", expected=1)
        self.assertEqual(run, self.read("run.json"))
        self.cli("init")
        self.assertEqual(["krohne|coriolis|ethernet_apl"],
                         [x["coverage_id"] for x in self.read("research.json")["coverage"]])

    def test_recheck_binding_before_init(self):
        self.cli("define")
        self.request["language"] = "en"
        self.save()
        self.cli("init", expected=1)
        self.assertFalse((self.directory / "research.json").exists())

    def test_verification_defaults(self):
        del self.request["scope"]
        self.request["route_id"] = "verification"
        paths = self.request["read_paths"]
        paths[paths.index("prompts/masters/ethernet.md")] = "prompts/masters/verification.md"
        self.save()
        self.cli("define")
        run = self.read("run.json")
        self.assertEqual("original-02", run["baseline_id"])
        self.assertEqual(["verification"], run["scope"]["technology_ids"])
        self.assertEqual("config/catalog.json", run["parameter_sources"]["scope.principle_ids"])
        self.cli("init")
        self.assertEqual(96, len(self.read("research.json")["coverage"]))

    def test_reject_invalid_request_without_writing(self):
        for changes in ({"baseline_id": "original-02"}, {"baseline_as_of": "2020-01-01"},
                        {"current_as_of": "2025-01-01"}, {"read_paths": []},
                        {"scope": {"technology_ids": ["verification"]}},
                        {"scope": {"company_ids": ["krohne", "krohne"]}},
                        {"scope": {"principles": ["vortex"]}}, {"language": "fr"}):
            with self.subTest(changes=changes):
                self.request = json.loads(EXAMPLE.read_text()) | changes
                self.save()
                self.cli("define", expected=1)
                self.assertFalse((self.directory / "run.json").exists())

    def test_assigned_id_required_before_operational_write(self):
        self.cli("define", "--run-id", "different-run", expected=1)
        self.assertFalse((self.directory / "run.json").exists())
        self.cli("define")
        self.cli("init", "--run-id", "different-run", expected=1)
        self.assertFalse((self.directory / "research.json").exists())
        self.cli("init", "--technical-test", expected=1)

    def test_legacy_inspection_requires_no_live_rules(self):
        path = self.directory / "run.json"
        path.write_text(json.dumps({"run_id": "old-run", "execution_context": {}}))
        result = subprocess.run([sys.executable, str(ROOT / "scripts/run_pipeline.py"), "inspect",
                                 "--run-dir", str(self.directory)], capture_output=True, text=True, check=True)
        self.assertEqual("damals nicht erfasst", json.loads(result.stdout)["provenance"])
        self.cli("freeze", "--round", "round-001", expected=1)
