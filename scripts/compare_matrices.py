"""Conservative coverage comparison with exact, reviewed product changes."""
import json
from contracts import Problem,valid_date
from temporal_validation import event_interval,evaluate_event_interval,historical_supported

def _scope_keys(state):
    from itertools import product
    s=state.get("scope",{})
    return {"|".join(k) for k in product(s.get("company_ids",[]),s.get("principle_ids",[]),s.get("technology_ids",[]))}

def _index(state,cell):
    """Stable identity within a coverage. Never match by run-local candidate ID."""
    products=cell.get("products",[])
    candidates={c["candidate_id"]:c for c in state.get("candidates",[])}
    index={};ambiguous=False
    for original in products:
        p=dict(original)
        # Legacy single-claim cell implies its claim status, never its historical evidence.
        if "claim_status" not in p and len(products)==1 and cell.get("final_status") in {"available","planned","not_available"}:
            p["claim_status"]=cell["final_status"]
        if "approved_profiles" not in p:
            p["approved_profiles"]=cell.get("approved_profiles",[]) if len(products)==1 and p.get("claim_status")=="available" else None
        mode=p.get("mode",candidates.get(p.get("candidate_id"),{}).get("mode"))
        key=(p.get("product_scope_id"),p.get("scope_kind","product"),mode)
        if (not isinstance(key[0],str) or not key[0].strip()
            or key[1] not in ("product","category") or (mode is not None and not isinstance(mode,str))
            or p.get("claim_status") not in {"available","planned","not_available"}
            or not isinstance(p.get("product_scope"),str) or not p["product_scope"].strip()):
            ambiguous=True;continue
        if key in index:ambiguous=True;continue
        p["mode"]=mode
        index[key]=p
    return index,ambiguous

def _signature(p):
    if p is None:return None
    status=p.get("claim_status")
    return (p.get("product_scope"),status,p.get("solution_name"),p.get("integration"),
            p.get("negative_scope","category") if status=="not_available" else None,
            tuple(sorted(p["approved_profiles"])) if p.get("approved_profiles") is not None and status=="available" else None)

def _sources(state,cell):
    ids={eid for p in cell.get("products",[]) for eid in p.get("evidence_ids",[])}
    src={e["source_id"] for e in state.get("evidence",[]) if e["evidence_id"] in ids}
    return sorted((s["source_id"],s.get("url"),s.get("revision_date"),s.get("publication_date")) for s in state.get("sources",[]) if s["source_id"] in src)

def _criteria(state,cell):
    ids=set(cell.get("approved_candidate_ids",[]))
    return sorted((x["criterion_id"],json.dumps(x.get("value"),sort_keys=True)) for x in state.get("criteria",[]) if x["candidate_id"] in ids)

def _source_identity(state,cell):
    """Stable product + exact document location/version. IDs only resolve local references."""
    products,ambiguous=_index(state,cell)
    if ambiguous:return None
    evidence={e["evidence_id"]:e for e in state.get("evidence",[])}
    sources={s["source_id"]:s for s in state.get("sources",[])}
    result={}
    for key,p in products.items():
        if not p.get("evidence_ids"):return None
        for eid in p.get("evidence_ids",[]):
            e=evidence.get(eid)
            if not e or e.get("candidate_id")!=p.get("candidate_id"):return None
            s=sources.get(e.get("source_id"))
            if not s:return None
            # A local download path is not a durable identity for a public document.
            url=s.get("url")
            location=("url",url) if isinstance(url,str) and url.strip() else (
                "internal",s.get("local_copy_ref")) if s.get("source_type") in {"internal_primary","internal_secondary"} and isinstance(s.get("local_copy_ref"),str) and s["local_copy_ref"].strip() else None
            if location is None:return None
            identity=(key,location,s.get("publication_date"),s.get("revision_date"))
            digest=s.get("content_sha256")
            hashes=result.setdefault(identity,set())
            if digest:hashes.add(digest)
            if len(hashes)>1:return None
    return result

