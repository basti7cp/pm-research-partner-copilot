"""FIX-06 regression tests; synthetic fixtures, no market evidence."""
import copy
import unittest
from helpers import approved_case, catalog_fixture, empty_research
from contracts import validate_contract
from helpers import derive_fixture_final as derive_final
from build_excel import build_report_sheets, _stand
from quality_report import render_completion
from compare_matrices import compare_final


class OpenStatusTests(unittest.TestCase):
    def setUp(self):
        self.run,self.r,self.v=approved_case()
        self.cat=catalog_fixture()

    def result(self):
        return derive_final(self.run,self.r,self.v,self.cat)

    def cell(self):
        f,p=self.result()
        self.assertFalse(any(x.code.startswith("E_") for x in p),str(p))
        return f["cells"][0]

    def empty(self):
        self.r=empty_research(self.run,self.cat)
        self.v.update(decisions=[],not_started=True)

    def no_info(self):
        c=self.r["coverage"][0]
        self.r["candidates"]=[]
        self.r["evidence"]=[]
        c.update(candidate_ids=[],provisional_status="no_info")
        self.r["searches"][0].update(outcome="no_sufficient_evidence",result_source_ids=[])
        self.v["decisions"][0].update(target_type="coverage",target_id=c["coverage_id"],
            final_status="no_info",evidence_ids=[],approved_profiles=[],checks={},confidence=None)

    def status(self,status):
        self.r["coverage"][0]["provisional_status"]=status
        self.r["candidates"][0]["provisional_status"]=status
        d=self.v["decisions"][0]
        d.update(final_status=status,approved_profiles=[])
        if status=="planned":d["checks"].update(explicit_official_plan=True,plan_scope_matches=True)
        if status=="not_available":d["checks"].update(explicit_official_negative=True,entire_category_scope_covered=True)

    def add_failure(self):
        q=copy.deepcopy(self.r["searches"][0])
        q.update(search_id="qfail",outcome="failed",result_source_ids=[],failure_reason="synthetic failure")
        self.r["searches"].append(q)
        self.r["coverage"][0]["search_ids"].append("qfail")

    def matrix(self,f=None,en=False):
        if f is None:f,_=self.result()
        run=copy.deepcopy(self.run)
        run["language"]="en" if en else "de"
        return build_report_sheets(run,f,[],self.cat)[0]["rows"][4][1]

    def test_not_started(self):
        self.empty()
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertFalse(c["complete"])
        self.assertEqual("not_started",c["work_state"])
        self.assertEqual(("Nicht begonnen","normal"),self.matrix())

    def test_searching(self):
        self.empty()
        self.r["coverage"][0]["research_state"]="searching"
        self.assertEqual("searching",self.cell()["work_state"])
        self.assertEqual(("In Recherche","normal"),self.matrix())

    def test_search_open_unresolved_failure(self):
        self.add_failure()
        c=self.cell()
        self.assertEqual("search_open",c["work_state"])
        self.assertFalse(c["complete"])
        self.assertEqual("available",c["final_status"])

    def test_review_open(self):
        self.v["decisions"]=[]
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertEqual("review_open",c["work_state"])
        self.assertEqual(("Review offen","normal"),self.matrix())

    def test_blocker_metadata(self):
        self.empty()
        self.r["coverage"][0].update(research_state="blocked",block_reason="synthetic access failure")
        c=self.cell()
        self.assertEqual("blocked",c["work_state"])
        self.assertEqual("blocked",c["research_state"])
        self.assertEqual("not_started",c["review_state"])
        self.assertEqual("synthetic access failure",c["block_reason"])
        self.assertEqual(("Blockiert","normal"),self.matrix())

    def test_block_reason_nonblank_text(self):
        for reason in ("", " ", None, 123):
            with self.subTest(reason=reason):
                self.r["coverage"][0].update(research_state="blocked",block_reason=reason)
                self.assertIn("E_SCHEMA",{p.code for p in validate_contract(self.run,self.r,self.cat)})

    def test_no_info_coverage_review_blocked(self):
        self.no_info()
        self.r["coverage"][0].update(review_state="blocked",block_reason="synthetic review block")
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertFalse(c["complete"])
        self.assertEqual("blocked",c["work_state"])

    def test_no_info_rejected_candidate_review_blocked(self):
        self.v["decisions"][0].update(outcome="rejected",final_status="no_info")
        self.r["coverage"][0].update(review_state="blocked",block_reason="synthetic review block")
        self.assertIsNone(self.cell()["final_status"])

    def test_complete_no_info(self):
        self.no_info()
        c=self.cell()
        self.assertEqual("no_info",c["final_status"])
        self.assertTrue(c["complete"])
        self.assertEqual("completed",c["work_state"])
        self.assertEqual(("keine Infos","keine Infos"),self.matrix())

    def test_no_info_unresolved_search_failure(self):
        self.no_info()
        self.add_failure()
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertEqual("search_open",c["work_state"])

    def test_partial_available_retained(self):
        self.r["coverage"][0]["research_state"]="searching"
        c=self.cell()
        self.assertEqual("available",c["final_status"])
        self.assertFalse(c["complete"])
        self.assertEqual("available",c["products"][0]["claim_status"])
        self.assertEqual(("PROFINET · In Recherche","verfügbar"),self.matrix())

    def test_partial_planned_retained(self):
        self.status("planned")
        self.r["coverage"][0]["research_state"]="searching"
        self.assertEqual("planned",self.cell()["final_status"])
        self.assertEqual(("in Planung · In Recherche","in Planung"),self.matrix())

    def test_partial_negative_withheld_claim_preserved(self):
        self.status("not_available")
        self.add_failure()
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertFalse(c["complete"])
        self.assertEqual("not_available",c["products"][0]["claim_status"])
        self.assertEqual(["e1"],c["products"][0]["evidence_ids"])
        self.assertEqual(("Suchprüfung offen","normal"),self.matrix())

    def test_complete_negative(self):
        self.status("not_available")
        c=self.cell()
        self.assertTrue(c["complete"])
        self.assertEqual("not_available",c["final_status"])
        self.assertEqual(("nicht vorhanden","nicht vorhanden"),self.matrix())

    def test_later_review_without_snapshot_mutation(self):
        for state in ("not_started","in_review"):
            with self.subTest(state=state):
                self.r["coverage"][0]["review_state"]=state
                before=copy.deepcopy(self.r)
                c=self.cell()
                self.assertTrue(c["complete"])
                self.assertEqual("completed",c["work_state"])
                self.assertEqual(state,c["review_state"])
                self.assertEqual(before,self.r)

    def test_required_reviewer_missing(self):
        self.run["review_policy"]="independent_required"
        c=self.cell()
        self.assertIsNone(c["final_status"])
        self.assertEqual("review_open",c["work_state"])
        self.assertFalse(c["complete"])

    def poe_pair(self,poe_open=False,podl_open=False):
        f,_=self.result()
        c=copy.deepcopy(f["cells"][0])
        self.run["scope"]["technology_ids"]=["poe","podl"]
        f["cells"]=[]
        for tech,opened in (("poe",poe_open),("podl",podl_open)):
            row=copy.deepcopy(c)
            row.update(technology_id=tech,coverage_id="krohne|coriolis|"+tech,approved_profiles=[])
            if opened:
                row.update(final_status=None,complete=False,work_state="blocked",research_state="blocked",
                    review_state="not_started",block_reason="synthetic block",products=[],approved_candidate_ids=[])
            f["cells"].append(row)
        f["coverage_complete"]=not (poe_open or podl_open)
        f["content_release"]="approved" if f["coverage_complete"] else "partial"
        return f

    def test_poe_available_podl_blocked(self):
        f=self.poe_pair(podl_open=True)
        self.assertEqual(("PoE\nPoDL: Blockiert","PoE"),self.matrix(f))

    def test_podl_available_poe_open(self):
        f=self.poe_pair(poe_open=True)
        f["cells"][0]["work_state"]="searching"
        self.assertEqual(("PoDL\nPoE: In Recherche","PoDL"),self.matrix(f))

    def test_both_poe_podl_complete(self):
        f=self.poe_pair()
        self.assertEqual(("PoE + PoDL","PoE + PoDL"),self.matrix(f))

    def test_both_technologies_open(self):
        f=self.poe_pair(poe_open=True,podl_open=True)
        f["cells"][0]["work_state"]="not_started"
        self.assertEqual(("PoE: Nicht begonnen\nPoDL: Blockiert","normal"),self.matrix(f))

    def test_single_technology_no_out_of_scope_note(self):
        f=self.poe_pair(podl_open=True)
        self.run["scope"]["technology_ids"]=["poe"]
        f["cells"]=f["cells"][:1]
        self.assertEqual(("PoE","PoE"),self.matrix(f))

    def test_legacy_missing_work_metadata(self):
        f,_=self.result()
        c=f["cells"][0]
        for key in ("work_state","research_state","review_state","block_reason"):c.pop(key)
        self.assertEqual(("PROFINET","verfügbar"),self.matrix(f))
        c.update(final_status=None,complete=False)
        self.assertEqual(("Bearbeitungsstand unbekannt","normal"),self.matrix(f))
        c["final_status"]="no_info"
        self.assertEqual(("Bearbeitungsstand unbekannt","normal"),self.matrix(f))

    def test_quality_report_matches_derived_state(self):
        self.add_failure()
        f,p=self.result()
        text="\n".join(render_completion(f,p))
        self.assertIn("Suchprüfung offen: 1",text)
        self.assertIn("Completion Gate: INCOMPLETE",text)
        self.r["coverage"][0].update(review_state="blocked",block_reason="synthetic blocker")
        f,p=self.result()
        text="\n".join(render_completion(f,p))
        self.assertIn("blockiert dokumentiert: 1",text)
        self.assertIn("synthetic blocker",text)
        self.assertIn("Completion Gate: BLOCKED",text)

    def test_delta_preserves_unclear_for_partial_positive(self):
        old,_=self.result()
        self.r["coverage"][0]["research_state"]="searching"
        new,_=self.result()
        changes,_=compare_final(old,new,self.run)
        self.assertEqual("unclear",changes[0]["delta_type"])
        self.assertIn("In Recherche",_stand(new["cells"][0],self.cat,False))

    def test_review_sheet_and_language(self):
        self.empty()
        self.r["coverage"][0].update(research_state="blocked",block_reason="synthetic reason")
        f,_=self.result()
        original=copy.deepcopy(f)
        for language,name,header,label in (("de","Prüfstand","Bearbeitungsstand","Blockiert"),
                                          ("en","Review status","Work state","Blocked")):
            run=copy.deepcopy(self.run)
            run["language"]=language
            s=next(s for s in build_report_sheets(run,f,[],self.cat) if s["name"]==name)
            headers=[v[0] for v in s["rows"][0]]
            self.assertEqual(label,s["rows"][1][headers.index(header)])
            self.assertEqual("synthetic reason",s["rows"][1][headers.index("Blocker")])
        self.assertEqual(original,f)
        self.assertEqual(("Blocked","normal"),self.matrix(f,en=True))
