"""Review records are assertions by identified reviewers, not automatic fact discovery."""
import copy
from contracts import Problem, COMMON_CHECKS, VERIFY_CHECKS, validate_contract,valid_time,valid_date,STATUSES
from source_weighting import validate_assessments,assess_decision,source_access_ok
from temporal_validation import purposes,actual_event_supported,event_interval,classify_temporal_gap

def _active(reviews):
    rows=reviews.get("decisions",[])
    replaced={d.get("supersedes_decision_id") for d in rows}
    return [d for d in rows if d.get("decision_id") not in replaced]

def validate_search_failure_resolutions(snapshot:dict,reviews:dict,ethernet=False)->list[Problem]:
    """Validate snapshot-bound reviewer assertions; never infer equivalence."""
    rows=reviews.get("search_failure_resolutions",[])
    if not isinstance(rows,list):
        return [Problem("E_SCHEMA","search_failure_resolutions","List required")]
    if rows and reviews.get("not_started"):
        return [Problem("E_REVIEW_TARGET","search_failure_resolutions","Unstarted review cannot resolve failures")]
    coverage={c["coverage_id"]:c for c in snapshot["coverage"]}
    searches={s["search_id"]:s for s in snapshot["searches"]}
    problems=[];seen=set()
    for i,row in enumerate(rows):
        path=f"search_failure_resolutions[{i}]"
        def err(code,msg):problems.append(Problem(code,path,msg))
        if not isinstance(row,dict):
            err("E_SCHEMA","Object required");continue
        cid,qid=row.get("coverage_id"),row.get("failed_search_id")
        if not all(isinstance(v,str) and v for v in (cid,qid)):
            err("E_SCHEMA","Coverage and failed search IDs required");continue
        key=(cid,qid)
        if key in seen:err("E_REVIEW_CONFLICT","Duplicate failure resolution for coverage/search pair")
        seen.add(key)
        cov=coverage.get(cid);failed=searches.get(qid)
        if not cov or not failed:
            err("E_REF","Unknown coverage or failed search")
        elif failed["outcome"]!="failed" or cid not in failed["coverage_ids"] or qid not in cov["search_ids"]:
            err("E_REVIEW_TARGET","Target must be a failed search linked to this coverage")
        alternatives=row.get("alternative_search_ids")
        if not isinstance(alternatives,list) or not alternatives or any(not isinstance(a,str) or not a for a in alternatives):
            err("E_SCHEMA","Nonempty alternative search ID list required")
        elif len(set(alternatives))!=len(alternatives):
            err("E_SCHEMA","Duplicate alternative search ID")
        else:
            for aid in alternatives:
                alt=searches.get(aid)
                if alt is None:
                    err("E_REF","Unknown alternative search: "+aid)
                elif aid==qid or alt["outcome"] not in {"relevant_found","no_sufficient_evidence"}:
                    err("E_REVIEW_TARGET","Alternative must be a nonfailed search: "+aid)
                elif not cov or cid not in alt["coverage_ids"] or aid not in cov["search_ids"]:
                    err("E_REF","Alternative outside coverage: "+aid)
        if ethernet and failed and isinstance(alternatives,list) and all(isinstance(a,str) and a in searches for a in alternatives):
            # Alternatives must collectively address every original search purpose and historical candidate.
            for purpose in purposes(failed):
                suitable=[searches[a] for a in alternatives if purpose in purposes(searches[a]) and (purpose!="historical_status" or searches[a].get("target_as_of")==failed.get("target_as_of"))]
                if not suitable or (purpose=="historical_status" and not set(failed.get("candidate_ids",[])).issubset({c for q in suitable for c in q.get("candidate_ids",[])})):
                    err("E_REVIEW_TARGET","Alternative does not cover original search purpose/target")
        reason=row.get("reason")
        if not isinstance(reason,str) or not reason.strip() or not valid_time(row.get("reviewed_at")):
            err("E_SCHEMA","Nonblank reason and valid review time required")
    return problems


