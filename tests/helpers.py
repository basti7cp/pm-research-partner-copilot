"""Synthetic fixtures; never market evidence."""
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
COMPANIES = ["krohne","endress_hauser","emerson","vega","wika","abb","honeywell","yokogawa","siemens","schneider_electric","jumo","ifm"]
PRINCIPLES = ["coriolis","electromagnetic","variable_area","ultrasonic","vortex","pressure","level","temperature"]
def catalog_fixture():
    return {"schema_version":"1.0","companies":dict(zip(COMPANIES,["KROHNE","Endress+Hauser","Emerson","VEGA","WIKA","ABB","Honeywell","Yokogawa","Siemens","Schneider Electric","JUMO","ifm electronic"])),
      "principles":dict(zip(PRINCIPLES,["Coriolis","Magnetisch-induktiv","Schwebekörper","Ultraschall","Vortex","Druck","Füllstand","Temperatur"])),
      "technologies":{"ethernet_apl":"Ethernet-APL","poe":"PoE","podl":"PoDL","verification":"Verifikation"},
      "statuses":{"available":"verfügbar","planned":"in Planung","no_info":"keine Infos","not_available":"nicht vorhanden"}}
def run_fixture(company_ids=None, principle_ids=None, technology_ids=None):
    return {"schema_version":"1.0","run_id":"synthetic-001","route_id":"ethernet","run_kind":"market_update",
      "baseline_id":"synthetic-baseline","baseline_as_of":"2026-06-29","current_as_of":"2026-10-19","language":"de",
      "scope":{"company_ids":COMPANIES if company_ids is None else company_ids,
               "principle_ids":PRINCIPLES if principle_ids is None else principle_ids,
               "technology_ids":["ethernet_apl","poe","podl"] if technology_ids is None else technology_ids},
      "instruction_refs":[],"baseline_sha256":"0"*64,"rule_version":"1.0","execution_context":{},
      "review_policy":"self_allowed","created_at":"2026-10-19T14:00:00Z"}
def empty_research(run, catalog):
    from contracts import expected_keys
    return {"schema_version":"1.0","coverage":[{"coverage_id":"|".join(k),"company_id":k[0],"principle_id":k[1],"technology_id":k[2],
       "research_state":"not_started","review_state":"not_started","candidate_ids":[],"search_ids":[],"provisional_status":None,"block_reason":None}
       for k in sorted(expected_keys(run,catalog))],"candidates":[],"sources":[],"evidence":[],"criteria":[],"searches":[]}
def approved_case(technology_id="ethernet_apl"):
    run=run_fixture(["krohne"],["coriolis"],[technology_id])
    if technology_id=="verification":run["route_id"]="verification"
    research=empty_research(run,catalog_fixture());c=research["coverage"][0]
    c.update(research_state="searched",review_state="completed",candidate_ids=["c1"],search_ids=["q1"],provisional_status="available")
    research["searches"]=[{"search_id":"q1","coverage_ids":[c["coverage_id"]],"query":"synthetic fixture","domain_filter":[],
       "executed_at":"2026-10-19T14:00:00Z","outcome":"relevant_found","result_source_ids":["s1"]}]
    research["candidates"]=[{"candidate_id":"c1","coverage_id":c["coverage_id"],"product_scope":"SYNTHETIC TEST DEVICE",
       "product_scope_id":"test-device","solution_name":"Test verification" if technology_id=="verification" else None,
       "integration":"built_in","mode":None,"provisional_status":"available","communication_profiles":["PROFINET"] if technology_id=="ethernet_apl" else [],
       "evidence_ids":["e1"],"search_ids":["q1"],"open_gaps":[],"origin":{"kind":"research"}}]
    research["sources"]=[{"source_id":"s1","title":"Synthetic test source","url":"https://example.invalid/synthetic",
       "publisher":"Fixture","source_type":"official_manual","retrieved_at":"2026-10-19","access_state":"retrieved",
       "publication_date":"2026-01-01","revision_date":"2026-01-01","local_copy_ref":None,"content_sha256":None}]
    research["evidence"]=[{"evidence_id":"e1","source_id":"s1","candidate_id":"c1","claim_scope":"SYNTHETIC",
       "locator":"Test section","paraphrase":"Synthetic supported device","relationship":"anchor",
       "supports_fields":["status","communication_profiles"],"temporal_basis":"dated_document","valid_from":None,"valid_to":None,
       "event_type":None,"event_date":None,"pdf_visual_check":"passed","checked_at":"2026-10-19","check_note":"synthetic only"}]
    checks={k:True for k in ["product_identified","principle_identified","source_scope_matches","source_authenticity_checked",
       "technology_or_function_explicit","pdf_requirement_met","negative_test_passed"]}
    if technology_id=="verification":checks.update(direct_product_function_link=True,active_or_guided_execution=True,documented_result=True)
    review={"schema_version":"1.0","run_id":run["run_id"],"snapshot_ref":"round-001.json","snapshot_sha256":"0"*64,
       "reviewer_identity":"synthetic-self-review","review_kind":"self","decisions":[{"decision_id":"d1","target_id":"c1",
       "target_type":"candidate","outcome":"approved","final_status":"available","approved_scope":"SYNTHETIC TEST DEVICE",
       "evidence_ids":["e1"],"approved_profiles":["PROFINET"] if technology_id=='ethernet_apl' else [],"checks":checks,"historical_checks":{"baseline_supported":True},"confidence":95,
       "reason":"Synthetic fixture","open_gaps":[],"reviewed_at":"2026-10-19","supersedes_decision_id":None}]}
    return run,research,review

