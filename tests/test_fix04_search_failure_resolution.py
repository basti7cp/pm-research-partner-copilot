"""FIX-04: synthetic search failure resolution regression cases."""
import copy
import unittest
from helpers import approved_case, catalog_fixture, empty_research
from contracts import validate_contract
from review_state import validate_reviews
from helpers import derive_fixture_final as derive_final
from quality_report import render_quality


class SearchFailureTests(unittest.TestCase):
    def setUp(self):
        self.run,self.r,self.v=approved_case()
        self.cat=catalog_fixture()
        self.c=self.r["coverage"][0]
        self.cid=self.c["coverage_id"]

    def add_failure(self,qid="qfail",coverage=None):
        coverage=coverage or [self.c]
        q=copy.deepcopy(self.r["searches"][0])
        q.update(search_id=qid,outcome="failed",result_source_ids=[],
                 coverage_ids=[c["coverage_id"] for c in coverage],
                 failure_reason="Synthetic access failure")
        self.r["searches"].append(q)
        for c in coverage:c["search_ids"].append(qid)
        return q

    def resolve(self,qid="qfail",alts=None,cid=None):
        row={"coverage_id":cid or self.cid,"failed_search_id":qid,
             "alternative_search_ids":["q1"] if alts is None else alts,
             "reason":"Synthetic equivalent search coverage reviewed",
             "reviewed_at":"2026-10-19"}
        self.v.setdefault("search_failure_resolutions",[]).append(row)
        return row

    def result(self):
        return derive_final(self.run,self.r,self.v,self.cat)

    def errors(self):
        return [p.code for p in validate_reviews(self.run,self.r,
                 {"research_sha256":self.v["snapshot_sha256"]},self.v,self.cat)]

    def test_existing_success_unchanged(self):
        self.assertTrue(self.result()[0]["coverage_complete"])

    def test_only_failed(self):
        self.add_failure()
        self.c["search_ids"]=["qfail"]
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_unresolved_even_with_success(self):
        self.add_failure()
        f,p=self.result()
        self.assertFalse(f["coverage_complete"])
        self.assertIn("W_SEARCH_FAILURE_OPEN",[x.code for x in p])
        self.assertEqual("available",f["cells"][0]["final_status"])

    def test_valid_resolution(self):
        self.add_failure()
        self.resolve()
        f,p=self.result()
        self.assertTrue(f["coverage_complete"])
        self.assertTrue(f["search_failure_summary"]["coverage_pairs"][0]["resolved"])
        self.assertEqual("failed",self.r["searches"][-1]["outcome"])

    def test_failed_alternative(self):
        self.add_failure()
        self.add_failure("qother")
        self.resolve(alts=["qother"])
        self.assertIn("E_REVIEW_TARGET",self.errors())
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_other_coverage_alternative(self):
        self.run["scope"]["principle_ids"].append("pressure")
        extra=next(c for c in empty_research(self.run,self.cat)["coverage"] if c["principle_id"]=="pressure")
        self.r["coverage"].append(extra)
        q=copy.deepcopy(self.r["searches"][0])
        q.update(search_id="qother",coverage_ids=[extra["coverage_id"]])
        self.r["searches"].append(q)
        extra["search_ids"]=["qother"]
        self.add_failure()
        self.resolve(alts=["qother"])
        self.assertIn("E_REF",self.errors())

    def test_missing_alternative(self):
        self.add_failure()
        self.resolve(alts=["absent"])
        self.assertIn("E_REF",self.errors())

    def test_missing_reason(self):
        self.add_failure()
        self.resolve()["reason"]=" "
        self.assertIn("E_SCHEMA",self.errors())

    def test_multi_coverage_partial_resolution(self):
        self.run["scope"]["principle_ids"].append("pressure")
        extra=next(c for c in empty_research(self.run,self.cat)["coverage"] if c["principle_id"]=="pressure")
        self.r["coverage"].append(extra)
        self.add_failure(coverage=[self.c,extra])
        self.resolve()
        f,p=self.result()
        self.assertFalse(f["coverage_complete"])
        pairs=f["search_failure_summary"]["coverage_pairs"]
        self.assertEqual(2,len(pairs))
        self.assertEqual(1,sum(x["resolved"] for x in pairs))
        s=render_quality(self.run,f,p,snapshot=self.r)
        self.assertIn("Vollständig aufgelöste Fehlversuche: 0",s)
        self.assertIn("Offene Coverage-/Such-ID-Paare: 1",s)

    def test_multiple_failures_one_unresolved(self):
        self.add_failure()
        self.add_failure("qother")
        self.resolve()
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_review_policy(self):
        self.add_failure()
        self.resolve()
        self.run["review_policy"]="independent_required"
        f,p=self.result()
        self.assertFalse(f["coverage_complete"])
        self.assertFalse(f["search_failure_summary"]["coverage_pairs"][0]["resolved"])

    def test_no_info_after_alternative(self):
        self.add_failure()
        self.resolve()
        self.r["searches"][0].update(outcome="no_sufficient_evidence",result_source_ids=[])
        self.r["candidates"]=[]
        self.r["evidence"]=[]
        self.c["candidate_ids"]=[]
        self.c["provisional_status"]="no_info"
        self.v["decisions"]=[{**self.v["decisions"][0],"target_type":"coverage",
            "target_id":self.cid,"final_status":"no_info","evidence_ids":[],"approved_profiles":[]}]
        f,p=self.result()
        self.assertEqual("no_info",f["cells"][0]["final_status"])
        self.assertTrue(f["coverage_complete"])

    def test_missing_anchor_still_blocks(self):
        self.add_failure()
        self.resolve()
        self.r["evidence"][0]["relationship"]="support"
        f,p=self.result()
        self.assertFalse(f["coverage_complete"])
        self.assertIsNone(f["cells"][0]["final_status"])

    def test_old_failure_without_reason(self):
        self.add_failure().pop("failure_reason")
        self.assertEqual([],validate_contract(self.run,self.r,self.cat))
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_duplicate_resolution(self):
        self.add_failure()
        self.resolve()
        self.resolve()
        self.assertIn("E_REVIEW_CONFLICT",self.errors())

    def test_reverse_link_required(self):
        self.add_failure()
        self.c["search_ids"].remove("qfail")
        self.assertIn("E_REF",[p.code for p in validate_contract(self.run,self.r,self.cat)])
        self.assertFalse(self.result()[0]["coverage_complete"])

    def test_not_started_review_cannot_resolve(self):
        self.add_failure()
        self.resolve()
        self.v.update(not_started=True,decisions=[])
        self.assertIn("E_REVIEW_TARGET",self.errors())

    def test_nonfailed_target_rejected(self):
        self.resolve(qid="q1")
        self.assertIn("E_REVIEW_TARGET",self.errors())

    def test_missing_resolution_list_backward_compatible(self):
        self.assertNotIn("search_failure_resolutions",self.v)
        self.assertTrue(self.result()[0]["coverage_complete"])

    def test_report_and_completion_gate(self):
        self.add_failure()
        f,p=self.result()
        s=render_quality(self.run,f,p,snapshot=self.r)
        self.assertIn("Completion Gate: INCOMPLETE",s)
        self.assertIn("Weiterhin offene Fehlversuche: 1",s)
        self.resolve()
        f,p=self.result()
        s=render_quality(self.run,f,p,snapshot=self.r)
        self.assertIn("Completion Gate: COMPLETE",s)
        self.assertIn("Vollständig aufgelöste Fehlversuche: 1",s)
        self.assertIn("qfail | aufgelöst durch q1",s)

    def test_invalid_reason_type(self):
        self.add_failure()["failure_reason"]=42
        self.assertIn("E_SCHEMA",[p.code for p in validate_contract(self.run,self.r,self.cat)])

    def test_empty_alternatives(self):
        self.add_failure()
        self.resolve(alts=[])
        self.assertIn("E_SCHEMA",self.errors())

    def test_verification_common_logic(self):
        self.run,self.r,self.v=approved_case("verification")
        self.c=self.r["coverage"][0]
        self.cid=self.c["coverage_id"]
        self.add_failure()
        self.resolve()
        self.assertTrue(self.result()[0]["coverage_complete"])