def validate_reviews(run:dict,snapshot:dict,receipt:dict,reviews:dict,catalog:dict)->list[Problem]:
    problems=validate_contract(run,snapshot,catalog)
    if problems:return problems
    problems+=validate_search_failure_resolutions(snapshot,reviews,run.get('route_id')=='ethernet')
    def err(code,path,msg):problems.append(Problem(code,path,msg))
    if reviews.get("snapshot_sha256")!=receipt.get("research_sha256"):err("E_SNAPSHOT_HASH","reviews","Review not bound to snapshot")
    if reviews.get("schema_version")!="1.0" or reviews.get("run_id")!=run.get("run_id"):err("E_SCHEMA","reviews","Review run/version mismatch")
    if not reviews.get('not_started'):
        if reviews.get("review_kind") not in {"self","independent_ai","human"}:err("E_ENUM","reviews","Unknown review kind")
        if not reviews.get("reviewer_identity"):err("E_SCHEMA","reviews","Reviewer identity required")
    rows=reviews.get("decisions",[])
    if not isinstance(rows,list):return problems+[Problem("E_SCHEMA","decisions","List required")]
    if reviews.get('not_started') and rows:err('E_SCHEMA','reviews','Unstarted review cannot contain decisions')
    targets={kind:{x[field]:x for x in snapshot[name]} for kind,name,field in [
       ("candidate","candidates","candidate_id"),("criterion","criteria","criterion_id"),("coverage","coverage","coverage_id")]}
    if run.get("route_id")=="ethernet":targets["historical_candidate"]=targets["candidate"]
    evidence={x["evidence_id"]:x for x in snapshot["evidence"]}
    decisions={}
    for d in rows:
        if not isinstance(d,dict):err("E_SCHEMA","decision","Object required");continue
        did=d.get("decision_id")
        if not isinstance(did,str) or not did or did in decisions:err("E_REVIEW_TARGET","decisions","Missing/duplicate decision ID")
        decisions[did]=d
        kind=d.get("target_type");target=targets.get(kind,{}).get(d.get("target_id"))
        if target is None:err("E_REVIEW_TARGET",str(did),"Unknown target")
        if kind=="historical_candidate":
            if d.get("as_of")!=run.get("baseline_as_of") or d.get("approved_profiles"):
                err("E_TEMPORAL",str(did),"Historical review requires exact baseline date and no current profiles")
            if d.get("final_status")=="no_info":err("E_REVIEW_TARGET",str(did),"Historical lack of evidence remains open, not a product status")
            if isinstance(d.get("evidence_assessments"),list) and any(isinstance(a,dict) and isinstance(a.get("approved_fields"),list) and set(a["approved_fields"])-{"status"} for a in d["evidence_assessments"]):err("E_REVIEW_TARGET",str(did),"Historical decision releases status only")
        if kind=='candidate' and target is not None and target.get("historical_only") is True and run.get("route_id")=="ethernet":
            err("E_REVIEW_TARGET",str(did),"Historical-only candidate cannot have current decision")
        if kind=='candidate' and target is not None and d.get('approved_profiles') is not None:
            profiles=d['approved_profiles']
            if not isinstance(profiles,list) or any(not isinstance(v,str) or v not in target.get('communication_profiles',[]) for v in profiles):
                err('E_REVIEW_TARGET',str(did),'Approved profile outside candidate scope')
        if d.get("outcome") not in {"approved","rejected","open"}:err("E_ENUM",str(did),"Invalid outcome")
        if d.get("final_status") is not None and d["final_status"] not in STATUSES:err("E_ENUM",str(did),"Invalid status")
        if kind=="coverage" and d.get("final_status")!="no_info":err("E_REVIEW_TARGET",str(did),"Coverage reviews may only close no_info")
        conf=d.get("confidence")
        if conf is not None and (type(conf) not in (float,int) or not 0<=conf<=100):err("E_SCHEMA",str(did),"Invalid confidence")
        if not isinstance(d.get("checks"),dict) or any(v is not None and type(v) is not bool for v in d.get("checks",{}).values()):
            err("E_SCHEMA",str(did),"Checks must be true/false/null")
        if not d.get("reason") or not valid_time(d.get("reviewed_at")):err("E_SCHEMA",str(did),"Reason and review time required")
        if not isinstance(d.get("evidence_ids"),list):err("E_REF",str(did),"Evidence list required");continue
        owner=target.get("candidate_id") if kind=="criterion" and target else d.get("target_id")
        if run.get("route_id")=="ethernet" and kind in ("candidate","criterion","historical_candidate") and (
                any(not isinstance(eid,str) or not eid.strip() for eid in d["evidence_ids"])
                or len(d["evidence_ids"])!=len(set(d["evidence_ids"]))):
            err("E_SCHEMA",str(did),"Review evidence IDs must be unique nonblank strings");continue
        for eid in d["evidence_ids"]:
            if eid not in evidence or (kind!="coverage" and evidence[eid]["candidate_id"]!=owner):
                err("E_REF",str(did),"Evidence missing or belongs to another candidate")
        if run.get("route_id")=="ethernet" and kind in ("candidate","criterion","historical_candidate") and target is not None:
            owner_candidate=targets["candidate"].get(owner)
            if owner_candidate is not None:
                problems+=validate_assessments(d,owner_candidate,evidence)
        if kind in {"candidate","historical_candidate"} and target is not None:
            # Explicit, candidate-bound evidence subsets. Missing old metadata stays open.
            for field,ids_key,bool_keys in (
                ("historical_checks","historical_evidence_ids",("baseline_supported","historical_scope_matches")),
                ("event_checks","event_evidence_ids",("event_scope_matches",))):
                group=d.get(field,{})
                if not isinstance(group,dict):
                    err("E_SCHEMA",str(did),field+" must be an object");continue
                for flag in bool_keys:
                    if flag in group and group[flag] is not None and type(group[flag]) is not bool:
                        err("E_SCHEMA",str(did),field+"."+flag+" must be true/false/null")
                ids=group.get(ids_key,[])
                if not isinstance(ids,list) or any(not isinstance(eid,str) or not eid for eid in ids):
                    err("E_SCHEMA",str(did),field+" evidence must be a string list");continue
                if len(ids)!=len(set(ids)):
                    err("E_SCHEMA",str(did),field+" duplicate evidence IDs")
                for eid in ids:
                    if eid not in evidence or evidence[eid]["candidate_id"]!=d["target_id"]:
                        err("E_REF",str(did),field+" evidence missing or belongs to another candidate")
                if field=="event_checks" and run.get("route_id")=="ethernet":
                    if "occurred" in group and type(group["occurred"]) is not bool:err("E_TEMPORAL",str(did),"Event occurrence must be boolean")
                    if "as_of" in group and group["as_of"]!=run.get("current_as_of"):err("E_TEMPORAL",str(did),"Wrong event review date")
                if "reason" in group and (not isinstance(group["reason"],str) or not group["reason"].strip()):
                    err("E_SCHEMA",str(did),field+" reason must be nonblank text")
            if "negative_scope" in d:
                if d["negative_scope"] not in ("product","category") or d.get("final_status")!="not_available":
                    err("E_REVIEW_TARGET",str(did),"negative_scope only for a negative candidate decision")
                elif d["negative_scope"]=="product" and (run.get("route_id")!="ethernet" or target.get("scope_kind")=="category"):
                    err("E_REVIEW_TARGET",str(did),"Product negative scope only for Ethernet product claims")
    for did,d in decisions.items():
        seen={did};prev=d.get("supersedes_decision_id")
        while prev is not None:
            if prev not in decisions or prev in seen:
                err("E_REVIEW_TARGET",str(did),"Broken/cyclic supersession");break
            old=decisions[prev]
            if (old.get("target_type"),old.get("target_id"))!=(d.get("target_type"),d.get("target_id")):
                err("E_REVIEW_TARGET",str(did),"Cannot supersede different target");break
            seen.add(prev);prev=old.get("supersedes_decision_id")
    active=_active(reviews);seen=set()
    for d in active:
        key=(d.get("target_type"),d.get("target_id"))
        if key in seen:err("E_REVIEW_CONFLICT",str(key),"Multiple active decisions")
        seen.add(key)
    return problems

