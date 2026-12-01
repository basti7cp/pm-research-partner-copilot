"""FIX-08: explicit synthetic source-use assertions, never market evidence."""
import copy
import json
import unittest
from helpers import approved_case,catalog_fixture
from review_state import derive_final
from build_excel import build_report_sheets
from quality_report import render_quality
from source_weighting import source_eligible


class SourceWeightingTests(unittest.TestCase):
    def setUp(self):
        self.run,self.r,self.v=approved_case()
        self.cat=catalog_fixture()
        self.d=self.v["decisions"][0]
        self.d["evidence_assessments"]=[self.assessment("e1",fields=["status","communication_profiles"],profiles=["PROFINET"])]

    def assessment(self,eid,usage="decisive",fields=None,profiles=None,status="available"):
        fields=list(fields or [])
        return {"evidence_id":eid,"usage":usage,"approved_fields":fields,
                "status_supported":status if "status" in fields else None,
                "approved_profiles":list(profiles or []),"scope_matches":True,
                "authenticity_checked":True,"direct_claim":usage=="decisive",
                "reason":"Synthetic exact evidence assertion"}

    def add_evidence(self,eid,source_type="official_manual",relationship="support",
                     fields=None,usage="decisive",profiles=None,status="available",access="retrieved"):
        fields=list(fields or ["status"])
        s=copy.deepcopy(self.r["sources"][0])
        s.update(source_id="s-"+eid,source_type=source_type,url="https://example.invalid/"+eid,access_state=access)
        self.r["sources"].append(s)
        e=copy.deepcopy(self.r["evidence"][0])
        e.update(evidence_id=eid,source_id=s["source_id"],relationship=relationship,supports_fields=fields)
        self.r["evidence"].append(e);self.r["candidates"][0]["evidence_ids"].append(eid)
        self.d["evidence_ids"].append(eid)
        self.d["evidence_assessments"].append(self.assessment(eid,usage,fields if usage=="decisive" else [],profiles,status))
        return e

    def result(self):
        return derive_final(self.run,self.r,self.v,self.cat)

    def accepted(self,status="available"):
        f,p=self.result()
        self.assertFalse(any(x.code.startswith("E_") for x in p),str(p))
        self.assertEqual(status,f["cells"][0]["final_status"])
        self.assertTrue(f["coverage_complete"])
        return f

    def withheld(self):
        f,p=self.result()
        self.assertFalse(any(x.code.startswith("E_") for x in p),str(p))
        self.assertIsNone(f["cells"][0]["final_status"])
        self.assertFalse(f["coverage_complete"])
        return f,p

    def error(self,code):
        f,p=self.result()
        self.assertIn(code,{x.code for x in p})
        self.assertIsNone(f["cells"][0]["final_status"])

    def planned(self):
        self.d.update(final_status="planned",approved_profiles=[])
        self.d["checks"].update(explicit_official_plan=True,plan_scope_matches=True)
        self.r["candidates"][0]["provisional_status"]="planned"
        self.r["evidence"][0]["supports_fields"]=["status"]
        self.d["evidence_assessments"]=[self.assessment("e1",fields=["status"],status="planned")]

    def resolve(self,eid,refs=None):
        self.d["resolved_contradiction_ids"]=[eid]
        self.d["contradiction_resolutions"]=[{"contradiction_id":eid,
            "resolution_evidence_ids":refs or ["e1"],"reason":"Synthetic exact scope distinction"}]

    def test_direct_official_status_anchor(self):
        f=self.accepted()
        self.assertEqual(["e1"],f["cells"][0]["products"][0]["status_anchor_ids"])
        self.assertEqual(["PROFINET"],f["cells"][0]["approved_profiles"])

    def test_no_direct_claim(self):
        self.d["evidence_assessments"][0]["direct_claim"]=False
        self.withheld()

    def test_anchor_without_status(self):
        self.r["evidence"][0]["supports_fields"]=["communication_profiles"]
        self.d["evidence_assessments"]=[self.assessment("e1",fields=["communication_profiles"],profiles=["PROFINET"])]
        self.withheld()

    def test_status_support_without_anchor(self):
        self.r["evidence"][0]["relationship"]="support"
        self.withheld()

    def test_scope_and_authenticity_required(self):
        for flag in ("scope_matches","authenticity_checked"):
            with self.subTest(flag=flag):
                self.d["evidence_assessments"][0][flag]=False
                self.withheld()
                self.d["evidence_assessments"][0][flag]=True

    def test_roadmap_planning_allowed(self):
        self.planned();self.r["sources"][0]["source_type"]="official_roadmap"
        self.accepted("planned")

    def test_roadmap_not_current_availability(self):
        self.r["sources"][0]["source_type"]="official_roadmap"
        self.withheld()

    def test_category_plan_preserved(self):
        self.planned();self.run["rule_version"]="1.1"
        self.r["candidates"][0].update(scope_kind="category",integration="unknown",mode=None,communication_profiles=[])
        self.d["checks"]["product_identified"]=None
        self.r["sources"][0]["source_type"]="official_roadmap"
        self.assertEqual("category",self.accepted("planned")["cells"][0]["products"][0]["scope_kind"])

    def test_official_release_explicit_availability(self):
        self.r["sources"][0]["source_type"]="official_release"
        self.accepted()

    def test_certificate_alone_not_market_availability(self):
        self.r["sources"][0]["source_type"]="official_certificate"
        self.withheld()

    def test_certificate_can_support_exact_profile(self):
        self.d["evidence_assessments"]=[self.assessment("e1",fields=["status"])]
        self.add_evidence("cert",source_type="official_certificate",fields=["communication_profiles"],profiles=["PROFINET"])
        self.assertEqual(["PROFINET"],self.accepted()["cells"][0]["approved_profiles"])

    def test_third_party_alone_not_status(self):
        self.r["sources"][0]["source_type"]="third_party"
        self.withheld()

    def test_secondary_context_does_not_block(self):
        self.add_evidence("article",source_type="third_party",usage="context")
        p=self.accepted()["cells"][0]["products"][0]
        self.assertEqual(["article"],p["context_evidence_ids"])
        self.assertEqual(["e1"],p["evidence_ids"])

    def test_inaccessible_context_not_factual_evidence(self):
        self.add_evidence("article",source_type="third_party",usage="context",access="inaccessible")
        f=self.accepted()
        a=next(a for a in f["evidence_review"] if a["evidence_id"]=="article")
        self.assertEqual([],a["effective_fields"])

    def test_snippet_not_status_anchor(self):
        self.r["sources"][0]["source_type"]="search_result"
        self.withheld()

    def test_many_context_sources_not_primary_substitute(self):
        self.d["evidence_assessments"]=[self.assessment("e1","context")]
        for n in range(4):self.add_evidence("article"+str(n),source_type="third_party",usage="context")
        self.d["confidence"]=100
        self.withheld()

    def test_confidence_94_blocks(self):
        self.d["confidence"]=94
        self.withheld()

    def test_confidence_99_cannot_override_status_mismatch(self):
        self.d["confidence"]=99
        self.d["evidence_assessments"][0]["status_supported"]="planned"
        self.withheld()

    def test_pdf_must_be_visually_checked(self):
        self.r["sources"][0]["url"]="https://example.invalid/test.pdf"
        self.r["evidence"][0]["pdf_visual_check"]="not_applicable"
        self.withheld()

    def test_unresolved_conflict_blocks_even_if_not_in_review(self):
        self.add_evidence("contra",source_type="third_party",relationship="contradicts",usage="conflict")
        self.d["evidence_ids"].remove("contra");self.d["evidence_assessments"].pop()
        self.withheld()

    def test_resolution_requires_explicit_record(self):
        self.add_evidence("contra",relationship="contradicts",usage="conflict")
        self.d["resolved_contradiction_ids"]=["contra"]
        self.withheld()

    def test_explicit_resolved_secondary_conflict(self):
        self.add_evidence("contra",source_type="third_party",relationship="contradicts",usage="conflict")
        self.resolve("contra")
        f=self.accepted()
        self.assertEqual(["contra"],f["cells"][0]["products"][0]["resolved_conflict_ids"])
        a=next(a for a in f["evidence_review"] if a["evidence_id"]=="contra")
        self.assertTrue(a["conflict_resolved"])
        self.assertEqual([],a["effective_fields"])

    def test_inaccessible_conflict_not_resolved(self):
        self.add_evidence("contra",relationship="contradicts",usage="conflict",access="inaccessible")
        self.resolve("contra")
        self.withheld()

    def test_conflict_cannot_be_context(self):
        self.add_evidence("contra",relationship="contradicts",usage="context")
        self.error("E_REVIEW_TARGET")

    def test_unrelated_resolution_cannot_override_status_conflict(self):
        self.add_evidence("contra",relationship="contradicts",usage="conflict")
        self.add_evidence("profile-only",fields=["communication_profiles"],profiles=["PROFINET"])
        self.resolve("contra",["profile-only"])
        self.withheld()

    def test_search_snippet_conflict_requires_actual_source(self):
        self.add_evidence("contra",source_type="search_result",relationship="contradicts",usage="conflict")
        self.resolve("contra")
        self.withheld()

    def test_context_cannot_resolve_conflict(self):
        self.add_evidence("contra",relationship="contradicts",usage="conflict")
        self.add_evidence("article",source_type="third_party",usage="context")
        self.resolve("contra",["article"])
        self.withheld()

    def test_unlinked_assessment_is_error(self):
        self.d["evidence_assessments"].append(self.assessment("missing",fields=["status"]))
        self.error("E_REF")

    def test_foreign_candidate_evidence_is_error(self):
        c=copy.deepcopy(self.r["candidates"][0])
        c.update(candidate_id="c2",product_scope_id="different",product_scope="SYNTHETIC different",evidence_ids=["e2"])
        self.r["candidates"].append(c);self.r["coverage"][0]["candidate_ids"].append("c2")
        e=copy.deepcopy(self.r["evidence"][0]);e.update(evidence_id="e2",candidate_id="c2");self.r["evidence"].append(e)
        self.d["evidence_assessments"].append(self.assessment("e2",fields=["status"]))
        self.error("E_REF")

    def test_unsupported_field_rejected(self):
        self.d["evidence_assessments"][0]["approved_fields"].append("license_model")
        self.error("E_REVIEW_TARGET")

    def test_duplicate_assessment_rejected(self):
        self.d["evidence_assessments"].append(copy.deepcopy(self.d["evidence_assessments"][0]))
        self.error("E_REVIEW_CONFLICT")

    def test_only_explicitly_supported_profile_released(self):
        self.r["candidates"][0]["communication_profiles"].append("Modbus TCP")
        self.d["approved_profiles"].append("Modbus TCP")
        f=self.accepted()
        self.assertEqual(["PROFINET"],f["cells"][0]["approved_profiles"])
        self.assertEqual(["PROFINET"],f["cells"][0]["products"][0]["approved_profiles"])

    def test_context_profile_not_released(self):
        self.d["evidence_assessments"]=[self.assessment("e1",fields=["status"])]
        self.add_evidence("article",source_type="third_party",fields=["communication_profiles"],usage="context")
        self.assertEqual([],self.accepted()["cells"][0]["approved_profiles"])

    def test_context_history_cannot_be_released(self):
        self.add_evidence("historic",usage="context")
        self.d["historical_checks"]={"baseline_supported":True,"historical_scope_matches":True,
            "historical_evidence_ids":["historic"],"reason":"Synthetic history request"}
        p=self.accepted()["cells"][0]["products"][0]
        self.assertEqual("open",p["historical_state"])
        self.assertEqual([],p["historical_evidence_ids"])

    def test_context_event_cannot_be_released(self):
        e=self.add_evidence("event",usage="context",fields=["event_date"])
        e.update(temporal_basis="dated_event",event_type="availability_start",event_date="2026-10-01")
        self.d["event_checks"]={"event_scope_matches":True,"event_evidence_ids":["event"],"reason":"Synthetic event request"}
        self.assertEqual([],self.accepted()["cells"][0]["products"][0]["event_evidence_ids"])

    def test_legacy_missing_assessment_stays_open(self):
        self.d.pop("evidence_assessments")
        f,p=self.withheld()
        self.assertIn("W_STATUS_ANCHOR_OPEN",{x.code for x in p})
        self.assertEqual("unassessed",f["evidence_review"][0]["usage"])
        self.assertEqual([],f["evidence_review"][0]["effective_fields"])

    def test_missing_assessment_for_one_review_reference(self):
        self.add_evidence("extra",usage="context")
        self.d["evidence_assessments"].pop()
        self.withheld()

    def test_criterion_requires_own_decisive_field(self):
        e=self.add_evidence("license",fields=["license_model"],usage="context")
        self.r["criteria"]=[{"criterion_id":"k1","candidate_id":"c1","key":"license_model","value":"synthetic license","evidence_ids":["license"]}]
        d=copy.deepcopy(self.d)
        d.update(decision_id="criterion-d",target_type="criterion",target_id="k1",final_status=None,
                 evidence_ids=["license"],approved_profiles=[],checks={"criterion_value_supported":True},
                 evidence_assessments=[self.assessment("license","context")])
        self.v["decisions"].append(d)
        f,p=self.result();self.assertIsNone(f["criteria"][0]["value"])
        self.assertEqual("available",f["cells"][0]["final_status"])
        d["evidence_assessments"]=[self.assessment("license",fields=["license_model"])]
        self.assertEqual("synthetic license",self.result()[0]["criteria"][0]["value"])

    def test_excel_and_report_show_effective_fields(self):
        self.add_evidence("article",source_type="third_party",usage="context")
        f,p=self.result();self.assertTrue(f["coverage_complete"])
        for lang,name,header in (("de","Quellenverzeichnis","Freigegebene Felder"),("en","Sources","Released fields")):
            run=copy.deepcopy(self.run);run["language"]=lang
            sheet=next(s for s in build_report_sheets(run,f,[],self.cat) if s["name"]==name)
            headers=[v[0] for v in sheet["rows"][0]]
            index=headers.index(header)
            row=next(row for row in sheet["rows"][1:] if row[0]=="article")
            # table_sheet serializes structured values as JSON text for Excel.
            self.assertEqual([],json.loads(row[index]))
            primary=next(row for row in sheet["rows"][1:] if row[0]=="e1")
            self.assertEqual({"status","communication_profiles"},set(json.loads(primary[index])))
        audit=next(a for a in f["evidence_review"] if a["evidence_id"]=="article")
        self.assertEqual([],audit["effective_fields"])
        self.assertIn("Kontextbewertungen: 1",render_quality(self.run,f,p))

    def test_verification_legacy_route_unchanged(self):
        run,r,v=approved_case("verification")
        f,p=derive_final(run,r,v,self.cat)
        self.assertEqual("available",f["cells"][0]["final_status"])
        self.assertTrue(f["coverage_complete"])
        self.assertNotIn("evidence_review",f)

    def test_source_eligibility_not_a_points_system(self):
        self.assertFalse(source_eligible("official_roadmap","event_date","available"))
        self.assertFalse(source_eligible("official_certificate","status","available"))
        self.assertTrue(source_eligible("official_certificate","communication_profiles","available"))
        self.assertTrue(source_eligible("official_roadmap","status","planned"))
