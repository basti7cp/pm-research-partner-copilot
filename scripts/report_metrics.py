"""FIX-11: pure deterministic reporting over reviewed data; no claim adjudication."""
from collections import Counter

TECHNOLOGIES=("ethernet_apl","poe","podl")
STATUSES=("available","planned","no_info","not_available","without_status")
WORK_STATES=("not_started","searching","search_open","review_open","blocked","unknown")
DELTA_TYPES=("new","changed","removed","unclear","unchanged")

def display_status(cell):
    s=cell.get("final_status")
    if s in {"no_info","not_available"} and cell.get("complete") is not True:return None
    return s if s in STATUSES[:-1] else None

def completion_metrics(final,snapshot=None):
    cells=final["cells"]
    opened=[c for c in cells if c.get("complete") is not True]
    source={c["coverage_id"]:c for c in (snapshot or {}).get("coverage",[])}
    groups={state:[] for state in WORK_STATES}
    for c in opened:
        cid=c["coverage_id"];state=c.get("work_state");reason=c.get("block_reason")
        if state not in groups:
            row=source.get(cid,{})
            reason=row.get("block_reason");r,v=row.get("research_state"),row.get("review_state")
            if "blocked" in (r,v) and isinstance(reason,str) and reason.strip():state="blocked"
            elif r=="not_started":state="not_started"
            elif r=="searching":state="searching"
            elif r=="searched":state="review_open"
            else:state="unknown"
        if state=="blocked" and not (isinstance(reason,str) and reason.strip()):state="unknown"
        groups[state].append(cid+" | "+reason if state=="blocked" else cid)
    done=len(cells)-len(opened)
    return {"total":len(cells),"completed":done,"open":len(opened),
            "progress_pct":round(100*done/len(cells),1) if cells else None,
            "work_counts":{k:len(v) for k,v in groups.items()},"work_groups":{k:sorted(v) for k,v in groups.items()}}

def status_counts(cells):
    result={k:0 for k in STATUSES}
    for c in cells:result[display_status(c) or "without_status"]+=1
    return {"total":len(cells),"statuses":result,
            "completed":sum(c.get("complete") is True for c in cells),
            "open":sum(c.get("complete") is not True for c in cells),
            "available_open":sum(display_status(c)=="available" and c.get("complete") is not True for c in cells),
            "planned_open":sum(display_status(c)=="planned" and c.get("complete") is not True for c in cells)}

def confirmed_product(p):
    return p.get("market_change")=="yes" and p.get("delta_type") in {"new","removed"} and bool(p.get("events"))

def delta_priority(x):
    if x.get("market_change")=="yes" or any(confirmed_product(p) for p in x.get("product_changes",[])):return 1
    if x.get("delta_type")=="unclear":return 5
    return {"baseline_correction":2,"scope_change":4}.get(x.get("change_cause"),3)

def delta_sort_key(x):
    cid=x.get("coverage_id") or ""
    tech=cid.split("|")[-1]
    return (delta_priority(x),TECHNOLOGIES.index(tech) if tech in TECHNOLOGIES else len(TECHNOLOGIES),cid)

def delta_counts(changes):
    types=Counter(x.get("delta_type") for x in changes)
    published=[x for x in changes if x.get("delta_type")!="unchanged"]
    confirmed=[x for x in published if x.get("market_change")=="yes"]
    products=[p for x in published for p in x.get("product_changes",[]) if confirmed_product(p)]
    groups=Counter(x.get("change_cause") for x in published if x.get("market_change")=="no")
    return {"comparison_total":len(changes),"published":len(published),
            "types":{k:types[k] for k in DELTA_TYPES},
            "confirmed_market_coverage":len(confirmed),
            "confirmed_market_new_coverage":sum(x.get("delta_type")=="new" for x in confirmed),
            "confirmed_market_removed_coverage":sum(x.get("delta_type")=="removed" for x in confirmed),
            "confirmed_market_changed_coverage":sum(x.get("delta_type")=="changed" for x in confirmed),
            "confirmed_product_introductions":sum(p.get("delta_type")=="new" for p in products),
            "confirmed_product_discontinuations":sum(p.get("delta_type")=="removed" for p in products),
            "coverage_with_confirmed_product_event":sum(any(confirmed_product(p) for p in x.get("product_changes",[])) for x in published),
            "unclear_coverage_with_confirmed_product_event":sum(x.get("delta_type")=="unclear" and any(confirmed_product(p) for p in x.get("product_changes",[])) for x in published),
            "nonmarket_causes":dict(sorted((k,v) for k,v in groups.items() if isinstance(k,str))),
            "unchanged_knowledge_only":sum(x.get("delta_type")=="unchanged" and x.get("market_change")=="unknown" for x in changes)}

