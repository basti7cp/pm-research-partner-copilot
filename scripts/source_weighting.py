"""FIX-08: explicit Ethernet evidence-use gates; reviewer assertions, not source truth."""
from contracts import Problem
from temporal_validation import validate_temporal_fields,evaluate_status_at_date

USAGES={"decisive","context","conflict"}
OFFICIAL={"official_product","official_manual","official_release","official_certificate","official_roadmap"}
# A certificate can confirm a specific technical field, but alone cannot establish
# commercial availability, an official plan, or a discontinuation.
STATUS_SOURCES=OFFICIAL-{"official_certificate"}


def _strings(value):
    return isinstance(value,list) and all(isinstance(v,str) and v.strip() for v in value) and len(value)==len(set(value))


def validate_assessments(d,candidate,evidence):
    """Missing legacy groups are structurally readable; malformed assertions are errors."""
    problems=[]
    def err(code,msg):problems.append(Problem(code,str(d.get("decision_id")),msg))
    owner=candidate.get("candidate_id") if candidate else None
    ids=d.get("evidence_ids",[])
    if "resolved_contradiction_ids" in d and not _strings(d["resolved_contradiction_ids"]):
        err("E_SCHEMA","resolved_contradiction_ids must be a unique string list")
    rows=d.get("evidence_assessments",[])
    if not isinstance(rows,list):return [Problem("E_SCHEMA",str(d.get("decision_id")),"evidence_assessments must be a list")]
    seen=set()
    for a in rows:
        if not isinstance(a,dict):
            err("E_SCHEMA","Evidence assessment object required");continue
        eid=a.get("evidence_id")
        if not isinstance(eid,str) or not eid:
            err("E_SCHEMA","Assessment evidence ID required");continue
        if eid in seen:err("E_REVIEW_CONFLICT","Duplicate evidence assessment: "+eid)
        seen.add(eid)
        e=evidence.get(eid)
        if not e or e.get("candidate_id")!=owner or eid not in ids or eid not in candidate.get("evidence_ids",[]):
            err("E_REF","Assessment not linked to this candidate and decision: "+eid);continue
        usage=a.get("usage")
        if usage not in ("decisive","context","conflict"):
            err("E_ENUM","Unknown evidence use: "+eid);continue
        if (e["relationship"]=="contradicts")!=(usage=="conflict"):
            err("E_REVIEW_TARGET","Contradiction must retain conflict use: "+eid)
        fields=a.get("approved_fields");profiles=a.get("approved_profiles",[])
        if not _strings(fields) or not _strings(profiles):
            err("E_SCHEMA","Unique string lists required for approved_fields/profiles: "+eid);continue
        if not set(fields).issubset(e.get("supports_fields",[])):
            err("E_REVIEW_TARGET","Approved fields outside evidence support: "+eid)
        if usage=="decisive" and not fields:err("E_SCHEMA","Decisive evidence requires approved fields: "+eid)
        if usage!="decisive" and (fields or profiles or a.get("status_supported") is not None):
            err("E_REVIEW_TARGET","Context/conflict cannot approve fields: "+eid)
        if profiles and ("communication_profiles" not in fields or not set(profiles).issubset(candidate.get("communication_profiles",[]))):
            err("E_REVIEW_TARGET","Approved profiles outside evidence/candidate scope: "+eid)
        if "status" in fields and a.get("status_supported") not in ("available","planned","not_available"):
            err("E_SCHEMA","Explicit status_supported required: "+eid)
        if "status" not in fields and a.get("status_supported") is not None:
            err("E_REVIEW_TARGET","Status assertion without status field: "+eid)
        for key in ("scope_matches","authenticity_checked","direct_claim"):
            if key not in a or (a[key] is not None and type(a[key]) is not bool):
                err("E_SCHEMA","Assessment "+key+" must be true/false/null: "+eid)
        problems+=validate_temporal_fields(a,eid)
        if not isinstance(a.get("reason"),str) or not a["reason"].strip():
            err("E_SCHEMA","Nonblank assessment reason required: "+eid)
    resolutions=d.get("contradiction_resolutions",[])
    if not isinstance(resolutions,list):return problems+[Problem("E_SCHEMA",str(d.get("decision_id")),"contradiction_resolutions must be a list")]
    seen=set()
    for row in resolutions:
        if not isinstance(row,dict):
            err("E_SCHEMA","Contradiction resolution object required");continue
        cid=row.get("contradiction_id")
        refs=row.get("resolution_evidence_ids")
        if not isinstance(cid,str) or not cid or not _strings(refs) or not refs:
            err("E_SCHEMA","Contradiction ID and nonempty resolution evidence list required");continue
        if cid in seen:err("E_REVIEW_CONFLICT","Duplicate contradiction resolution: "+cid)
        seen.add(cid)
        if cid not in evidence or evidence[cid].get("candidate_id")!=owner or cid not in ids:
            err("E_REF","Contradiction outside decision/candidate: "+cid)
        elif evidence[cid]["relationship"]!="contradicts":
            err("E_REVIEW_TARGET","Resolution target is not a contradiction: "+cid)
        for eid in refs:
            if eid not in evidence or evidence[eid].get("candidate_id")!=owner or eid not in ids:
                err("E_REF","Resolution evidence outside decision/candidate: "+eid)
            elif evidence[eid]["relationship"] not in ("anchor","support"):
                err("E_REVIEW_TARGET","Resolution must reference supporting evidence: "+eid)
        if not isinstance(row.get("reason"),str) or not row["reason"].strip():
            err("E_SCHEMA","Nonblank contradiction resolution reason required")
    return problems


