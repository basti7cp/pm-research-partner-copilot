"""FIX-05: synthetic comparisons; not manufacturer or market evidence."""
import copy
import tempfile
import unittest
from pathlib import Path
from helpers import approved_case, catalog_fixture
from helpers import derive_fixture_final as derive_final
from compare_matrices import compare_final
from build_excel import build_report_sheets
from xlsx_writer import write_xlsx


class DeltaLogicTests(unittest.TestCase):
    def setUp(self):
        self.run,research,reviews=approved_case()
        self.catalog=catalog_fixture()
        reviews["decisions"][0]["historical_checks"]={"baseline_supported":True,"historical_scope_matches":True,
            "historical_evidence_ids":["e1"],"reason":"Synthetic same status at baseline"}
        self.new,_=derive_final(self.run,research,reviews,self.catalog)
        self.old=copy.deepcopy(self.new)
        self.old["current_as_of"]=self.run["baseline_as_of"]
        self.b=self.old["cells"][0]
        self.a=self.new["cells"][0]

    def row(self):
        changes,problems=compare_final(self.old,self.new,self.run)
        self.assertEqual(1,len(changes))
        self.assertFalse(any(p.code.startswith("E_") for p in problems))
        return changes[0],problems

    def assert_unclear(self):
        r,p=self.row()
        self.assertEqual(("unclear","unresolved","unknown"),
                         (r["delta_type"],r["change_cause"],r["market_change"]))
        self.assertIsNone(r["event_date"])
        self.assertEqual([],r["evidence_ids"])
        self.assertIn("W_DELTA_UNCLEAR",{v.code for v in p})

    def no_info(self,c):
        c.update(final_status="no_info",complete=True,historical_state="not_applicable",
                 approved_candidate_ids=[],approved_profiles=[],products=[])

    def event(self,kind="availability_start"):
        self.new["evidence"][0].update(temporal_basis="dated_event",event_type=kind,
                                      event_date="2026-10-01",supports_fields=["status","event_date"])
        self.a["products"][0].update(historical_state="open",historical_claim=None,historical_evidence_ids=[],event_evidence_ids=["e1"])
        self.a["historical_state"]="open"
        if kind=="availability_start":
            self.b["products"][0].update(claim_status="planned",approved_profiles=[])
        else:
            self.a["products"][0].update(claim_status="not_available",negative_scope="category",approved_profiles=[])

    def test_both_null(self):
        self.b.update(final_status=None,complete=False)
        self.a.update(final_status=None,complete=False)
        self.assert_unclear()

    def test_null_to_known(self):
        self.b.update(final_status=None,complete=False)
        for status in ("available","planned","not_available","no_info"):
            with self.subTest(status=status):
                self.a["final_status"]=status
                self.assert_unclear()

    def test_known_to_null(self):
        self.a.update(final_status=None,complete=False)
        for status in ("available","planned","not_available","no_info"):
            with self.subTest(status=status):
                self.b["final_status"]=status
                self.assert_unclear()

    def test_incomplete_either_side_same_status(self):
        for old_complete,new_complete in ((False,True),(True,False),(False,False)):
            with self.subTest(old=old_complete,new=new_complete):
                self.b["complete"]=old_complete
                self.a["complete"]=new_complete
                self.assert_unclear()

    def test_incomplete_positive_with_dated_event(self):
        self.b["final_status"]="planned"
        self.a["complete"]=False
        self.event()
        self.assert_unclear()
        self.assertEqual("available",self.row()[0]["new_value"]["final_status"])

    def test_missing_complete_field(self):
        self.b.pop("complete")
        self.assert_unclear()

    def test_nonboolean_complete_not_accepted(self):
        self.a["complete"]=1
        self.assert_unclear()

    def test_known_identical_complete(self):
        r,p=self.row()
        self.assertEqual("unchanged",r["delta_type"])
        self.assertNotIn("W_DELTA_UNCLEAR",{v.code for v in p})

    def test_both_no_info_complete(self):
        self.no_info(self.b)
        self.no_info(self.a)
        r,_=self.row()
        self.assertEqual(("unchanged","unresolved","unknown"),
                         (r["delta_type"],r["change_cause"],r["market_change"]))

    def test_both_no_info_incomplete(self):
        self.no_info(self.b)
        self.no_info(self.a)
        self.a["complete"]=False
        self.assert_unclear()

    def test_known_to_no_info(self):
        self.no_info(self.a)
        for status in ("available","planned","not_available"):
            with self.subTest(status=status):
                self.b["final_status"]=status
                self.assert_unclear()

    def test_no_info_to_historically_supported_claim(self):
        self.no_info(self.b)
        r,_=self.row()
        self.assertEqual(("changed","baseline_correction","no"),
                         (r["delta_type"],r["change_cause"],r["market_change"]))

    def test_dated_launch_complete(self):
        self.b["final_status"]="planned"
        self.a["historical_state"]="open"
        self.event()
        r,_=self.row()
        self.assertEqual(("new","market_event","yes"),
                         (r["delta_type"],r["change_cause"],r["market_change"]))

    def test_dated_discontinuation_complete(self):
        self.a["final_status"]="not_available"
        self.event("discontinuation")
        r,_=self.row()
        self.assertEqual(("removed","market_event","yes"),
                         (r["delta_type"],r["change_cause"],r["market_change"]))

    def test_scope_expansion_and_reduction_not_market_change(self):
        extra=copy.deepcopy(self.a)
        extra.update(coverage_id="krohne|pressure|ethernet_apl",
                     principle_id="pressure",complete=False,final_status=None,
                     approved_candidate_ids=[],approved_profiles=[],products=[])
        self.new["scope"]["principle_ids"].append("pressure")
        self.new["cells"].append(extra)
        for old,new in ((self.old,self.new),(self.new,self.old)):
            with self.subTest(direction=len(new["cells"])):
                rows,p=compare_final(old,new,self.run)
                self.assertFalse(any(v.code.startswith("E_") for v in p))
                r=next(r for r in rows if r["coverage_id"]==extra["coverage_id"])
                self.assertEqual(("changed","scope_change","no"),
                                 (r["delta_type"],r["change_cause"],r["market_change"]))

    def test_missing_in_scope_still_error(self):
        self.new["cells"]=[]
        rows,p=compare_final(self.old,self.new,self.run)
        self.assertIn("E_SCOPE_MISSING",{v.code for v in p})
        self.assertFalse(any(r["delta_type"]=="removed" for r in rows))

    def test_excel_keeps_unclear_and_excludes_unchanged(self):
        self.b.update(final_status=None,complete=False)
        unclear,_=self.row()
        self.old["cells"][0]=copy.deepcopy(self.a)
        unchanged,_=self.row()
        sheets=build_report_sheets(self.run,self.new,[unclear,unchanged],self.catalog)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.xlsx"
            write_xlsx(p,sheets)
            import openpyxl
            w=openpyxl.load_workbook(p,data_only=True)
            try:
                rows=list(w["Delta- und Change-Log"].values)
                self.assertEqual(2,len(rows))
                row=dict(zip(rows[0],rows[1]))
                self.assertEqual((unclear["coverage_id"],"Unklar","Ungeklärt","Unklar"),tuple(row[k] for k in ("Coverage-ID","Delta","Änderungsursache","Marktänderung")))
            finally:w.close()

    def test_complete_cell_in_partial_run_remains_comparable(self):
        self.new.update(coverage_complete=False,content_release="partial")
        r,_=self.row()
        self.assertEqual("unchanged",r["delta_type"])