def _source_comparison(old,new,b,a):
    left,right=_source_identity(old,b),_source_identity(new,a)
    if left is None or right is None:return "unknown"
    if set(left)!=set(right):return "changed"
    for key in left:
        # A newly recorded checksum alone does not establish a document revision.
        if left[key] and right[key] and left[key]!=right[key]:return "changed"
    return "equal"

def _criterion_identity(state,cell):
    products,ambiguous=_index(state,cell)
    if ambiguous:return None
    ids={p.get("candidate_id"):key for key,p in products.items()}
    result={}
    for x in state.get("criteria",[]):
        if x.get("candidate_id") not in ids:continue
        key=(ids[x["candidate_id"]],x.get("key"))
        if not isinstance(key[1],str) or not key[1].strip() or key in result:return None
        if x.get("review_outcome")!="approved" or x.get("value") is None:return None
        result[key]=(json.dumps(x["value"],sort_keys=True,ensure_ascii=False),x.get("unit"))
    return result

def _criterion_comparison(old,new,b,a):
    left,right=_criterion_identity(old,b),_criterion_identity(new,a)
    if left is None or right is None:return "unknown"
    return "equal" if left==right else "changed"

def _historically_supported(p):
    return bool(p and p.get("historical_state")=="supported" and p.get("historical_evidence_ids"))

def _legacy_event_rows(state,cell,p,kind,run):
    """Only explicitly reviewed event IDs on the exact changed product."""
    if not p or p.get("candidate_id") not in cell.get("approved_candidate_ids",[]):return []
    requested=set(p.get("event_evidence_ids",[]))
    if not requested or not requested.issubset(p.get("evidence_ids",[])):return []
    matches=[e for e in state.get("evidence",[]) if e.get("evidence_id") in requested
             and e.get("candidate_id")==p["candidate_id"]
             and e.get("relationship") in {"anchor","support"}
             and "event_date" in e.get("supports_fields",[])
             and e.get("temporal_basis")=="dated_event" and e.get("event_type")==kind
             and valid_date(e.get("event_date"))]
    if {e["evidence_id"] for e in matches}!=requested:return []
    # Conflicting dates for one exact event are not interchangeable launches.
    dates={e["event_date"] for e in matches}
    if len(dates)!=1:return []
    date=next(iter(dates))
    if not run["baseline_as_of"]<date<=run["current_as_of"]:return []
    return sorted(({"evidence_id":e["evidence_id"],"candidate_id":e["candidate_id"],
                    "event_type":kind,"event_date":date} for e in matches),key=lambda e:e["evidence_id"])

def _event_rows(state,cell,p,kind,run):
    if run.get("route_id")!="ethernet":return _legacy_event_rows(state,cell,p,kind,run)
    if not p or p.get("candidate_id") not in cell.get("approved_candidate_ids",[]):return []
    requested=set(p.get("event_evidence_ids",[]))
    if not requested or not requested.issubset(p.get("evidence_ids",[])):return []
    matches=[e for e in state.get("evidence",[]) if e.get("evidence_id") in requested
             and e.get("candidate_id")==p["candidate_id"] and e.get("relationship") in {"anchor","support"}
             and "event_date" in e.get("supports_fields",[]) and e.get("temporal_basis")=="dated_event" and e.get("event_type")==kind]
    if {e["evidence_id"] for e in matches}!=requested:return []
    intervals=[evaluate_event_interval(e,run["baseline_as_of"],run["current_as_of"]) for e in matches]
    if not all(intervals):return []
    lo=max(x[0] for x in intervals);hi=min(x[1] for x in intervals)
    if lo>hi:return []
    return sorted(({"evidence_id":e["evidence_id"],"candidate_id":e["candidate_id"],"event_type":kind,
                    "event_date":e.get("event_date"),"event_date_from":i[0],"event_date_to":i[1]}
                   for e,i in zip(matches,intervals)),key=lambda e:e["evidence_id"])

