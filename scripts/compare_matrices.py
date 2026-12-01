"""Conservative comparison of reviewed, explicitly scoped final states."""
import json
from contracts import Problem,valid_date

def _scope_keys(state):
    from itertools import product
    s=state.get("scope",{})
    return {"|".join(k) for k in product(s.get("company_ids",[]),s.get("principle_ids",[]),s.get("technology_ids",[]))}

def _business(cell):
    return {k:cell.get(k) for k in ["final_status","approved_profiles"]}|{
       "products":sorted(((p.get("product_scope_id"),p.get("product_scope"),p.get("solution_name"),p.get("integration"),p.get("scope_kind","product")) for p in cell.get("products",[])),key=lambda v:json.dumps(v,ensure_ascii=False))}
def _sources(state,cell):
    ids={eid for p in cell.get("products",[]) for eid in p.get("evidence_ids",[])}
    src={e["source_id"] for e in state.get("evidence",[]) if e["evidence_id"] in ids}
    return sorted((s["source_id"],s.get("url"),s.get("revision_date"),s.get("publication_date")) for s in state.get("sources",[]) if s["source_id"] in src)
def _criteria(state,cell):
    ids=set(cell.get("approved_candidate_ids",[]))
    return sorted((x["criterion_id"],json.dumps(x.get("value"),sort_keys=True)) for x in state.get("criteria",[]) if x["candidate_id"] in ids)

def compare_final(old:dict,new:dict,run:dict)->tuple[list[dict],list[Problem]]:
    before={c["coverage_id"]:c for c in old.get("cells",[])};after={c["coverage_id"]:c for c in new.get("cells",[])}
    problems=[];changes=[]
    for name,state,lookup in [("old",old,before),("new",new,after)]:
        missing=_scope_keys(state)-set(lookup)
        if missing:problems.append(Problem("E_SCOPE_MISSING",name,f"Missing {len(missing)} cells"))
        if len(lookup)!=len(state.get("cells",[])):problems.append(Problem("E_SCOPE_DUPLICATE",name,"Duplicate cells"))
    # The same immutable scopes are reused for every comparison.
    old_keys,new_keys=_scope_keys(old),_scope_keys(new)
    for key in sorted(set(before)|set(after)):
        b=before.get(key);a=after.get(key)
        delta="unchanged";cause="source_change";market="no";event=None;ev=[]
        in_old=key in old_keys;in_new=key in new_keys
        if in_old!=in_new:
            delta="changed";cause="scope_change"
        elif b is None or a is None:continue
        # FIX-05: equal unknowns are not comparable reviewed market states.
        elif (b.get("final_status") is None or a.get("final_status") is None
              or b.get("complete") is not True or a.get("complete") is not True):
            delta="unclear";cause="unresolved";market="unknown"
        elif b["final_status"]=="no_info" and a["final_status"]=="no_info":
            # Same documented lack of evidence, not proof of market stability.
            delta="unchanged";cause="unresolved";market="unknown"
        elif a["final_status"]=="no_info":
            # Loss of sufficient evidence cannot establish a product or market change.
            delta="unclear";cause="unresolved";market="unknown"
        elif _business(b)!=_business(a):
            approved_evidence={eid for p in a.get('products',[]) for eid in p.get('evidence_ids',[])}
            evidence=[e for e in new.get("evidence",[]) if e.get("candidate_id") in a.get("approved_candidate_ids",[]) and e.get('evidence_id') in approved_evidence and e.get('relationship') in {'anchor','support'}]
            events=[e for e in evidence if e.get("temporal_basis")=="dated_event" and valid_date(e.get("event_date")) and run["baseline_as_of"]<e["event_date"]<=run["current_as_of"]]
            matching=[e for e in events if (a["final_status"]=="available" and e.get("event_type")=="availability_start") or
                      (a["final_status"]=="not_available" and e.get("event_type")=="discontinuation")]
            if matching and b.get("historical_state")!="open":
                e=matching[0];event=e["event_date"];ev=[e["evidence_id"]];market="yes";cause="market_event"
                delta="new" if a["final_status"]=="available" else "removed"
            elif a.get("historical_state")=="supported":
                delta="changed";cause="baseline_correction"
            else:delta="unclear";cause="unresolved";market="unknown"
        elif _criteria(old,b)!=_criteria(new,a):delta="changed";cause="criteria_change"
        elif _sources(old,b)!=_sources(new,a):delta="changed";cause="source_change"
        if delta=="unclear":
            problems.append(Problem("W_DELTA_UNCLEAR",key,"Insufficient comparable reviewed states or temporal evidence"))
        changes.append({"coverage_id":key,"candidate_ids":a.get("approved_candidate_ids",[]) if a else [],
           "old_value":b,"new_value":a,"delta_type":delta,"change_cause":cause,"market_change":market,"evidence_ids":ev,"event_date":event})
    return changes,problems

def compare(old_rows,new_rows,project):
    """Deprecated CSV compatibility: never assert a reviewed market event."""
    keys={(r["company"],r["measurement_principle"],r["technology"]) for r in old_rows+new_rows}
    return [{"company":k[0],"measurement_principle":k[1],"technology":k[2],"delta":"Unklar",
             "change_reason":"Legacy CSV has no reviewed claim chain; import into structured run."} for k in sorted(keys)]

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py build mit --run-dir verwenden.")

