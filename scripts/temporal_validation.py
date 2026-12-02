"""FIX-09: date boundaries are not evidence of a source's actual content."""
from contracts import Problem,valid_date

METHODS={"contemporaneous_document","retrospective_statement","explicit_validity_interval","dated_market_event"}
PURPOSES={"current_status","historical_status","market_event"}

def purposes(search):
    values=search.get("search_purposes",["current_status"])
    return set(values) if isinstance(values,list) and all(isinstance(v,str) for v in values) else {"current_status"}

def event_interval(e):
    exact=e.get("event_date")
    start=e.get("event_date_from");end=e.get("event_date_to")
    if exact is not None:
        if not valid_date(exact) or (start is not None and start!=exact) or (end is not None and end!=exact):return None
        return exact,exact
    if valid_date(start) and valid_date(end) and start<=end:return start,end
    return None

def validate_evidence_dates(e):
    issues=[]
    def err(msg):issues.append(Problem("E_TEMPORAL",e["evidence_id"],msg))
    a,b=e.get("valid_from"),e.get("valid_to")
    if valid_date(a) and valid_date(b) and a>b:err("Validity starts after its end")
    for k in ("event_date_from","event_date_to"):
        if e.get(k) is not None and not valid_date(e[k]):err(k+" must be an ISO date")
    if any(e.get(k) is not None for k in ("event_date_from","event_date_to")):
        if not valid_date(e.get("event_date_from")) or not valid_date(e.get("event_date_to")) or event_interval(e) is None:
            err("Event interval is incomplete, inverted or conflicts with exact date")
    if e.get("event_date") is not None or e.get("event_date_from") is not None or e.get("event_date_to") is not None:
        if e.get("temporal_basis")!="dated_event" or e.get("event_type") not in ("availability_start","discontinuation"):
            err("Actual event requires dated_event and a recognized event type")
        interval=event_interval(e)
        if interval and valid_date(a) and e.get("event_type")=="availability_start" and a<interval[0]:
            err("Availability validity starts before stated launch")
    return issues

def validate_temporal_fields(a,eid):
    t=a.get("temporal_check")
    if t is None:return []
    if not isinstance(t,dict) or t.get("method") not in tuple(METHODS) or not valid_date(t.get("as_of")) or type(t.get("claim_at_date")) is not bool or not isinstance(t.get("reason"),str) or not t["reason"].strip():
        return [Problem("E_TEMPORAL",eid,"Temporal check requires method, exact target date, boolean and reason")]
    return []

def version_date(source):
    dates=[source[k] for k in ("publication_date","revision_date") if valid_date(source.get(k))]
    return max(dates) if dates else None

def covers_date(e,target):
    return not ((valid_date(e.get("valid_from")) and e["valid_from"]>target) or
                (valid_date(e.get("valid_to")) and e["valid_to"]<target))

def evaluate_status_at_date(e,source,a,target,status,historical=False):
    """Old material can establish current status. No date implies an event."""
    if not valid_date(target) or not covers_date(e,target):return False
    interval=event_interval(e)
    if e.get("temporal_basis")=="dated_event" and "status" in a.get("approved_fields",[]):
        if not interval or not actual_event_supported(e,source,target):return False
        if {"availability_start":"available","discontinuation":"not_available"}.get(e.get("event_type"))!=status:return False
    t=a.get("temporal_check")
    explicit=isinstance(t,dict) and t.get("as_of")==target and t.get("claim_at_date") is True
    version=version_date(source)
    retrieved=source.get("retrieved_at","")
    past_cutoff=isinstance(retrieved,str) and valid_date(retrieved[:10]) and retrieved[:10]>target
    if version and isinstance(retrieved,str) and valid_date(retrieved[:10]) and version>retrieved[:10]:return False
    if not historical and not explicit:
        # Existing current review checks still apply; only prospective/expired evidence is excluded.
        # Undated current-only sources retrieved after the target cannot reconstruct that target.
        return t is None and (not version or version<=target) and not past_cutoff
    if not explicit or e.get("temporal_basis")=="current_only" and (historical or past_cutoff):return False
    method=t.get("method")
    if method=="contemporaneous_document":
        return e.get("temporal_basis")=="dated_document" and version is not None and version<=target
    if method=="retrospective_statement":
        return e.get("temporal_basis") in {"dated_document","dated_event"}
    if method=="explicit_validity_interval":
        return valid_date(e.get("valid_from")) and covers_date(e,target)
    if method=="dated_market_event":
        return bool(interval and interval[1]<=target and e.get("temporal_basis")=="dated_event" and
                    {"availability_start":"available","discontinuation":"not_available"}.get(e.get("event_type"))==status)
    return False

def actual_event_supported(e,source,current):
    interval=event_interval(e)
    if not interval or interval[1]>current:return False
    version=version_date(source)
    retrieved=source.get("retrieved_at","")
    # A document that predates the event cannot by itself confirm it occurred.
    if version and version<interval[0]:return False
    if isinstance(retrieved,str) and valid_date(retrieved[:10]) and retrieved[:10]<interval[1]:return False
    return True

def evaluate_event_interval(e,baseline,current):
    interval=event_interval(e)
    return interval if interval and baseline<interval[0]<=interval[1]<=current else None

def historical_supported(p,target,status=None):
    h=(p or {}).get("historical_claim") or {}
    return bool(h.get("as_of")==target and h.get("historical_state")=="supported" and h.get("evidence_ids")
                and h.get("status") in {"available","planned","not_available"} and (status is None or h["status"]==status))

def classify_temporal_gap(candidate,searches,resolutions,review,approved,target):
    work=candidate.get("historical_work",{})
    linked=[q for q in searches.values() if candidate["coverage_id"] in q.get("coverage_ids",[])
            and (not q.get("candidate_ids") or candidate["candidate_id"] in q["candidate_ids"])
            and "historical_status" in purposes(q) and q.get("target_as_of")==target]
    failed=[q["search_id"] for q in linked if q["outcome"]=="failed" and (candidate["coverage_id"],q["search_id"]) not in resolutions]
    if approved:return "completed","",failed
    if work.get("research_state")=="blocked":return "blocked",work["block_reason"],failed
    if failed:return "search_open","Unresolved historical searches: "+", ".join(sorted(failed)),failed
    if work.get("research_state")=="searching":return "searching","Historical research ongoing",failed
    if work.get("research_state")=="not_started":return "not_started","Historical research not started",failed
    if review and review.get("outcome")=="rejected" and review.get("final_status") is None and work.get("research_state")=="searched" and any(q["outcome"]!="failed" for q in linked):
        return "completed","No sufficient historical evidence",failed
    if review or linked or work.get("research_state")=="searched":return "review_open","Historical status/date not established",failed
    return "unknown","No documented historical work state",failed