def _product_changes(old,new,b,a,run):
    before,amb_old=_index(old,b);after,amb_new=_index(new,a)
    if amb_old or amb_new:
        return [],True
    rows=[]
    for key in sorted(set(before)|set(after),key=lambda k:json.dumps(k,ensure_ascii=False)):
        p=before.get(key);q=after.get(key)
        if _signature(p)==_signature(q):continue
        old_status=p.get("claim_status") if p else None
        new_status=q.get("claim_status") if q else None
        delta,cause,market="unclear","unresolved","unknown"
        events=[]
        same_scope=not (p and q and p["product_scope"]!=q["product_scope"])
        # A matched old claim needs its own historical support, not another product's.
        ethernet=run.get("route_id")=="ethernet"
        target=run["baseline_as_of"]
        old_supported=(old.get("current_as_of")==target and old.get("content_release")=="approved" and old.get("technical_validation")=="passed" and old.get("coverage_complete") is True) if ethernet else p is None or _historically_supported(p)
        same_historical=historical_supported(q,target,new_status) if ethernet else _historically_supported(q)
        if same_scope and q:
            kind="availability_start" if old_status!="available" and new_status=="available" else (
                "discontinuation" if old_status=="available" and new_status=="not_available" else None)
            candidate_events=_event_rows(new,a,q,kind,run) if kind else []
            # An in-window first launch/discontinuation cannot simultaneously prove
            # the same exact status already held at baseline. Leave conflict open.
            conflict=bool(candidate_events and (same_historical or (ethernet and p and historical_supported(q,target) and not historical_supported(q,target,old_status))))
            if candidate_events and old_supported and not conflict:
                events=candidate_events
                delta,cause,market=("new" if kind=="availability_start" else "removed"),"market_event","yes"
            # Same status but altered profiles/integration is not a proven historical correction.
            if not events and not conflict and not candidate_events and same_historical and old_status!=new_status and (not ethernet or p is None):
                delta,cause,market="changed","baseline_correction","no"
        rows.append({"product_scope_id":key[0],"scope_kind":key[1],"mode":key[2],
                     "product_scope":(q or p)["product_scope"],"old_candidate_id":p.get("candidate_id") if p else None,
                     "new_candidate_id":q.get("candidate_id") if q else None,
                     "old_status":old_status,"new_status":new_status,"delta_type":delta,"change_cause":cause,
                     "market_change":market,"events":events,"evidence_ids":sorted({e["evidence_id"] for e in events} or
                         (set(q.get("historical_evidence_ids",[])) if q and cause=="baseline_correction" else set()))})
    return rows,False

