"""Version 1 research contract. Structural validation is not content approval."""
from dataclasses import dataclass
from datetime import date,datetime
from itertools import product
from collections import Counter
from pathlib import Path
import re
from storage import read_json

@dataclass(frozen=True)
class Problem:
    code: str
    path: str
    message: str

STATUSES={"available","planned","no_info","not_available"}
SCOPE_KINDS={"product","category"}
CATEGORY_PLANNING_RULE_VERSION="1.1"
COMMON_CHECKS={"product_identified","principle_identified","source_scope_matches","source_authenticity_checked",
               "technology_or_function_explicit","pdf_requirement_met","negative_test_passed"}
VERIFY_CHECKS={"direct_product_function_link","active_or_guided_execution","documented_result"}
LIST_IDS={"coverage":"coverage_id","candidates":"candidate_id","sources":"source_id",
          "evidence":"evidence_id","criteria":"criterion_id","searches":"search_id"}

def load_catalog(path: Path)->dict:
    return read_json(path)

def expected_keys(run:dict,catalog:dict)->set:
    scope=run.get("scope",{})
    return set(product(scope.get("company_ids",[]),scope.get("principle_ids",[]),scope.get("technology_ids",[])))

def valid_date(value):
    try:
        return isinstance(value,str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}",value)) and bool(date.fromisoformat(value))
    except ValueError:return False

def valid_time(value):
    if valid_date(value):return True
    try:
        return isinstance(value,str) and datetime.fromisoformat(value.replace("Z","+00:00")).tzinfo is not None
    except ValueError:return False