def derive_work_state(cov:dict,complete:bool,searched:bool)->str:
    """Derived coverage progress, not an additional content status."""
    if complete:return "completed"
    reason=cov.get("block_reason")
    if "blocked" in (cov.get("research_state"),cov.get("review_state")) and isinstance(reason,str) and reason.strip():
        return "blocked"
    state=cov.get("research_state")
    if state=="not_started":return "not_started"
    if state=="searching":return "searching"
    if state=="searched":return "review_open" if searched else "search_open"
    return "unknown"


def derive_final(run:dict,snapshot:dict,reviews:dict,catalog:dict,*,attested=False)->tuple[dict,list[Problem]]:
    problems=validate_reviews(run,snapshot,{"research_sha256":reviews.get("snapshot_sha256")},reviews,catalog)
    active={(d["target_type"],d["target_id"]):d for d in _active(reviews)} if not any(p.code.startswith("E_") for p in problems) else {}
    candidates={x["candidate_id"]:x for x in snapshot["candidates"]}
    evidence={x["evidence_id"]:x for x in snapshot["evidence"]};sources={x["source_id"]:x for x in snapshot["sources"]}
    searches={x["search_id"]:x for x in snapshot["searches"]}
    policy=run["review_policy"];kind=reviews.get("review_kind")
    policy_ok=policy=="self_allowed" or (policy=="human_required" and kind=="human") or (policy=="independent_required" and kind in {"independent_ai","human"})
    strict = run.get("restrictions_version") == 1
    if strict and kind in ("human", "independent_ai") and not attested:
        policy_ok = False
        problems.append(Problem("W_REVIEW_ORIGIN", "reviews", "Reviewer signature or independent identity unconfirmed"))
    if not policy_ok:problems.append(Problem("W_REVIEW_POLICY","reviews","Required reviewer independence not met"))
    ethernet=run["route_id"]=="ethernet"
    gates={}
    def gate(d,owner,criterion=None):
        key=d["decision_id"]
        if key not in gates:
            required={e["evidence_id"] for e in evidence.values() if e["candidate_id"]==owner
                      and e["relationship"]=="contradicts" and (criterion is None or criterion in e.get("supports_fields",[]))}
            historic=d["target_type"]=="historical_candidate"
            gates[key]=assess_decision(d,evidence,sources,required,as_of=run["baseline_as_of"] if historic else run["current_as_of"],historical=historic,strict=strict)
        return gates[key]
    def released_profiles(c,d):
        if ethernet:return gate(d,c["candidate_id"])["profiles"]
        if any(evidence[eid]["relationship"] in {"anchor","support"} and "communication_profiles" in evidence[eid].get("supports_fields",[])
               for eid in d["evidence_ids"]):return sorted(set(d.get("approved_profiles") or []))
        return []
    def evidence_ready(e):
        s=sources[e["source_id"]]
        return s["source_type"].startswith("official_") and source_access_ok(s,e,strict)
    def claim_ok(c,d):
        if not d or d.get("outcome")!="approved" or not policy_ok:return False
        checks=d.get("checks",{});required=set(COMMON_CHECKS)
        tech=next(v["technology_id"] for v in snapshot["coverage"] if v["coverage_id"]==c["coverage_id"])
        if tech=="verification":required|=VERIFY_CHECKS
        status=d.get("final_status")
        if status=="planned":required|={"explicit_official_plan","plan_scope_matches"}
        category_plan=c.get("scope_kind")=="category"
        if category_plan:
            if status!="planned" or run["route_id"]!="ethernet":return False
            if "product_identified" not in checks or checks["product_identified"] not in (None,False):return False
            if d.get("approved_scope")!=c["product_scope"] or d.get("approved_profiles"):return False
            required.discard("product_identified")
        # A product-specific discontinuation must never become a category negative.
        product_negative=status=="not_available" and d.get("negative_scope")=="product"
        if status=="not_available":
            required.add("explicit_official_negative")
            if product_negative:
                if run["route_id"]!="ethernet" or category_plan or checks.get("entire_category_scope_covered") is True:return False
            else:required.add("entire_category_scope_covered")
        if run["route_id"]=="ethernet" and d.get("approved_scope")!=c["product_scope"]:return False
        if status not in {"available","planned","not_available"}:return False
        if any(checks.get(k) is not True for k in required):return False
        if not isinstance(d.get("confidence"),(int,float)) or isinstance(d["confidence"],bool) or d["confidence"]<95:return False
        if ethernet:
            g=gate(d,c["candidate_id"])
            if not g["anchors"]:
                problems.append(Problem("W_STATUS_ANCHOR_OPEN",c["candidate_id"],"No eligible decisive official status anchor"))
            for gap in g["gaps"]:problems.append(Problem("W_EVIDENCE_OPEN",c["candidate_id"],gap))
            ok=bool(g["anchors"] and not g["gaps"])
            if ok and status=="available":
                missing=set(d.get("approved_profiles") or [])-set(g["profiles"])
                if missing:problems.append(Problem("W_PROFILE_EVIDENCE_OPEN",c["candidate_id"],"No eligible exact profile evidence: "+", ".join(sorted(missing))))
            return ok
        ev=[evidence[eid] for eid in d.get("evidence_ids",[]) if eid in evidence]
        anchors=[e for e in ev if e["relationship"]=="anchor"]
        if not anchors or not d.get("approved_scope"):return False
        if (category_plan or product_negative) and not any("status" in e.get("supports_fields",[]) for e in anchors):return False
        contradictions={e['evidence_id'] for e in evidence.values() if e['candidate_id']==c['candidate_id'] and e['relationship']=='contradicts'}
        if not contradictions.issubset(set(d.get('resolved_contradiction_ids',[])) & set(d.get('evidence_ids',[]))):return False
        return all(evidence_ready(e) for e in ev)
    def explicit_subset(c,d,group,ids_key,flags,field):
        g=d.get(group,{})
        ids=g.get(ids_key,[])
        reason=g.get("reason")
        if (not ids or not all(g.get(k) is True for k in flags)
            or not isinstance(reason,str) or not reason.strip()
            or d.get("approved_scope")!=c["product_scope"]):return []
        if not all(eid in d["evidence_ids"] and eid in c["evidence_ids"] and eid in evidence
                   and evidence[eid]["candidate_id"]==c["candidate_id"]
                   and evidence[eid]["relationship"] in {"anchor","support"}
                   and field in evidence[eid].get("supports_fields",[])
                   and (eid in gate(d,c["candidate_id"])["decisive"]
                        and field in gate(d,c["candidate_id"])["decisive"][eid]["approved_fields"]
                        if ethernet else evidence_ready(evidence[eid])) for eid in ids):return []
        return sorted(ids)

    def legacy_history(c,d):
        ids=explicit_subset(c,d,"historical_checks","historical_evidence_ids",
                            ("baseline_supported","historical_scope_matches"),"status")
        def dated(e):
            src=sources[e["source_id"]]
            date=e.get("valid_from") or (e.get("event_date") if e["temporal_basis"]=="dated_event" else None) or src.get("revision_date") or src.get("publication_date")
            return (e["temporal_basis"]!="current_only" and valid_date(date)
                    and date<=run["baseline_as_of"]
                    and (e.get("valid_to") is None or e["valid_to"]>=run["baseline_as_of"]))
        # Legacy verification route only; Ethernet uses independent dated review below.
        return ids if ids and all(dated(evidence[eid]) for eid in ids) else []

    def events(c,d):
        ids=explicit_subset(c,d,"event_checks","event_evidence_ids",
                            ("event_scope_matches",),"event_date")
        event_type={"available":"availability_start","not_available":"discontinuation"}.get(d["final_status"])
        if ethernet and (d.get("event_checks",{}).get("occurred") is not True or d.get("event_checks",{}).get("as_of")!=run["current_as_of"]):return []
        return ids if event_type and all(evidence[eid]["temporal_basis"]=="dated_event"
                   and evidence[eid].get("event_type")==event_type
                   and (actual_event_supported(evidence[eid],sources[evidence[eid]["source_id"]],run["current_as_of"]) if ethernet else valid_date(evidence[eid].get("event_date"))) for eid in ids) else []

    # Only a valid, policy-compliant review can resolve a failure for one exact coverage.
    resolutions={(r["coverage_id"],r["failed_search_id"]):r
                 for r in reviews.get("search_failure_resolutions",[])} if policy_ok and not any(p.code.startswith("E_") for p in problems) else {}
    historical_claims=[];historical_tasks=[];historical_index={}
    if ethernet and not any(p.code.startswith("E_") for p in problems):
        for cid,c in candidates.items():
            d=active.get(("historical_candidate",cid))
            ok=claim_ok(c,d) if d else False
            state,reason,failed=classify_temporal_gap(c,searches,resolutions,d if policy_ok else None,ok,run["baseline_as_of"])
            if failed or c.get("historical_work",{}).get("research_state")=="blocked":
                ok=False
                state,reason=("blocked",c["historical_work"]["block_reason"]) if c.get("historical_work",{}).get("research_state")=="blocked" else ("search_open","Unresolved historical searches: "+", ".join(sorted(failed)))
            if not ok and state=="completed" and not (d and d.get("outcome")=="rejected"):state,reason="search_open","Historical search/closure incomplete"
            if not ok and d and d.get("outcome")=="approved" and state=="review_open":
                gaps=gates.get(d["decision_id"],{}).get("gaps",[])
                if gaps:reason+=": "+", ".join(gaps)
            ids=sorted(eid for eid,a in gate(d,cid)["decisive"].items() if "status" in a["approved_fields"]) if ok else []
            h={"candidate_id":cid,"coverage_id":c["coverage_id"],"product_scope_id":c["product_scope_id"],"product_scope":c["product_scope"],"scope_kind":c.get("scope_kind","product"),"mode":c.get("mode"),"as_of":run["baseline_as_of"],"status":d["final_status"] if ok else None,"historical_state":"supported" if ok else "open","evidence_ids":ids,"work_state":state,"gap_reason":reason,"failed_search_ids":failed,"temporal_methods":sorted({gate(d,cid)["decisive"][eid]["temporal_check"]["method"] for eid in ids}) if ok else []}
            historical_index[cid]=h;historical_claims.append(h)
            if ok and h["status"]=="not_available":h["negative_scope"]=d.get("negative_scope","category")
            if not ok:historical_tasks.append(copy.deepcopy(h))
    failure_pairs=[]
    cells=[]
    for cov in snapshot["coverage"]:
        ids=[cid for cid in cov["candidate_ids"] if not (ethernet and candidates[cid].get("historical_only") is True)];accepted=[];closed=True;statuses=[]
        cid=cov["coverage_id"]
        linked=set(cov["search_ids"])
        valid_links=all(q in searches and cid in searches[q]["coverage_ids"] for q in linked)
        nonfailed={q for q in linked if q in searches and cid in searches[q]["coverage_ids"]
                   and searches[q]["outcome"] in {"relevant_found","no_sufficient_evidence"}}
        # Include forward links too: dropping a reverse link must not hide a failure.
        failed={q for q,s in searches.items() if s["outcome"]=="failed" and (q in linked or cid in s["coverage_ids"])}
        for q in sorted(failed):
            resolution=resolutions.get((cid,q))
            failure_pairs.append({"coverage_id":cid,"failed_search_id":q,
                                  "resolved":resolution is not None,
                                  "resolution":copy.deepcopy(resolution),
                                  "failure_reason":searches[q].get("failure_reason"),"search_purposes":sorted(purposes(searches[q])) if ethernet else ["current_status"]})
            if resolution is None:
                problems.append(Problem("W_SEARCH_FAILURE_OPEN",cid,"Unresolved failed search: "+q))
        current_nonfailed={q for q in nonfailed if not ethernet or "current_status" in purposes(searches[q])}
        current_failed={q for q in failed if not ethernet or "current_status" in purposes(searches[q])}
        good_search=valid_links and bool(current_nonfailed) and all((cid,q) in resolutions for q in current_failed)
        for cid in ids:
            c=candidates[cid];d=active.get(("candidate",cid))
            if claim_ok(c,d):
                accepted.append(cid)
                if not (d["final_status"]=="not_available" and d.get("negative_scope")=="product"):
                    statuses.append(d["final_status"])
            elif d and d["outcome"]=="rejected" and d.get("final_status") in {None,"no_info"}:pass
            else:closed=False
        searched=cov["research_state"]=="searched" and good_search
        # A later valid review can close a frozen in_review/not_started marker.
        # An explicit block remains open until a corrected new round.
        if cov.get("review_state")=="blocked" or not searched:closed=False
        if "available" in statuses:status="available"
        elif "planned" in statuses:status="planned"
        elif "not_available" in statuses:status="not_available"
        elif ids and searched and closed and policy_ok:status="no_info"
        else:
            d=active.get(("coverage",cov["coverage_id"]))
            status="no_info" if not ids and searched and closed and d and d["outcome"]=="approved" and policy_ok else None
        if status=="not_available" and not closed:status=None
        complete=searched and closed and status is not None
        work_state=derive_work_state(cov,complete,searched)
        if not complete:problems.append(Problem("W_COVERAGE_OPEN",cov["coverage_id"],"Search/review incomplete: "+work_state))
        historical="not_applicable" if not accepted else "supported"
        claim_history={};claim_events={}
        for cid in accepted:
            d=active[("candidate",cid)];c=candidates[cid]
            claim_history[cid]=historical_index[cid]["evidence_ids"] if ethernet else legacy_history(c,d)
            claim_events[cid]=events(c,d)
            if ethernet and d.get("event_checks",{}).get("event_evidence_ids") and not claim_events[cid]:
                problems.append(Problem("W_EVENT_TEMPORAL_OPEN",cid,"Requested event evidence not released: check occurrence, source date, event type and time bounds"))
            if ethernet and any(q["outcome"]=="failed" and "market_event" in purposes(q) and cov["coverage_id"] in q["coverage_ids"]
                and (not q.get("candidate_ids") or cid in q["candidate_ids"]) and (cov["coverage_id"],q["search_id"]) not in resolutions for q in searches.values()):
                claim_events[cid]=[]
                problems.append(Problem("W_EVENT_SEARCH_OPEN",cid,"Unresolved event search; no event release"))
            if not claim_history[cid]:
                historical="open"
                problems.append(Problem("W_HISTORICAL_CLAIM_OPEN",cid,"Historical baseline not established for "+cov["coverage_id"]))
        if historical=="open":problems.append(Problem("W_HISTORICAL_OPEN",cov["coverage_id"],"Historical baseline not established"))
        profiles=sorted({v for cid in accepted if active[("candidate",cid)]["final_status"]=="available"
                         for v in released_profiles(candidates[cid],active[("candidate",cid)])})
        cells.append({k:cov[k] for k in ["coverage_id","company_id","principle_id","technology_id"]}|{
          "final_status":status,"approved_candidate_ids":accepted,"approved_profiles":profiles,"historical_state":historical,"complete":complete,
          "research_state":cov["research_state"],"review_state":cov["review_state"],"block_reason":cov.get("block_reason"),"work_state":work_state,
          "products":[{"candidate_id":cid,"product_scope":active[("candidate",cid)]["approved_scope"],"product_scope_id":candidates[cid]["product_scope_id"],
           "solution_name":candidates[cid]["solution_name"],"integration":candidates[cid]["integration"],
           "evidence_ids":sorted(gate(active[("candidate",cid)],cid)["decisive"]) if ethernet else active[("candidate",cid)]["evidence_ids"],
           **({"review_evidence_ids":active[("candidate",cid)]["evidence_ids"],
               "context_evidence_ids":gate(active[("candidate",cid)],cid)["context"],
               "resolved_conflict_ids":gate(active[("candidate",cid)],cid)["resolved"],
               "status_anchor_ids":gate(active[("candidate",cid)],cid)["anchors"],
               "review_confidence":active[("candidate",cid)]["confidence"]} if ethernet else {}),
           "claim_status":active[("candidate",cid)]["final_status"],
           "mode":candidates[cid].get("mode"),
           "approved_profiles":released_profiles(candidates[cid],active[("candidate",cid)])
             if active[("candidate",cid)]["final_status"]=="available" else [],
           "historical_state":"supported" if claim_history[cid] else "open",
           "historical_evidence_ids":claim_history[cid],
           **({"historical_claim":historical_index[cid],"current_as_of":run["current_as_of"]} if ethernet else {}),
           "event_evidence_ids":claim_events[cid],
           **({"negative_scope":active[("candidate",cid)].get("negative_scope","category")} if active[("candidate",cid)]["final_status"]=="not_available" else {}),
           **({"scope_kind":"category"} if candidates[cid].get("scope_kind")=="category" else {})} for cid in accepted]})
    criteria=[];criteria_closed=True;released_criteria=set()
    for k in snapshot["criteria"]:
        d=active.get(("criterion",k["criterion_id"]))
        contradictions={e['evidence_id'] for e in evidence.values() if e['candidate_id']==k['candidate_id']
            and e['relationship']=='contradicts' and k['key'] in e.get('supports_fields',[])}
        resolved=set(d.get('resolved_contradiction_ids',[])) & set(d.get('evidence_ids',[])) if d else set()
        common_ok=bool(d and d["outcome"]=="approved" and policy_ok and d.get("confidence",0) is not None and d.get("confidence",0)>=95
            and d.get('checks',{}).get('criterion_value_supported') is True and d.get("evidence_ids"))
        if ethernet and common_ok:
            g=gate(d,k["candidate_id"],k["key"])
            ok=not g["gaps"] and any(k["key"] in a["approved_fields"] for a in g["decisive"].values())
            for gap in g["gaps"]:problems.append(Problem("W_EVIDENCE_OPEN",k["criterion_id"],gap))
        else:
            ok=bool(common_ok and not ethernet and contradictions.issubset(resolved)
                and any(evidence[eid]['relationship'] in {'anchor','support'} and k['key'] in evidence[eid].get('supports_fields',[]) for eid in d['evidence_ids'])
                and all(evidence_ready(evidence[eid]) for eid in d['evidence_ids']))
        if ok:released_criteria.add(k["criterion_id"])
        if not d or d["outcome"]=="open" or (d['outcome']=='approved' and not ok):criteria_closed=False;problems.append(Problem("W_CRITERION_OPEN",k["criterion_id"],"Criterion review incomplete"))
        criteria.append({**copy.deepcopy(k),"value":k["value"] if ok else None,"review_outcome":d["outcome"] if d else "open"})
    error=any(p.code.startswith("E_") for p in problems);complete=all(c["complete"] for c in cells) and criteria_closed and policy_ok and not error
    audit=[]
    if ethernet and not error:
        released={p["candidate_id"]:p for c in cells for p in c["products"]}
        for (target_type,target_id),d in active.items():
            if target_type not in {"candidate","criterion","historical_candidate"}:continue
            product=released.get(target_id) if target_type=="candidate" else None
            criterion=next((k for k in criteria if k["criterion_id"]==target_id),None) if target_type=="criterion" else None
            g=gates.get(d["decision_id"],{})
            historic=historical_index.get(target_id) if target_type=="historical_candidate" else None
            target_released=product is not None or target_id in released_criteria and target_type=="criterion" or bool(historic and historic["historical_state"]=="supported")
            assessments={a["evidence_id"]:a for a in d.get("evidence_assessments",[])}
            for eid in d["evidence_ids"]:
                a=assessments.get(eid,{})
                effective=[]
                if target_released and eid in g.get("decisive",{}):
                    if product:
                        if "status" in a["approved_fields"]:effective.append("status")
                        if set(a.get("approved_profiles",[])) & set(product["approved_profiles"]):effective.append("communication_profiles")
                        if eid in product["event_evidence_ids"]:effective.append("event_date")
                    elif criterion and criterion["key"] in a["approved_fields"]:effective.append(criterion["key"])
                    elif historic and eid in historic["evidence_ids"]:effective.append("status")
                audit.append({"decision_id":d["decision_id"],"target_type":target_type,"target_id":target_id,
                    "evidence_id":eid,"usage":a.get("usage","unassessed"),
                    "requested_fields":a.get("approved_fields",[]),"effective_fields":effective,
                    "effective_profiles":sorted(set(a.get("approved_profiles",[])) & set(product["approved_profiles"])) if product and "communication_profiles" in effective else [],
                    "reason":a.get("reason"),"scope_matches":a.get("scope_matches"),"authenticity_checked":a.get("authenticity_checked"),
                    "direct_claim":a.get("direct_claim"),"review_confidence":d.get("confidence"),"review_outcome":d["outcome"],
                    "as_of":run["baseline_as_of"] if historic else run["current_as_of"],"temporal_check":a.get("temporal_check"),
                    "target_released":target_released,"conflict_resolved":eid in g.get("resolved",[]) and target_released,
                    "resolution":copy.deepcopy(g.get("resolutions",{}).get(eid)) if eid in g.get("resolved",[]) and target_released else None})

    return {"schema_version":"1.0","run_id":run["run_id"],"route_id":run["route_id"],"scope":run["scope"],"cells":cells,"criteria":criteria,
       **({"evidence_review":audit,"historical_claims":historical_claims,"historical_tasks":historical_tasks,"baseline_id":run["baseline_id"],"baseline_as_of":run["baseline_as_of"],"current_as_of":run["current_as_of"]} if ethernet else {}),
       "candidates":copy.deepcopy(snapshot["candidates"]),"sources":copy.deepcopy(snapshot["sources"]),"evidence":copy.deepcopy(snapshot["evidence"]),
       "search_failure_summary":{"search_count":len(searches),"failed_search_count":sum(s["outcome"]=="failed" for s in searches.values()),
                                 "coverage_pairs":failure_pairs},
       "coverage_complete":complete,"technical_validation":"failed" if error else "passed","content_release":"approved" if complete else "partial",
       "review_kind":kind,"reviewer_identity":reviews.get("reviewer_identity")},problems