def compare_final(old:dict,new:dict,run:dict)->tuple[list[dict],list[Problem]]:
    before={c["coverage_id"]:c for c in old.get("cells",[])};after={c["coverage_id"]:c for c in new.get("cells",[])}
    problems=[];changes=[]
    for name,state,lookup in [("old",old,before),("new",new,after)]:
        missing=_scope_keys(state)-set(lookup)
        if missing:problems.append(Problem("E_SCOPE_MISSING",name,f"Missing {len(missing)} cells"))
        if len(lookup)!=len(state.get("cells",[])):problems.append(Problem("E_SCOPE_DUPLICATE",name,"Duplicate cells"))
    old_keys,new_keys=_scope_keys(old),_scope_keys(new)
    for key in sorted(set(before)|set(after)):
        b=before.get(key);a=after.get(key)
        delta,cause,market="unchanged","source_change","no"
        event=None;ev=[];product_changes=[];intervals=[]
        if (key in old_keys)!=(key in new_keys):
            delta,cause="changed","scope_change"
        elif b is None or a is None:continue
        elif (b.get("final_status") is None or a.get("final_status") is None
              or b.get("complete") is not True or a.get("complete") is not True):
            delta,cause,market="unclear","unresolved","unknown"
        elif run.get("route_id")=="ethernet" and (old.get("current_as_of")!=run["baseline_as_of"] or new.get("current_as_of")!=run["current_as_of"]):
            delta,cause,market="unclear","unresolved","unknown"
            problems.append(Problem("W_BASELINE_DATE_OPEN",key,"Comparison dates not bound to requested cutoffs"))
        else:
            product_changes,ambiguous=_product_changes(old,new,b,a,run)
            confirmed=[p for p in product_changes if p["market_change"]=="yes"]
            unresolved=any(p["delta_type"]=="unclear" for p in product_changes)
            corrected=[p for p in product_changes if p["change_cause"]=="baseline_correction"]
            if ambiguous:
                delta,cause,market="unclear","unresolved","unknown"
                problems.append(Problem("W_PRODUCT_IDENTITY_OPEN",key,"Ambiguous or incomplete product identity/status"))
            elif a["final_status"]=="no_info" and b["final_status"]!="no_info":
                # FIX-05: do not infer category loss even from a confirmed individual discontinuation.
                delta,cause,market="unclear","unresolved","unknown"
            elif confirmed:
                delta,cause,market="changed","market_event","yes"
                events=[e for p in confirmed for e in p["events"]]
                dates={e["event_date"] for e in events}
                event=next(iter(dates)) if len(dates)==1 else None
                intervals=[{"product_scope_id":p["product_scope_id"],"events":p["events"]} for p in confirmed]
                ev=sorted({e["evidence_id"] for e in events})
                # Coverage new/removed is stronger than an individual event.
                # Old no_info does not prove first category availability.
                introductions=[p for p in product_changes if p["new_status"]=="available" and p["old_status"]!="available"]
                if (b["final_status"] in {"planned","not_available"} and a["final_status"]=="available"
                    and introductions and all(p["delta_type"]=="new" for p in introductions)
                    and not unresolved and not corrected and all(p["delta_type"]=="new" for p in confirmed)):
                    delta="new"
                old_products,_=_index(old,b)
                removed_keys={(p["product_scope_id"],p["scope_kind"],p["mode"]) for p in confirmed if p["delta_type"]=="removed"}
                old_available={k for k,p in old_products.items() if p["claim_status"]=="available"}
                if (b["final_status"]=="available" and a["final_status"]=="not_available" and old_available
                    and old_available.issubset(removed_keys) and not unresolved and not corrected
                    and all(p["delta_type"]=="removed" for p in confirmed)):
                    delta="removed"
                if unresolved:
                    problems.append(Problem("W_PRODUCT_DELTA_OPEN",key,"Confirmed individual events; other product changes remain unresolved"))
            elif unresolved:
                delta,cause,market="unclear","unresolved","unknown"
            elif corrected:
                delta,cause="changed","baseline_correction"
                ev=sorted({eid for p in corrected for eid in p["evidence_ids"]})
            elif b["final_status"]!=a["final_status"] or b.get("approved_profiles")!=a.get("approved_profiles"):
                delta,cause,market="unclear","unresolved","unknown"
            elif a["final_status"]==b["final_status"]=="no_info":
                delta,cause,market="unchanged","unresolved","unknown"
            elif run.get("route_id")=="ethernet":
                kc=_criterion_comparison(old,new,b,a)
                sc=_source_comparison(old,new,b,a)
                if kc=="unknown" or sc=="unknown":
                    delta,cause,market="unclear","unresolved","unknown"
                    problems.append(Problem("W_COMPARE_IDENTITY_OPEN",key,"Source or criterion identity is incomplete or ambiguous"))
                elif kc=="changed":delta,cause="changed","criteria_change"
                elif sc=="changed":delta,cause="changed","source_change"
            elif _criteria(old,b)!=_criteria(new,a):delta,cause="changed","criteria_change"
            elif _sources(old,b)!=_sources(new,a):delta,cause="changed","source_change"
        if delta=="unclear":
            problems.append(Problem("W_DELTA_UNCLEAR",key,"Insufficient comparable reviewed states or temporal evidence"))
        changes.append({"coverage_id":key,"candidate_ids":a.get("approved_candidate_ids",[]) if a else [],
           "old_value":b,"new_value":a,"delta_type":delta,"change_cause":cause,"market_change":market,
           "evidence_ids":ev,"event_date":event,"product_changes":product_changes,"event_intervals":intervals})
    return changes,problems

def compare(old_rows,new_rows,project):
    """Deprecated CSV compatibility: never assert a reviewed market event."""
    keys={(r["company"],r["measurement_principle"],r["technology"]) for r in old_rows+new_rows}
    return [{"company":k[0],"measurement_principle":k[1],"technology":k[2],"delta":"Unklar",
             "change_reason":"Legacy CSV has no reviewed claim chain; import into structured run."} for k in sorted(keys)]

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py build mit --run-dir verwenden.")