def validate_contract(run:dict,research:dict,catalog:dict)->list[Problem]:
    errors=[]
    def err(code,path,msg):errors.append(Problem(code,path,msg))
    def enum(obj,k,allowed,path,nullable=False):
        v=obj.get(k)
        if not ((nullable and v is None) or (isinstance(v,str) and v in allowed)):
            err("E_ENUM",path+"."+k,"Invalid value: "+repr(v))
    if not isinstance(run,dict) or not isinstance(research,dict):
        return [Problem("E_SCHEMA","root","Run and research must be objects")]
    for obj,name in [(run,"run"),(research,"research")]:
        if obj.get("schema_version")!="1.0":err("E_SCHEMA",name,"schema_version must be 1.0")
    for k in ["run_id","baseline_id","rule_version"]:
        if not isinstance(run.get(k),str) or not run[k]:err("E_SCHEMA","run."+k,"Nonempty string required")
    enum(run,"route_id",{"ethernet","verification"},"run")
    enum(run,"run_kind",{"baseline_audit","market_update"},"run")
    enum(run,"language",{"de","en"},"run")
    enum(run,"review_policy",{"self_allowed","independent_required","human_required"},"run")
    if not valid_time(run.get("created_at")):err("E_SCHEMA","run.created_at","ISO date/time required")
    for k in ["baseline_as_of","current_as_of"]:
        if not valid_date(run.get(k)):err("E_SCHEMA","run."+k,"ISO date required")
    if all(valid_date(run.get(k)) for k in ["baseline_as_of","current_as_of"]) and run["current_as_of"]<run["baseline_as_of"]:
        err("E_SCHEMA","run.current_as_of","Current date precedes baseline")
    if not isinstance(run.get("baseline_sha256"),str) or not re.fullmatch("[0-9a-f]{64}",run["baseline_sha256"]):
        err("E_SCHEMA","run.baseline_sha256","SHA256 required")
    if not isinstance(run.get("instruction_refs"),list) or not isinstance(run.get("execution_context"),dict):
        err("E_SCHEMA","run","instruction_refs list and execution_context object required")
    for ref in run.get("instruction_refs",[]) if isinstance(run.get("instruction_refs"),list) else []:
        if not isinstance(ref,dict) or not ref.get("path") or not re.fullmatch("[0-9a-f]{64}",str(ref.get("sha256",""))):
            err("E_SCHEMA","run.instruction_refs","Path and SHA256 required")
    scope=run.get("scope",{})
    if not isinstance(scope,dict):scope={};err("E_SCHEMA","run.scope","Object required")
    good_scope=True
    for field,group in [("company_ids","companies"),("principle_ids","principles"),("technology_ids","technologies")]:
        vals=scope.get(field)
        if not isinstance(vals,list) or not vals or any(not isinstance(v,str) for v in vals):
            err("E_SCHEMA","run.scope."+field,"Nonempty string list required");good_scope=False;continue
        if len(vals)!=len(set(vals)):err("E_SCOPE_DUPLICATE","run.scope."+field,"Duplicate scope ID")
        if any(v not in catalog.get(group,{}) for v in vals):err("E_ENUM","run.scope."+field,"Unknown catalog ID")
    techs=scope.get("technology_ids",[])
    if isinstance(techs,list):
        allowed={"ethernet_apl","poe","podl"} if run.get("route_id")=="ethernet" else {"verification"}
        if any(v not in allowed for v in techs):err("E_ENUM","run.scope.technology_ids","Technology incompatible with route")
    collections={}
    for name,idfield in LIST_IDS.items():
        vals=research.get(name)
        if not isinstance(vals,list):err("E_SCHEMA",name,"List required");vals=[]
        good=[]
        for i,row in enumerate(vals):
            if not isinstance(row,dict) or not isinstance(row.get(idfield),str) or not row.get(idfield):
                err("E_SCHEMA",f"{name}[{i}]","Object with stable ID required");continue
            good.append(row)
        ids=[x[idfield] for x in good]
        if len(ids)!=len(set(ids)):err("E_SCOPE_DUPLICATE" if name=="coverage" else "E_REF",name,"Duplicate ID")
        collections[name]={x[idfield]:x for x in good}
    for name,fields in {'coverage':['candidate_ids','search_ids'],'candidates':['evidence_ids','search_ids','communication_profiles','open_gaps'],'evidence':['supports_fields'],'criteria':['evidence_ids'],'searches':['coverage_ids','result_source_ids']}.items():
        for rid,row in collections[name].items():
            for field in fields:
                if not isinstance(row.get(field),list) or any(not isinstance(v,str) for v in row[field]):
                    err('E_SCHEMA',rid+'.'+field,'String list required')
    if errors:return errors
    coverage=collections["coverage"];candidates=collections["candidates"];sources=collections["sources"];evidence=collections["evidence"]
    actual=[]
    for cid,c in coverage.items():
        key=tuple(c.get(k) for k in ["company_id","principle_id","technology_id"])
        if all(isinstance(v,str) for v in key):actual.append(key)
        else:err("E_SCHEMA",cid,"Coverage key strings required")
        enum(c,"research_state",{"not_started","searching","searched","blocked"},cid)
        enum(c,"review_state",{"not_started","in_review","completed","blocked"},cid)
        enum(c,"provisional_status",STATUSES,cid,True)
        if c.get("provisional_status")=="no_info" and (c.get("research_state")!="searched" or not c.get("search_ids")):
            err("E_SCHEMA",cid,"no_info requires completed documented search")
        if (c.get("research_state")=="blocked" or c.get("review_state")=="blocked") and (
                not isinstance(c.get("block_reason"),str) or not c["block_reason"].strip()):
            err("E_SCHEMA",cid,"Blocked item needs nonblank text reason")
    if good_scope:
        expected=expected_keys(run,catalog)
        if expected-set(actual):err("E_SCOPE_MISSING","coverage",f"Missing {len(expected-set(actual))} combinations")
        if set(actual)-expected:err("E_ENUM","coverage","Out of scope combinations")
        if any(v>1 for v in Counter(actual).values()):err("E_SCOPE_DUPLICATE","coverage","Duplicate combination")
    def refs(row,k,target,path):
        vals=row.get(k,[])
        if not isinstance(vals,list) or any(not isinstance(v,str) for v in vals):
            err("E_SCHEMA",path+"."+k,"ID list required");return
        for v in vals:
            if v not in target:err("E_REF",path+"."+k,"Unknown ID: "+v)
    for cid,c in coverage.items():
        refs(c,"candidate_ids",candidates,cid);refs(c,"search_ids",collections["searches"],cid)
        for v in c.get("candidate_ids",[]):
            if v in candidates and candidates[v].get("coverage_id")!=cid:err("E_REF",cid,"Candidate belongs to another coverage")
    for cid,c in candidates.items():
        if c.get("coverage_id") not in coverage:err("E_REF",cid,"Unknown coverage")
        elif cid not in coverage[c["coverage_id"]].get("candidate_ids",[]):err("E_REF",cid,"Candidate absent from coverage")
        for k in ["product_scope","product_scope_id"]:
            if not isinstance(c.get(k),str) or not c[k].strip():err("E_SCHEMA",cid+"."+k,"Nonblank product scope required")
        if c.get("mode") is not None and (not isinstance(c["mode"],str) or not c["mode"].strip()):
            err("E_SCHEMA",cid+".mode","Mode must be nonblank text or null")
        enum(c,"integration",{"built_in","external","hybrid","unknown"},cid)
        enum(c,"provisional_status",STATUSES,cid,True)
        if "scope_kind" in c:enum(c,"scope_kind",SCOPE_KINDS,cid)
        if c.get("scope_kind")=="category":
            if run.get("route_id")!="ethernet" or run.get("rule_version")!=CATEGORY_PLANNING_RULE_VERSION:
                err("E_SCHEMA",cid+".scope_kind","Category planning requires Ethernet rule version "+CATEGORY_PLANNING_RULE_VERSION)
            if c.get("provisional_status") not in (None,"planned"):
                err("E_SCHEMA",cid+".provisional_status","Category scope permits planning or open status only")
            if c.get("integration")!="unknown" or c.get("communication_profiles") or c.get("mode") is not None:
                err("E_SCHEMA",cid,"Category planning cannot assert product integration, profiles or mode")
        for k in ["communication_profiles","open_gaps"]:
            if not isinstance(c.get(k),list) or any(not isinstance(v,str) for v in c[k]):err("E_SCHEMA",cid+"."+k,"String list required")
        if run.get("route_id")=="ethernet":
            if "historical_only" in c and type(c["historical_only"]) is not bool:err("E_SCHEMA",cid,"historical_only must be boolean")
            if c.get("historical_only") is True and c.get("provisional_status") is not None:err("E_TEMPORAL",cid,"Historical-only candidate cannot assert a current provisional status")
            if "historical_work" in c:
                w=c["historical_work"]
                if not isinstance(w,dict) or w.get("research_state") not in ("not_started","searching","searched","blocked"):
                    err("E_TEMPORAL",cid,"Invalid historical work state")
                elif w["research_state"]=="blocked" and (not isinstance(w.get("block_reason"),str) or not w["block_reason"].strip()):
                    err("E_TEMPORAL",cid,"Historical block requires reason")
        if not isinstance(c.get("origin"),dict):err("E_SCHEMA",cid+".origin","Origin required")
        refs(c,"evidence_ids",evidence,cid);refs(c,"search_ids",collections["searches"],cid)
        for eid in c.get("evidence_ids",[]):
            if eid in evidence and evidence[eid].get("candidate_id")!=cid:err("E_REF",cid,"Evidence belongs to another candidate")
    for sid,s in sources.items():
        enum(s,"source_type",{"official_product","official_manual","official_release","official_certificate","official_roadmap","internal_primary","internal_secondary","third_party","search_result"},sid)
        enum(s,"access_state",{"retrieved","inaccessible","not_retrieved"},sid)
        if not (s.get("retrieved_at") is None and s.get("access_state")=="not_retrieved") and not valid_time(s.get("retrieved_at")):err("E_SCHEMA",sid,"Retrieval date/time required")
        for k in ["publication_date","revision_date"]:
            if s.get(k) is not None and not valid_date(s[k]):err("E_SCHEMA",sid+"."+k,"ISO date or null required")
        if not s.get("title") or not (s.get("url") or s.get("local_copy_ref")):err("E_SCHEMA",sid,"Source title and location required")
    for eid,e in evidence.items():
        if e.get("source_id") not in sources or e.get("candidate_id") not in candidates:err("E_REF",eid,"Unknown source or candidate")
        enum(e,"relationship",{"anchor","support","contradicts"},eid)
        if run.get("route_id")=="ethernet" and "pdf_required" in e and type(e["pdf_required"]) is not bool:
            err("E_SCHEMA",eid+".pdf_required","Explicit PDF requirement must be boolean")
        enum(e,"temporal_basis",{"current_only","dated_document","dated_event"},eid)
        enum(e,"pdf_visual_check",{"passed","failed","not_done","not_applicable"},eid)
        if not e.get("locator") or not e.get("claim_scope"):err("E_SCHEMA",eid,"Claim scope and locator required")
        for k in ["valid_from","valid_to","event_date"]:
            if e.get(k) is not None and not valid_date(e[k]):err("E_SCHEMA",eid+"."+k,"ISO date required")
        if run.get("route_id")=="ethernet":
            from temporal_validation import validate_evidence_dates
            errors.extend(validate_evidence_dates(e))
    for qid,q in collections["searches"].items():
        refs(q,"coverage_ids",coverage,qid);refs(q,"result_source_ids",sources,qid)
        if run.get("route_id")=="ethernet":
            from temporal_validation import PURPOSES
            ps=q.get("search_purposes",["current_status"])
            if not isinstance(ps,list) or not ps or any(not isinstance(v,str) or v not in PURPOSES for v in ps) or len(ps)!=len(set(ps)):
                err("E_TEMPORAL",qid,"Invalid search purposes")
            elif "historical_status" in ps and q.get("target_as_of")!=run.get("baseline_as_of"):
                err("E_TEMPORAL",qid,"Historical search requires baseline target date")
            elif q.get("target_as_of") is not None and not valid_date(q["target_as_of"]):
                err("E_TEMPORAL",qid,"Invalid target date")
            if "candidate_ids" in q:
                refs(q,"candidate_ids",candidates,qid)
                if isinstance(q["candidate_ids"],list):
                    for cid in q["candidate_ids"]:
                        if isinstance(cid,str) and cid in candidates and (candidates[cid]["coverage_id"] not in q["coverage_ids"] or qid not in candidates[cid]["search_ids"]):
                            err("E_REF",qid,"Historical search candidate link must be reciprocal")
        enum(q,"outcome",{"relevant_found","no_sufficient_evidence","failed"},qid)
        if not valid_time(q.get("executed_at")) or not (q.get("query") or q.get("path")):err("E_SCHEMA",qid,"Executed search needs query/path and date")
        # FIX-04: failed attempts must remain visible to every affected coverage.
        if "failure_reason" in q and (q["outcome"]!="failed" or not isinstance(q["failure_reason"],str) or not q["failure_reason"].strip()):
            err("E_SCHEMA",qid+".failure_reason","Nonblank reason only for failed search")
        if q["outcome"]=="failed":
            if not q["coverage_ids"]:
                err("E_REF",qid,"Failed search requires affected coverage")
            for cid in q["coverage_ids"]:
                if cid in coverage and qid not in coverage[cid]["search_ids"]:
                    err("E_REF",qid,"Failed search missing reciprocal coverage link: "+cid)
    for cid,c in coverage.items():
        for qid in c["search_ids"]:
            q=collections["searches"].get(qid)
            if q and q["outcome"]=="failed" and cid not in q["coverage_ids"]:
                err("E_REF",cid,"Failed search belongs to another coverage: "+qid)
    for cid,c in candidates.items():
        for qid in c["search_ids"]:
            q=collections["searches"].get(qid)
            if q and q["outcome"]=="failed" and c["coverage_id"] not in q["coverage_ids"]:
                err("E_REF",cid,"Failed search belongs to another coverage: "+qid)
    criterion_keys={"traceability","certificate_scope","norm_reference","license_model","cost_model","in_situ","process_interruption","duration","report_type","remote_access","diagnostics_monitoring"}
    for kid,k in collections["criteria"].items():
        if k.get("candidate_id") not in candidates:err("E_REF",kid,"Unknown candidate")
        elif candidates[k["candidate_id"]].get("scope_kind")=="category":err("E_SCHEMA",kid,"Category planning cannot assert product criteria")
        enum(k,"key",criterion_keys,kid);refs(k,"evidence_ids",evidence,kid)
        if k.get("key") in {"in_situ","process_interruption"} and k.get("value") not in {"yes","no","partial","unknown"}:
            err("E_ENUM",kid,"Invalid criterion value")
    return errors

