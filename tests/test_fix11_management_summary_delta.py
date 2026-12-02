"""Synthetic FIX-11 checks; no manufacturer evidence."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from helpers import approved_case, catalog_fixture, derive_fixture_final, run_fixture, empty_research
from compare_matrices import compare_final
from report_metrics import compute_report_metrics, delta_counts, delta_sort_key, completion_metrics
from build_excel import build_report_sheets, build_change_sheet
from quality_report import render_quality
from contracts import Problem
from xlsx_writer import write_xlsx

class Fix11Tests(unittest.TestCase):
    def setUp(self):
        self.cat=catalog_fixture()
        self.run,r,v=approved_case()
        self.new,_=derive_fixture_final(self.run,r,v,self.cat)
        self.old=copy.deepcopy(self.new);self.old["current_as_of"]=self.run["baseline_as_of"]
        self.a=self.new["cells"][0];self.b=self.old["cells"][0]
        self.cid=self.a["coverage_id"]

    def compare(self):
        changes,p=compare_final(self.old,self.new,self.run)
        return changes[0],p

    def assert_delta(self,kind,cause=None):
        row,p=self.compare();self.assertEqual(kind,row["delta_type"])
        if cause:self.assertEqual(cause,row["change_cause"])
        return row,p

    def criterion(self):
        k={"criterion_id":"k1","candidate_id":"c1","key":"duration","value":5,"unit":"min","review_outcome":"approved","evidence_ids":[]}
        self.old["criteria"]=[copy.deepcopy(k)];self.new["criteria"]=[copy.deepcopy(k)]

    def change(self,kind="unclear",cause="unresolved",market="unknown",cid=None,products=None):
        return {"coverage_id":cid or self.cid,"delta_type":kind,"change_cause":cause,"market_change":market,
                "old_value":self.b,"new_value":self.a,"product_changes":products or [],"evidence_ids":[],"event_intervals":[],"event_date":None}

    def event(self,kind="new"):
        return {"product_scope":"Synthetic device","product_scope_id":"test-device","scope_kind":"product","mode":None,
                "delta_type":kind,"change_cause":"market_event","market_change":"yes","old_status":"planned","new_status":"available",
                "events":[{"evidence_id":"e1","event_date":"2026-10-01","event_date_from":"2026-10-01","event_date_to":"2026-10-01"}],
                "evidence_ids":["e1"]}

    def metrics(self,changes=None,problems=None):
        return compute_report_metrics(self.run,self.new,changes,problems)

    def test_source_id_rename(self):
        self.new["sources"][0]["source_id"]="new-s"
        self.new["evidence"][0]["source_id"]="new-s"
        self.assert_delta("unchanged")

    def test_evidence_id_rename(self):
        self.new["evidence"][0]["evidence_id"]="new-e"
        self.a["products"][0]["evidence_ids"]=["new-e"]
        self.assert_delta("unchanged")

    def test_duplicate_reference_not_change(self):
        self.new["sources"].append(dict(self.new["sources"][0],source_id="duplicate"))
        self.new["evidence"].append(dict(self.new["evidence"][0],source_id="duplicate",evidence_id="duplicate-e"))
        self.a["products"][0]["evidence_ids"].append("duplicate-e")
        self.assert_delta("unchanged")

    def test_source_url_change(self):
        self.new["sources"][0]["url"]="https://example.invalid/revised"
        row,_=self.assert_delta("changed","source_change");self.assertEqual("no",row["market_change"])

    def test_source_revision_change(self):
        self.new["sources"][0]["revision_date"]="2026-09-01"
        self.assert_delta("changed","source_change")

    def test_source_publication_change(self):
        self.new["sources"][0]["publication_date"]="2026-09-01"
        self.assert_delta("changed","source_change")

    def test_retrieval_date_not_change(self):
        self.new["sources"][0]["retrieved_at"]="2026-10-18"
        self.assert_delta("unchanged")

    def test_hash_difference(self):
        self.old["sources"][0]["content_sha256"]="a"*64;self.new["sources"][0]["content_sha256"]="b"*64
        self.assert_delta("changed","source_change")

    def test_new_hash_only_not_revision(self):
        self.new["sources"][0]["content_sha256"]="a"*64
        self.assert_delta("unchanged")

    def test_missing_source_identity_unclear(self):
        self.new["sources"][0].update(url=None,local_copy_ref="tmp/download.pdf")
        row,p=self.assert_delta("unclear","unresolved")
        self.assertIn("W_COMPARE_IDENTITY_OPEN",{x.code for x in p})
        self.assertEqual("unknown",row["market_change"])

    def test_dangling_evidence_not_equal(self):
        self.a["products"][0]["evidence_ids"]=["missing"]
        self.assert_delta("unclear","unresolved")

    def test_controlled_internal_reference(self):
        for state in (self.old,self.new):
            state["sources"][0].update(url=None,local_copy_ref="controlled://document",source_type="internal_primary")
        self.assert_delta("unchanged")

    def test_criterion_id_rename(self):
        self.criterion();self.new["criteria"][0]["criterion_id"]="other"
        self.assert_delta("unchanged")

    def test_criterion_value_change(self):
        self.criterion();self.new["criteria"][0]["value"]=6
        self.assert_delta("changed","criteria_change")

    def test_criterion_unit_change(self):
        self.criterion();self.new["criteria"][0]["unit"]="s"
        self.assert_delta("changed","criteria_change")

    def test_duplicate_criterion_unclear(self):
        self.criterion();self.new["criteria"].append(dict(self.new["criteria"][0],criterion_id="k2"))
        self.assert_delta("unclear","unresolved")

    def test_unreleased_criterion_unclear(self):
        self.criterion();self.new["criteria"][0].update(value=None,review_outcome="open")
        self.assert_delta("unclear","unresolved")

    def test_positive_partial_orthogonal(self):
        self.a.update(complete=False,work_state="searching")
        m=self.metrics([]);a=m["technologies"]["ethernet_apl"]
        self.assertEqual((1,1,1),(a["statuses"]["available"],a["open"],a["available_open"]))
        self.assertEqual(0,m["completion"]["completed"])
        self.assertEqual(a["total"],sum(a["statuses"].values()))

    def test_incomplete_negative_not_counted(self):
        self.a.update(final_status="not_available",complete=False,work_state="review_open")
        a=self.metrics([])["technologies"]["ethernet_apl"]
        self.assertEqual(0,a["statuses"]["not_available"]);self.assertEqual(1,a["statuses"]["without_status"])

    def test_full_scope_counts(self):
        run=run_fixture()
        f=copy.deepcopy(self.new)
        f["cells"]=[{**c,"final_status":None,"complete":False,"work_state":"not_started"} for c in empty_research(run,self.cat)["coverage"]]
        m=compute_report_metrics(run,f,[])
        self.assertEqual(288,m["completion"]["open"])
        self.assertEqual([96,96,96],[v["total"] for v in m["technologies"].values()])
        self.assertEqual(0,m["completion"]["progress_pct"])

    def test_partial_scope_no_krohne_comparison(self):
        self.run["scope"]["company_ids"]=["abb"]
        self.a.update(company_id="abb",coverage_id="abb|coriolis|ethernet_apl")
        m=self.metrics([])
        self.assertIsNone(m["krohne_comparison"]);self.assertEqual(["ethernet_apl"],list(m["technologies"]))

    def test_krohne_comparison_no_inferred_gap(self):
        self.a.update(final_status="no_info",complete=True)
        a=self.metrics([])["krohne_comparison"][0]
        self.assertEqual("no_info",a["krohne_status"]);self.assertEqual(0,a["competitors_total"])

    def test_delta_scope_union(self):
        row=self.change("changed","scope_change","no","abb|coriolis|podl")
        m=self.metrics([row])
        self.assertEqual(1,m["delta_by_technology"]["podl"]["types"]["changed"])
        self.assertNotIn("podl",m["technologies"])

    def test_coverage_and_product_counts_separate(self):
        d=delta_counts([self.change("changed","market_event","yes",products=[self.event(),self.event()])])
        self.assertEqual(1,d["confirmed_market_coverage"]);self.assertEqual(2,d["confirmed_product_introductions"])

    def test_unclear_product_event_preserved(self):
        row=self.change(products=[self.event()])
        d=delta_counts([row])
        self.assertEqual(1,d["types"]["unclear"]);self.assertEqual(0,d["confirmed_market_coverage"])
        self.assertEqual(1,d["unclear_coverage_with_confirmed_product_event"]);self.assertEqual(1,d["confirmed_product_introductions"])
        self.assertEqual(1,delta_sort_key(row)[0])

    def test_unchanged_knowledge_only(self):
        d=delta_counts([self.change("unchanged","unresolved","unknown")])
        self.assertEqual(1,d["unchanged_knowledge_only"]);self.assertEqual(0,d["published"])

    def test_baseline_correction_not_market(self):
        d=delta_counts([self.change("changed","baseline_correction","no")])
        self.assertEqual(1,d["nonmarket_causes"]["baseline_correction"]);self.assertEqual(0,d["confirmed_market_coverage"])

    def test_sort_priorities_and_technology(self):
        rows=[self.change(),self.change("changed","scope_change","no"),self.change("changed","source_change","no"),
              self.change("changed","baseline_correction","no"),self.change("new","market_event","yes","abb|coriolis|podl"),
              self.change("new","market_event","yes","abb|coriolis|ethernet_apl")]
        self.assertEqual([1,1,2,3,4,5],[delta_sort_key(x)[0] for x in sorted(rows,key=delta_sort_key)])
        self.assertEqual("abb|coriolis|ethernet_apl",sorted(rows,key=delta_sort_key)[0]["coverage_id"])

    def test_history_including_historical_only(self):
        self.new["historical_tasks"]=[{"coverage_id":self.cid,"candidate_id":"h1"},{"coverage_id":self.cid,"candidate_id":"h2"}]
        h=self.metrics([])["history"];self.assertEqual((2,1),(h["open_claims"],h["affected_coverage"]))

    def test_search_resolution_distinct_failures(self):
        self.new["search_failure_summary"]={"search_count":4,"failed_search_count":2,"coverage_pairs":[
            {"failed_search_id":"q1","resolved":True},{"failed_search_id":"q1","resolved":False},{"failed_search_id":"q2","resolved":True}]}
        s=self.metrics([])["searches"];self.assertEqual((2,1,1),(s["failed"],s["resolved"],s["open"]))

    def test_blocker_requires_documented_reason(self):
        self.a.update(complete=False,work_state="blocked",block_reason=None)
        self.assertEqual(1,completion_metrics(self.new)["work_counts"]["unknown"])
        self.a["block_reason"]="documented blocker"
        self.assertEqual(1,completion_metrics(self.new)["work_counts"]["blocked"])

    def test_change_rows_include_all_unclear_only_nonunchanged(self):
        rows=[self.change(),self.change("unchanged","source_change","no",cid="abb|coriolis|ethernet_apl")]
        s=build_change_sheet(self.run,self.new,rows,self.cat,False,self.old)
        self.assertEqual(24,len(s["rows"][0]));self.assertEqual(2,len(s["rows"]))
        self.assertEqual(self.cid,s["rows"][1][-1])

    def test_source_refs_separate_same_id_different_url(self):
        self.old["sources"][0]["url"]="https://example.invalid/old"
        self.new["sources"][0]["url"]="https://example.invalid/new"
        s=build_change_sheet(self.run,self.new,[self.change("changed","source_change","no")],self.cat,False,self.old)
        r=dict(zip([h[0] for h in s["rows"][0]],s["rows"][1]))
        refs=json.loads(r["Quellenreferenzen"])
        self.assertEqual("https://example.invalid/old",refs["baseline"]["references"][0]["url"])
        self.assertEqual("https://example.invalid/new",refs["current"]["references"][0]["url"])

    def test_baseline_missing_never_resolved_against_current(self):
        s=build_change_sheet(self.run,self.new,[self.change()],self.cat,False)
        refs=json.loads(s["rows"][1][20]);self.assertFalse(refs["baseline"]["available"])
        self.assertEqual([],refs["baseline"]["references"])

    def test_reason_from_actual_problem(self):
        s=build_change_sheet(self.run,self.new,[self.change()],self.cat,False,problems=[Problem("W_COMPARE_IDENTITY_OPEN",self.cid,"identity")])
        self.assertIn("Quellen-/Kriterienidentität offen",s["rows"][1][15])

    def test_change_language_and_product_detail(self):
        for en in (False,True):
            x=self.change("new","market_event","yes",products=[self.event()])
            s=build_change_sheet(self.run,self.new,[x],self.cat,en,self.old)
            row=s["rows"][1];self.assertEqual("New" if en else "Neu",row[4][0])
            self.assertEqual("Market event" if en else "Marktereignis",row[5])
            self.assertEqual("Yes" if en else "Ja",row[6])
            p=json.loads(row[18])[0]
            self.assertEqual("planned",p["old_status"]);self.assertEqual("available",p["new_status"])
            self.assertEqual("Market event" if en else "Marktereignis",p["display_cause"])

    def test_distinct_status_profile_product_columns(self):
        self.b.update(final_status="planned",approved_profiles=[])
        row=build_change_sheet(self.run,self.new,[self.change()],self.cat,False,self.old)["rows"][1]
        self.assertEqual(["in Planung","verfügbar","","PROFINET"],row[7:11])
        self.assertEqual("c1",json.loads(row[12])[0]["candidate_id"])

    def test_numeric_xlsx_and_quality_report(self):
        import openpyxl
        changes=[self.change()]
        before=copy.deepcopy((self.run,self.new,self.old,changes))
        for en in (False,True):
            run=dict(self.run,language="en" if en else "de")
            m=compute_report_metrics(run,self.new,changes,[])
            sheets=build_report_sheets(run,self.new,changes,self.cat,baseline=self.old,problems=[],metrics=m)
            with tempfile.TemporaryDirectory() as td:
                p=Path(td)/"test.xlsx";write_xlsx(p,sheets);w=openpyxl.load_workbook(p)
                try:
                    self.assertEqual(5,len(w.sheetnames))
                    rows=list(w["Management Summary"].values)
                    count=next(r[1] for r in rows if r[0]==("Completed positions" if en else "Vollständig bearbeitete Positionen"))
                    self.assertEqual(1,count);self.assertIs(type(count),int)
                    d=w["Change log" if en else "Delta- und Change-Log"]
                    self.assertEqual(5,d["A2"].value);self.assertIs(type(d["A2"].value),int)
                    self.assertEqual("X1",d.auto_filter.ref.split(":")[1].replace("2","1"))
                finally:w.close()
            self.assertIn("Unklare Vergleiche: 1",render_quality(run,self.new,[],metrics=m))
        self.assertEqual(before,(self.run,self.new,self.old,changes))

    def test_writer_nonfinite_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError,"E_NUMERIC_CELL"):
                write_xlsx(Path(td)/"bad.xlsx",[{"name":"bad","rows":[[float("nan")]],"widths":[10]}])