def compute_report_metrics(run,final,changes=None,problems=None,snapshot=None):
    cells=final["cells"];scope=run["scope"]
    technologies=[t for t in TECHNOLOGIES if t in scope["technology_ids"]]
    tech={t:status_counts([c for c in cells if c.get("technology_id")==t]) for t in technologies}
    delta=None if changes is None else delta_counts(changes)
    delta_techs=[t for t in TECHNOLOGIES if t in technologies or any((x.get("coverage_id") or "").split("|")[-1]==t for x in (changes or []))]
    by_delta=None if changes is None else {t:delta_counts([x for x in changes if (x.get("coverage_id") or "").split("|")[-1]==t]) for t in delta_techs}
    # Scope removals can be outside today's ordered technology set; keep union-level counts.
    apl=[c for c in cells if c.get("technology_id")=="ethernet_apl"]
    company=[]
    for co in scope["company_ids"]:
        if "ethernet_apl" in technologies:
            company.append({"company_id":co,**status_counts([c for c in apl if c.get("company_id")==co])})
    krohne=None
    if "krohne" in scope["company_ids"] and "ethernet_apl" in technologies:
        krohne=[]
        for pr in scope["principle_ids"]:
            own=next((c for c in apl if c.get("company_id")=="krohne" and c.get("principle_id")==pr),{})
            others=[c for c in apl if c.get("company_id")!="krohne" and c.get("principle_id")==pr]
            krohne.append({"principle_id":pr,"krohne_status":display_status(own),"krohne_complete":own.get("complete") is True,
                           "competitors_total":len(others),"competitors_available":sum(display_status(c)=="available" for c in others),
                           "competitors_open":sum(c.get("complete") is not True for c in others)})
    tasks=final.get("historical_tasks")
    history=None if tasks is None else {"open_claims":len(tasks),"affected_coverage":len({t["coverage_id"] for t in tasks}),
                "historical_only_included":True}
    sf=final.get("search_failure_summary")
    searches=None
    if sf is not None:
        pairs=sf["coverage_pairs"]
        opened={p["failed_search_id"] for p in pairs if not p["resolved"]}
        resolved={p["failed_search_id"] for p in pairs if p["resolved"]}-opened
        searches={"total":sf["search_count"],"failed":sf["failed_search_count"],"resolved":len(resolved),
                  "open":sf["failed_search_count"]-len(resolved),"open_pairs":sum(not p["resolved"] for p in pairs)}
    return {"schema_version":"1.0","run_id":run["run_id"],"baseline_as_of":run["baseline_as_of"],"current_as_of":run["current_as_of"],
            "scope":{k:list(v) for k,v in scope.items()},"completion":completion_metrics(final,snapshot),
            "technologies":tech,"delta":delta,"delta_by_technology":by_delta,"apl_companies":company,"krohne_comparison":krohne,
            "history":history,"searches":searches,"coverage_complete":final.get("coverage_complete"),
            "content_release":final.get("content_release"),"technical_validation":final.get("technical_validation"),"review_kind":final.get("review_kind"),
            "open_criteria":None if problems is None else len({p.path for p in problems if p.code=="W_CRITERION_OPEN"}),
            "review_policy_open":None if problems is None else any(p.code=="W_REVIEW_POLICY" for p in problems)}
