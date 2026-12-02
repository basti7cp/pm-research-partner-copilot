"""FIX-07: synthetic exact-scope historical approvals and product comparisons."""
import copy
import unittest
from helpers import approved_case,catalog_fixture
from helpers import derive_fixture_final as derive_final
from compare_matrices import compare_final
from build_excel import build_report_sheets
from quality_report import render_quality


class HistoricalClaimTests(unittest.TestCase):
    def setUp(self):
        self.run,self.r,self.v=approved_case()
        self.cat=catalog_fixture()
        self.set_history("c1","e1")

    def decision(self,cid):
        return next(d for d in self.v["decisions"] if d["target_id"]==cid)

    def candidate(self,cid):
        return next(c for c in self.r["candidates"] if c["candidate_id"]==cid)

    def set_history(self,cid,eid):
        self.decision(cid)["historical_checks"]={"baseline_supported":True,"historical_scope_matches":True,
            "historical_evidence_ids":[eid],"reason":"Synthetic exact same claim at baseline"}

    def set_status(self,cid,status,product_negative=False):
        c=self.candidate(cid);d=self.decision(cid)
        c["provisional_status"]=status
        d["final_status"]=status
        if status!="available":d["approved_profiles"]=[]
        if status=="planned":d["checks"].update(explicit_official_plan=True,plan_scope_matches=True)
        if status=="not_available":
            d["checks"].update(explicit_official_negative=True,entire_category_scope_covered=not product_negative)
            if product_negative:d["negative_scope"]="product"
        else:d.pop("negative_scope",None)

    def add_product(self,cid,status="available"):
        n=cid[1:];eid="e"+n
        c=copy.deepcopy(self.candidate("c1"))
        c.update(candidate_id=cid,product_scope_id="synthetic-"+cid,product_scope="SYNTHETIC "+cid,
                 evidence_ids=[eid],communication_profiles=[])
        self.r["candidates"].append(c)
        self.r["coverage"][0]["candidate_ids"].append(cid)
        e=copy.deepcopy(self.r["evidence"][0])
        e.update(evidence_id=eid,candidate_id=cid,claim_scope=c["product_scope"],supports_fields=["status"])
        self.r["evidence"].append(e)
        d=copy.deepcopy(self.decision("c1"))
        d.update(decision_id="d"+n,target_id=cid,approved_scope=c["product_scope"],evidence_ids=[eid],approved_profiles=[])
        d.pop("event_checks",None)
        self.v["decisions"].append(d)
        self.set_status(cid,status)
        self.set_history(cid,eid)

    def add_event(self,cid,kind="availability_start",date="2026-10-01",suffix="",approved=True):
        c=self.candidate(cid);d=self.decision(cid)
        eid="event-"+cid+suffix;sid="source-"+eid
        source=copy.deepcopy(self.r["sources"][0])
        source.update(source_id=sid,url="https://example.invalid/"+sid,publication_date=date,revision_date=date)
        self.r["sources"].append(source)
        e=copy.deepcopy(self.r["evidence"][0])
        e.update(evidence_id=eid,source_id=sid,candidate_id=cid,claim_scope=c["product_scope"],
                 supports_fields=["event_date"],relationship="support",temporal_basis="dated_event",
                 event_type=kind,event_date=date)
        self.r["evidence"].append(e);c["evidence_ids"].append(eid)
        if approved:d["evidence_ids"].append(eid)
        d["historical_checks"]={"baseline_supported":False}
        group=d.setdefault("event_checks",{"event_scope_matches":True,"event_evidence_ids":[],"reason":"Synthetic exact event"})
        group["event_evidence_ids"].append(eid)
        return eid

    def final(self):
        f,p=derive_final(self.run,self.r,self.v,self.cat)
        self.assertFalse(any(x.code.startswith("E_") for x in p),str(p))
        return f

    def product(self,f,cid="c1"):
        return next(p for p in f["cells"][0]["products"] if p["candidate_id"]==cid)

    def delta(self,b,a):
        # These synthetic comparisons represent explicitly dated baseline/current snapshots.
        b=copy.deepcopy(b);b["current_as_of"]=self.run["baseline_as_of"]
        rows,p=compare_final(b,a,self.run)
        self.assertEqual(1,len(rows))
        self.assertFalse(any(x.code.startswith("E_") for x in p))
        return rows[0],p

    def test_exact_historical_claim(self):
        f=self.final();p=self.product(f)
        self.assertEqual("supported",p["historical_state"])
        self.assertEqual(["e1"],p["historical_evidence_ids"])
        self.assertEqual("supported",f["cells"][0]["historical_state"])

    def test_legacy_boolean_alone_not_history(self):
        self.decision("c1")["historical_checks"]={"baseline_supported":True}
        f=self.final()
        self.assertEqual("available",f["cells"][0]["final_status"])
        self.assertTrue(f["coverage_complete"])
        self.assertEqual("open",self.product(f)["historical_state"])

    def test_mixed_history_preserved(self):
        self.add_product("c2");self.add_product("c3")
        self.decision("c3")["historical_checks"]={"baseline_supported":False}
        f=self.final()
        self.assertEqual(["supported","supported","open"],[self.product(f,c)["historical_state"] for c in ("c1","c2","c3")])
        self.assertEqual("open",f["cells"][0]["historical_state"])
        self.assertTrue(f["coverage_complete"])

    def test_missing_historical_id_error(self):
        self.set_history("c1","missing")
        _,p=derive_final(self.run,self.r,self.v,self.cat)
        self.assertIn("E_REF",{x.code for x in p})

    def test_foreign_historical_id_error(self):
        self.add_product("c2");self.set_history("c1","e2")
        _,p=derive_final(self.run,self.r,self.v,self.cat)
        self.assertIn("E_REF",{x.code for x in p})

    def test_unapproved_own_historical_evidence_open(self):
        e=copy.deepcopy(self.r["evidence"][0]);e["evidence_id"]="own-unapproved"
        self.r["evidence"].append(e);self.candidate("c1")["evidence_ids"].append(e["evidence_id"])
        self.set_history("c1",e["evidence_id"])
        f=self.final()
        self.assertEqual("open",self.product(f)["historical_state"])
        self.assertEqual("available",f["cells"][0]["final_status"])

    def test_historical_scope_not_confirmed(self):
        self.decision("c1")["historical_checks"]["historical_scope_matches"]=False
        self.assertEqual("open",self.product(self.final())["historical_state"])

    def test_old_non_status_evidence_not_historical(self):
        # FIX-08 requires a separate actual status anchor for current approval.
        current=copy.deepcopy(self.r["evidence"][0])
        current.update(evidence_id="current-status",supports_fields=["status"],temporal_basis="current_only")
        self.r["evidence"].append(current);self.candidate("c1")["evidence_ids"].append("current-status")
        self.decision("c1")["evidence_ids"].append("current-status")
        self.r["evidence"][0]["supports_fields"]=["communication_profiles"]
        f=self.final()
        self.assertEqual("available",f["cells"][0]["final_status"])
        self.assertEqual("open",self.product(f)["historical_state"])

    def test_current_only_not_historical(self):
        self.r["evidence"][0]["temporal_basis"]="current_only"
        self.assertEqual("open",self.product(self.final())["historical_state"])

    def test_expired_evidence_not_historical(self):
        # An expired historic source cannot establish current availability either.
        self.r["evidence"][0]["valid_to"]="2026-06-28"
        f=self.final()
        self.assertIsNone(f["cells"][0]["final_status"])
        self.assertEqual("open",f["historical_claims"][0]["historical_state"])

    def test_family_with_explicit_exact_scope(self):
        scope="SYNTHETIC Family A/B; all documented variants"
        self.candidate("c1")["product_scope"]=scope
        self.decision("c1")["approved_scope"]=scope
        self.r["evidence"][0]["claim_scope"]=scope
        f=self.final()
        self.assertEqual(1,len(f["cells"][0]["products"]))
        self.assertEqual("supported",self.product(f)["historical_state"])

    def test_narrower_approved_scope_requires_new_candidate(self):
        self.decision("c1")["approved_scope"]="Only one variant"
        f=self.final()
        self.assertIsNone(f["cells"][0]["final_status"])
        self.assertFalse(f["coverage_complete"])

    def test_category_plan_remains_possible(self):
        self.run["rule_version"]="1.1"
        self.candidate("c1").update(scope_kind="category",integration="unknown",mode=None,communication_profiles=[])
        self.set_status("c1","planned")
        self.decision("c1")["checks"]["product_identified"]=None
        f=self.final()
        self.assertEqual("planned",f["cells"][0]["final_status"])
        self.assertEqual("category",self.product(f)["scope_kind"])
        self.assertEqual("supported",self.product(f)["historical_state"])

    def test_additional_launch_not_first_coverage(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available");eid=self.add_event("c2")
        new=self.final();r,_=self.delta(old,new)
        self.assertEqual(("changed","market_event","yes"),(r["delta_type"],r["change_cause"],r["market_change"]))
        self.assertEqual(["c2"],[p["new_candidate_id"] for p in r["product_changes"]])
        self.assertEqual("new",r["product_changes"][0]["delta_type"])
        self.assertEqual([eid],r["evidence_ids"])

    def test_first_discovery_older_product(self):
        old=self.final();self.add_product("c2")
        r,_=self.delta(old,self.final())
        self.assertEqual(("changed","baseline_correction","no"),(r["delta_type"],r["change_cause"],r["market_change"]))
        self.assertEqual(["e2"],r["product_changes"][0]["evidence_ids"])

    def test_newly_found_product_history_open(self):
        old=self.final();self.add_product("c2")
        self.decision("c2")["historical_checks"]={"baseline_supported":False}
        r,_=self.delta(old,self.final())
        self.assertEqual("unclear",r["delta_type"])
        self.assertEqual("unclear",r["product_changes"][0]["delta_type"])

    def test_individual_discontinuation_not_category_loss(self):
        self.add_product("c2");old=self.final()
        self.set_status("c2","not_available",product_negative=True)
        self.add_event("c2","discontinuation")
        new=self.final();r,_=self.delta(old,new)
        self.assertEqual("available",new["cells"][0]["final_status"])
        self.assertEqual("product",self.product(new,"c2")["negative_scope"])
        self.assertEqual("changed",r["delta_type"])
        self.assertEqual("removed",r["product_changes"][0]["delta_type"])
        self.assertEqual("yes",r["market_change"])

    def test_product_negative_alone_not_category_negative(self):
        self.set_status("c1","not_available",product_negative=True)
        f=self.final()
        self.assertTrue(f["coverage_complete"])
        self.assertEqual("no_info",f["cells"][0]["final_status"])
        self.assertEqual("not_available",self.product(f)["claim_status"])

    def test_two_launches_preserve_two_event_dates(self):
        self.add_product("c2","planned");self.add_product("c3","planned");old=self.final()
        for cid,date in (("c2","2026-09-01"),("c3","2026-10-01")):
            self.set_status(cid,"available");self.add_event(cid,date=date)
        r,_=self.delta(old,self.final())
        self.assertEqual("changed",r["delta_type"])
        self.assertEqual("yes",r["market_change"])
        self.assertIsNone(r["event_date"])
        self.assertEqual(["event-c2","event-c3"],r["evidence_ids"])
        self.assertEqual({"2026-09-01","2026-10-01"},{e["event_date"] for p in r["product_changes"] for e in p["events"]})

    def test_multiple_sources_same_event_preserved(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available")
        self.add_event("c2",suffix="-a");self.add_event("c2",suffix="-b")
        r,_=self.delta(old,self.final())
        self.assertEqual(["event-c2-a","event-c2-b"],r["evidence_ids"])
        self.assertEqual("2026-10-01",r["event_date"])

    def test_conflicting_dates_same_exact_event_unclear(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available")
        self.add_event("c2",date="2026-09-01",suffix="-a");self.add_event("c2",suffix="-b")
        r,_=self.delta(old,self.final())
        self.assertEqual("unclear",r["delta_type"])
        self.assertEqual([],r["evidence_ids"])

    def test_current_history_and_in_window_launch_conflict(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available");self.add_event("c2");self.set_history("c2","e2")
        r,_=self.delta(old,self.final())
        self.assertEqual("unclear",r["delta_type"])

    def test_event_on_unchanged_product_not_borrowed(self):
        self.add_product("c2","planned");old=self.final()
        self.add_event("c1")
        self.set_status("c2","available");self.decision("c2")["historical_checks"]={"baseline_supported":False}
        r,_=self.delta(old,self.final())
        self.assertEqual("unclear",r["delta_type"])
        self.assertEqual([],r["evidence_ids"])

    def test_explicit_event_not_in_review_has_no_market_claim(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available");self.add_event("c2",approved=False)
        new=self.final();r,_=self.delta(old,new)
        self.assertEqual([],self.product(new,"c2")["event_evidence_ids"])
        self.assertEqual("unclear",r["delta_type"])

    def test_changed_candidate_id_not_business_change(self):
        old=self.final();new=copy.deepcopy(old)
        new["cells"][0]["products"][0]["candidate_id"]="new-run-local-id"
        new["cells"][0]["approved_candidate_ids"]=["new-run-local-id"]
        # Rename consistently within the new run; a dangling local evidence reference is not equivalent.
        for c in new["candidates"]:
            if c["candidate_id"]=="c1":c["candidate_id"]="new-run-local-id"
        for e in new["evidence"]:
            if e["candidate_id"]=="c1":e["candidate_id"]="new-run-local-id"
        for k in new["criteria"]:
            if k["candidate_id"]=="c1":k["candidate_id"]="new-run-local-id"
        r,_=self.delta(old,new)
        self.assertEqual("unchanged",r["delta_type"])
        self.assertEqual([],r["product_changes"])

    def test_duplicate_identity_unclear(self):
        old=self.final();new=copy.deepcopy(old)
        new["cells"][0]["products"].append(copy.deepcopy(self.product(new)))
        r,p=self.delta(old,new)
        self.assertEqual("unclear",r["delta_type"])
        self.assertIn("W_PRODUCT_IDENTITY_OPEN",{x.code for x in p})

    def test_old_single_claim_without_metadata_not_invented(self):
        old=self.final();new=copy.deepcopy(old)
        for k in ("claim_status","mode","approved_profiles","historical_state","historical_evidence_ids","event_evidence_ids"):
            self.product(old).pop(k,None)
        self.assertEqual("unchanged",self.delta(old,new)[0]["delta_type"])
        old["cells"][0]["final_status"]="planned"
        self.add_event("c1")
        r,_=self.delta(old,self.final())
        # A dated and approved old state no longer needs its own earlier history.
        self.assertEqual("new",r["delta_type"])

    def test_old_missing_claim_status_multiple_products_unclear(self):
        self.add_product("c2");old=self.final();new=copy.deepcopy(old)
        for p in old["cells"][0]["products"]:p.pop("claim_status")
        r,_=self.delta(old,new)
        self.assertEqual("unclear",r["delta_type"])

    def test_missing_product_not_discontinued(self):
        self.add_product("c2");old=self.final();new=copy.deepcopy(old)
        new["cells"][0]["products"]=[self.product(new,"c1")]
        new["cells"][0]["approved_candidate_ids"]=["c1"]
        r,_=self.delta(old,new)
        self.assertEqual("unclear",r["delta_type"])
        self.assertEqual("unclear",r["product_changes"][0]["delta_type"])

    def test_no_info_to_launch_not_first_category_availability(self):
        old=self.final()
        old["cells"][0].update(final_status="no_info",products=[],approved_candidate_ids=[],approved_profiles=[],historical_state="not_applicable")
        self.add_event("c1")
        r,_=self.delta(old,self.final())
        self.assertEqual("changed",r["delta_type"])
        self.assertEqual("new",r["product_changes"][0]["delta_type"])

    def test_incomplete_coverage_overrides_product_event(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available");self.add_event("c2")
        new=self.final();new["cells"][0]["complete"]=False
        r,_=self.delta(old,new)
        self.assertEqual("unclear",r["delta_type"])
        self.assertEqual([],r["product_changes"])

    def test_history_and_delta_export(self):
        self.add_product("c2","planned");old=self.final()
        self.set_status("c2","available");self.add_event("c2")
        new,p=derive_final(self.run,self.r,self.v,self.cat)
        r,_=self.delta(old,new)
        for language,source,review,delta in (("de","Quellenverzeichnis","Prüfstand","Delta- und Change-Log"),
            ("en","Sources","Review status","Change log")):
            run=copy.deepcopy(self.run);run["language"]=language
            sheets={s["name"]:s for s in build_report_sheets(run,new,[r],self.cat)}
            headers=[v[0] for v in sheets[delta]["rows"][0]]
            self.assertIn("event-c2",str(sheets[delta]["rows"][1][headers.index("Product changes" if language=="en" else "Produktänderungen")]))
            self.assertIn("c2",str(sheets[review]["rows"][1][-2]))
            self.assertIn("e1",str(sheets[review]["rows"][1][-1]))
            self.assertTrue(any(row[0]=="event-c2" and row[-1]=="yes" for row in sheets[source]["rows"][1:]))
        self.assertIn("Historisch offene Einzelclaims: 1",render_quality(self.run,new,p))
