"""FIX-09: synthetic temporal assertions, not actual market evidence."""
import copy
import unittest
from helpers import approved_case,catalog_fixture,synthetic_review_with_assessments
from review_state import derive_final
from compare_matrices import compare_final
from temporal_validation import event_interval,evaluate_event_interval,evaluate_status_at_date,actual_event_supported
from contracts import validate_contract
from build_excel import build_report_sheets
from quality_report import render_quality
from import_legacy import reconstruction_draft


class TemporalTests(unittest.TestCase):
    def setUp(self):
        self.run,self.r,self.v=approved_case()
        self.cat=catalog_fixture()
        self.v=synthetic_review_with_assessments(self.run,self.r,self.v)
        self.d=self.v["decisions"][0]
        self.e=self.r["evidence"][0]
        self.s=self.r["sources"][0]
        self.c=self.r["candidates"][0]
        self.base=self.run["baseline_as_of"]
        self.now=self.run["current_as_of"]

    def result(self):
        return derive_final(self.run,self.r,self.v,self.cat)

    def accepted(self):
        f,p=self.result()
        self.assertFalse(any(x.code.startswith("E_") for x in p),str(p))
        self.assertEqual("available",f["cells"][0]["final_status"])
        return f

    def history(self,method="contemporaneous_document",status="available",eid="e1",as_of=None):
        d=copy.deepcopy(self.d)
        d.update(decision_id="historic",target_type="historical_candidate",as_of=as_of or self.base,
                 final_status=status,approved_profiles=[],evidence_ids=[eid])
        d["checks"].update(explicit_official_plan=True,plan_scope_matches=True,
                           explicit_official_negative=True,entire_category_scope_covered=True)
        a=copy.deepcopy(self.d["evidence_assessments"][0])
        a.update(evidence_id=eid,approved_fields=["status"],approved_profiles=[],status_supported=status,
                 temporal_check={"as_of":as_of or self.base,"method":method,"claim_at_date":True,"reason":"Synthetic exact status at cutoff"})
        d["evidence_assessments"]=[a]
        self.v["decisions"].append(d)
        return d

    def add_source(self,eid,source_type="official_manual",publication="2026-01-01",revision=None,relationship="anchor",fields=None):
        source=copy.deepcopy(self.s)
        source.update(source_id="s-"+eid,url="https://example.invalid/"+eid,source_type=source_type,
                      publication_date=publication,revision_date=revision)
        self.r["sources"].append(source)
        e=copy.deepcopy(self.e)
        e.update(evidence_id=eid,source_id=source["source_id"],relationship=relationship,supports_fields=fields or ["status"])
        self.r["evidence"].append(e);self.c["evidence_ids"].append(eid)
        return e,source

    def launch(self,start="2026-10-01",end=None,occurred=True):
        e,s=self.add_source("launch",source_type="official_release",publication="2026-10-19",
                            relationship="support",fields=["event_date"])
        e.update(temporal_basis="dated_event",event_type="availability_start",event_date=start if end is None else None,
                 event_date_from=start if end else None,event_date_to=end)
        a=copy.deepcopy(self.d["evidence_assessments"][0])
        a.update(evidence_id="launch",approved_fields=["event_date"],approved_profiles=[],status_supported=None)
        self.d["evidence_ids"].append("launch");self.d["evidence_assessments"].append(a)
        self.d["event_checks"]={"event_scope_matches":True,"event_evidence_ids":["launch"],
                                "occurred":occurred,"as_of":self.now,"reason":"Synthetic event review"}
        return e,s

    def prior_planned(self):
        old=copy.deepcopy(self.accepted())
        old["current_as_of"]=self.base
        old["cells"][0]["final_status"]="planned"
        old["cells"][0]["products"][0].update(claim_status="planned",approved_profiles=[],
                                              historical_state="open",historical_evidence_ids=[],historical_claim=None)
        return old

    def delta(self,old,new):
        return compare_final(old,new,self.run)[0][0]

    def search(self,outcome="failed",purposes=None):
        q=copy.deepcopy(self.r["searches"][0])
        q.update(search_id="historical-search",search_purposes=purposes or ["historical_status"],
                 candidate_ids=["c1"],target_as_of=self.base,outcome=outcome,result_source_ids=[])
        self.r["searches"].append(q);self.c["search_ids"].append(q["search_id"])
        self.r["coverage"][0]["search_ids"].append(q["search_id"])
        return q

    def test_old_valid_current_evidence_not_excluded(self):
        self.e["valid_from"]="2025-01-01"
        f=self.accepted()
        self.assertEqual("available",f["cells"][0]["final_status"])
        self.assertEqual(self.now,f["current_as_of"])

    def test_document_age_does_not_create_history(self):
        self.d["historical_checks"]={"baseline_supported":True,"historical_scope_matches":True,
          "historical_evidence_ids":["e1"],"reason":"Old metadata only"}
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_historical_document_explicit_date(self):
        self.history()
        h=self.accepted()["historical_claims"][0]
        self.assertEqual(("supported","available",self.base), (h["historical_state"],h["status"],h["as_of"]))

    def test_historical_review_without_temporal_check(self):
        self.history()["evidence_assessments"][0].pop("temporal_check")
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_historical_current_only_not_supported(self):
        self.e["temporal_basis"]="current_only"
        self.history()
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_later_revision_not_automatically_historical(self):
        self.s["revision_date"]="2026-09-01"
        self.history()
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_later_explicit_retrospective_statement(self):
        self.s["revision_date"]="2026-09-01"
        self.history("retrospective_statement")
        self.assertEqual("supported",self.accepted()["historical_claims"][0]["historical_state"])

    def test_invalid_validity_interval(self):
        self.e.update(valid_from="2026-05-01",valid_to="2026-04-30")
        self.assertIn("E_TEMPORAL",{p.code for p in validate_contract(self.run,self.r,self.cat)})

    def test_expired_current_claim(self):
        self.e["valid_to"]="2026-10-18"
        self.assertIsNone(self.result()[0]["cells"][0]["final_status"])

    def test_future_validity_not_current(self):
        self.e["valid_from"]="2026-10-20"
        self.assertIsNone(self.result()[0]["cells"][0]["final_status"])

    def test_historical_validity_interval(self):
        self.e.update(valid_from="2026-01-01",valid_to=self.now)
        self.history("explicit_validity_interval")
        self.assertEqual("supported",self.accepted()["historical_claims"][0]["historical_state"])

    def test_interval_without_start_not_confirmed(self):
        self.history("explicit_validity_interval")
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_post_cutoff_document_needs_retrospective_review(self):
        self.s["revision_date"]="2026-11-01"
        self.s["retrieved_at"]="2026-11-02"
        self.assertIsNone(self.result()[0]["cells"][0]["final_status"])
        self.d["evidence_assessments"][0]["temporal_check"]={"as_of":self.now,"method":"retrospective_statement",
          "claim_at_date":True,"reason":"Synthetic retrospective confirmation"}
        self.accepted()

    def test_historical_review_wrong_cutoff_error(self):
        self.history(as_of="2026-06-28")
        self.assertIn("E_TEMPORAL",{p.code for p in self.result()[1]})

    def test_historical_planning_and_current_available(self):
        self.add_source("roadmap","official_roadmap")
        self.history(status="planned",eid="roadmap")
        p=self.accepted()["cells"][0]["products"][0]
        self.assertEqual("available",p["claim_status"])
        self.assertEqual("planned",p["historical_claim"]["status"])

    def test_historical_available_current_discontinued(self):
        self.history()
        e,s=self.add_source("end","official_release",publication="2026-10-01")
        self.d.update(final_status="not_available",approved_profiles=[],evidence_ids=["end"])
        self.d["checks"].update(explicit_official_negative=True,entire_category_scope_covered=True)
        self.c["provisional_status"]="not_available"
        a=copy.deepcopy(self.d["evidence_assessments"][0]);a.update(evidence_id="end",approved_fields=["status"],
             approved_profiles=[],status_supported="not_available")
        self.d["evidence_assessments"]=[a]
        f,p=self.result()
        self.assertEqual("not_available",f["cells"][0]["final_status"])
        self.assertEqual("available",f["historical_claims"][0]["status"])

    def test_historical_only_not_current_claim(self):
        self.history()
        self.v["decisions"].remove(self.d)
        self.c.update(historical_only=True,provisional_status=None)
        f,p=self.result()
        self.assertIsNone(f["cells"][0]["final_status"])
        self.assertEqual("supported",f["historical_claims"][0]["historical_state"])
        self.assertEqual([],f["cells"][0]["products"])

    def test_event_baseline_boundary(self):
        e,_=self.launch(self.base)
        self.assertIsNone(evaluate_event_interval(e,self.base,self.now))

    def test_event_current_boundary(self):
        e,_=self.launch(self.now)
        self.assertEqual((self.now,self.now),evaluate_event_interval(e,self.base,self.now))

    def test_future_event_not_released(self):
        self.launch("2026-10-20")
        self.assertEqual([],self.accepted()["cells"][0]["products"][0]["event_evidence_ids"])

    def test_prospective_announcement_not_actual_event(self):
        e,s=self.launch()
        s["publication_date"]="2026-09-01"
        self.assertEqual([],self.accepted()["cells"][0]["products"][0]["event_evidence_ids"])

    def test_event_occurrence_requires_confirmation(self):
        self.launch(occurred=False)
        self.assertEqual([],self.accepted()["cells"][0]["products"][0]["event_evidence_ids"])

    def test_interval_fully_inside_update(self):
        old=self.prior_planned()
        self.launch("2026-09-01","2026-09-30")
        new=self.accepted();row=self.delta(old,new)
        self.assertEqual("new",row["delta_type"])
        self.assertIsNone(row["event_date"])
        self.assertEqual("2026-09-30",row["product_changes"][0]["events"][0]["event_date_to"])

    def test_interval_overlaps_baseline(self):
        e,_=self.launch("2026-06-01","2026-06-30")
        self.assertIsNone(evaluate_event_interval(e,self.base,self.now))

    def test_interval_overlaps_current(self):
        e,_=self.launch("2026-10-01","2026-10-31")
        self.assertIsNone(evaluate_event_interval(e,self.base,self.now))

    def test_incomplete_interval_error(self):
        e,_=self.launch()
        e.update(event_date=None,event_date_from="2026-10-01")
        self.assertIn("E_TEMPORAL",{p.code for p in validate_contract(self.run,self.r,self.cat)})

    def test_historical_failed_search_separate(self):
        self.search()
        f=self.accepted()
        self.assertTrue(f["coverage_complete"])
        self.assertEqual("search_open",f["historical_tasks"][0]["work_state"])
        self.assertEqual(["historical-search"],f["historical_tasks"][0]["failed_search_ids"])

    def test_combined_current_historical_failure_blocks_current(self):
        self.search(purposes=["current_status","historical_status"])
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_historical_search_cannot_resolve_with_current_search(self):
        self.search()
        self.v["search_failure_resolutions"]=[{"coverage_id":self.c["coverage_id"],"failed_search_id":"historical-search",
          "alternative_search_ids":["q1"],"reason":"Synthetic unrelated alternative","reviewed_at":self.now}]
        self.assertIn("E_REVIEW_TARGET",{p.code for p in self.result()[1]})

    def test_historical_search_completed_without_proof(self):
        self.search("no_sufficient_evidence")
        self.c["historical_work"]={"research_state":"searched"}
        d=self.history()
        d.update(outcome="rejected",final_status=None,evidence_ids=[],evidence_assessments=[])
        f=self.accepted()
        self.assertEqual("completed",f["historical_tasks"][0]["work_state"])
        self.assertEqual("open",f["historical_tasks"][0]["historical_state"])

    def test_historical_blocker_separate(self):
        self.c["historical_work"]={"research_state":"blocked","block_reason":"Synthetic archived manual unavailable"}
        f=self.accepted()
        self.assertEqual("blocked",f["historical_tasks"][0]["work_state"])

    def test_wrong_date_baseline_no_market_event(self):
        old=self.prior_planned();old["current_as_of"]="2026-06-28"
        self.launch()
        row=self.delta(old,self.accepted())
        self.assertEqual(("unclear","unknown"),(row["delta_type"],row["market_change"]))

    def test_old_current_approval_sufficient_for_monthly_delta(self):
        old=self.prior_planned()
        self.add_source("roadmap","official_roadmap")
        self.history(status="planned",eid="roadmap")
        self.launch()
        row=self.delta(old,self.accepted())
        self.assertEqual(("new","yes"),(row["delta_type"],row["market_change"]))

    def test_legacy_unbound_baseline_not_market_event(self):
        old=self.prior_planned();old.pop("current_as_of")
        self.launch()
        self.assertEqual("unclear",self.delta(old,self.accepted())["delta_type"])

    def test_unreviewed_original_stays_unknown(self):
        old=self.prior_planned()
        old["cells"][0].update(complete=False,final_status=None)
        self.launch()
        self.assertEqual("unclear",self.delta(old,self.accepted())["delta_type"])

    def test_same_status_history_conflicts_with_new_launch(self):
        old=self.prior_planned()
        self.history()
        self.launch()
        self.assertEqual("unclear",self.delta(old,self.accepted())["delta_type"])

    def test_historical_context_cannot_release_status(self):
        d=self.history()
        d["evidence_assessments"][0].update(usage="context",approved_fields=[],status_supported=None)
        self.assertEqual("open",self.accepted()["historical_claims"][0]["historical_state"])

    def test_history_and_temporal_export(self):
        f,p=self.result()
        self.assertTrue(f["coverage_complete"])
        for lang,name,header in (("de","Quellenverzeichnis","Review-Stichtag"),("en","Sources","Review cutoff")):
            run=copy.deepcopy(self.run);run["language"]=lang
            sheets=build_report_sheets(run,f,[],self.cat)
            sheet=next(s for s in sheets if s["name"]==name)
            self.assertIn(header,[v[0] for v in sheet["rows"][0]])
        self.assertIn("Zeitliche Prüfung (FIX-09)",render_quality(self.run,f,p))

    def test_reconstruction_draft_not_promoted(self):
        self.run.update(run_kind="baseline_audit",current_as_of=self.base)
        self.s["retrieved_at"]=self.base
        f=self.accepted()
        report={"input_sha256":self.run["baseline_sha256"],"baseline_id":self.run["baseline_id"],"rows":[
          {"source_row":2,"legacy_payload":{"status":"legacy only"},"mapping_state":"mapped"}]}
        draft=reconstruction_draft(self.run,f,report)
        self.assertEqual("draft_not_promoted",draft["approval_state"])
        self.assertEqual("unresolved",draft["rows"][0]["review_state"])
        self.assertEqual(1,len(draft["unlinked_reviewed_claims"]))

    def test_verification_route_unchanged(self):
        run,r,v=approved_case("verification")
        f,p=derive_final(run,r,v,self.cat)
        self.assertTrue(f["coverage_complete"])
        self.assertNotIn("historical_tasks",f)
