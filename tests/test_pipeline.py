import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_apl_separation import check
from common import load_yaml, read_csv
from compare_matrices import compare
from validate_matrix import validate
from xlsx_reader import read_workbook


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_csv("data/input/matrix_new.csv")
        cls.project = load_yaml("config/project.yaml")

    def test_current_matrix_is_valid(self):
        self.assertEqual([], validate(self.rows, self.project))

    def test_apl_is_not_inferred_from_poe(self):
        bad = [{"company": "X", "measurement_principle": "Coriolis", "technology": "Ethernet-APL", "status": "verfügbar", "communication_profile": "PoE / PROFINET", "reason": "", "source": "", "product": ""}]
        self.assertTrue(check(bad))
        self.assertEqual([], check(self.rows))

    def test_new_without_period_evidence_is_unclear(self):
        row = dict(self.rows[0])
        row["change_date_evidence"] = ""
        delta = compare([], [row], self.project)
        self.assertEqual("Unklar", delta[0]["delta"])

    def test_generated_workbook_has_required_sheets(self):
        from helpers import approved_case, catalog_fixture
        from helpers import derive_fixture_final as derive_final
        from build_excel import build_report_sheets
        from xlsx_writer import write_xlsx
        run,research,reviews=approved_case()
        final,_=derive_final(run,research,reviews,catalog_fixture())
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "market_intelligence.xlsx"
            write_xlsx(output,build_report_sheets(run,final,[],catalog_fixture()))
            workbook = read_workbook(output)
        self.assertEqual(
            ["Ethernet-APL Matrix", "Quellenverzeichnis", "Delta- und Change-Log", "Management Summary", "Prüfstand"],
            list(workbook),
        )


if __name__ == "__main__":
    unittest.main()