def source_access_ok(source,e,strict=False):
    if source.get("access_state")!="retrieved":return False
    if e.get("pdf_visual_check") not in {"passed","not_applicable"}:return False
    pdf_required=".pdf" in str(source.get("url","")).lower() or e.get("pdf_required") is True
    if strict and (pdf_required or e["pdf_visual_check"] == "passed"):
        return (e["pdf_visual_check"] == "passed" and e.get("access_method") == "page_view"
                and isinstance(e.get("locator"), str) and bool(e["locator"].strip())
                and isinstance(e.get("view_basis"), str) and bool(e["view_basis"].strip()))
    return not pdf_required or e["pdf_visual_check"]=="passed"


def source_eligible(source_type,field,status):
    if source_type not in OFFICIAL:return False
    if source_type=="official_roadmap":return field=="status" and status=="planned"
    if field in {"status","event_date"}:return source_type in STATUS_SOURCES
    return True


def assess_decision(d,evidence,sources,required_conflicts,as_of=None,historical=False,strict=False):
    """Evaluate declared use per reviewed evidence, not number of sources.
    The caller still enforces target, outcome, review policy and common checks.
    """
    rows={a["evidence_id"]:a for a in d.get("evidence_assessments",[])}
    decision_ids=set(d["evidence_ids"])
    status=d.get("final_status")
    decisive={};context=[];conflict_ids=[];gaps=[]
    for eid in sorted(decision_ids):
        a=rows.get(eid);e=evidence[eid];src=sources[e["source_id"]]
        if a is None:
            gaps.append("missing_assessment:"+eid);continue
        usage=a["usage"]
        if usage=="context":
            context.append(eid);continue
        if usage=="conflict":
            conflict_ids.append(eid);continue
        fields=a["approved_fields"]
        valid=(e["relationship"] in {"anchor","support"}
               and all(a.get(k) is True for k in ("scope_matches","authenticity_checked","direct_claim"))
               and source_access_ok(src,e,strict)
               and all(source_eligible(src["source_type"],f,status) for f in fields)
               and ("status" not in fields or a.get("status_supported")==status)
               and (as_of is None or not set(fields)-{"event_date"} or evaluate_status_at_date(e,src,a,as_of,status,historical)))
        if valid:decisive[eid]=a
        else:gaps.append("ineligible_decisive:"+eid)
    resolutions={r["contradiction_id"]:r for r in d.get("contradiction_resolutions",[])}
    legacy=set(d.get("resolved_contradiction_ids",[]))
    # Resolution evidence must address a disputed field if it is actually released.
    # An explicit scope distinction may instead document why an unapproved field is excluded.
    released_fields={f for a in decisive.values() for f in a["approved_fields"]
                     if f!="communication_profiles" or set(a.get("approved_profiles",[])) & set(d.get("approved_profiles") or [])}
    resolved=[]
    for cid in sorted(set(required_conflicts)|set(conflict_ids)):
        r=resolutions.get(cid);a=rows.get(cid);e=evidence[cid]
        disputed=set(e.get("supports_fields",[])) & released_fields
        refs=set(r["resolution_evidence_ids"]) if r else set()
        matching_fields={f for rid in refs if rid in decisive for f in decisive[rid]["approved_fields"]}
        if (cid in legacy and cid in conflict_ids and r and a and a.get("authenticity_checked") is True
                and source_access_ok(sources[e["source_id"]],e,strict)
                and sources[e["source_id"]]["source_type"]!="search_result"
                and refs and refs.issubset(decisive) and disputed.issubset(matching_fields)):
            resolved.append(cid)
        else:gaps.append("unresolved_conflict:"+cid)
    anchors=sorted(eid for eid,a in decisive.items() if evidence[eid]["relationship"]=="anchor" and "status" in a["approved_fields"])
    profiles=sorted(set(d.get("approved_profiles") or []) & {p for a in decisive.values()
                     if "communication_profiles" in a["approved_fields"] for p in a.get("approved_profiles",[])})
    return {"decisive":decisive,"context":context,"resolved":resolved,"anchors":anchors,"profiles":profiles,"gaps":gaps,
            "rows":rows,"resolutions":resolutions}
