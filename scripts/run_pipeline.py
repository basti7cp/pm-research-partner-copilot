#!/usr/bin/env python3
"""Explicit, run-scoped pipeline. Importing this module has no side effects."""
import argparse
import json
import os
import shutil
import sys
import tempfile
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
from contracts import Problem,load_catalog,validate_contract,expected_keys,STATUSES
from storage import read_json,write_json_atomic,sha256_file
from import_legacy import initial_research,import_legacy_csv,import_baseline01_xlsx,reconstruction_draft
from restrictions import check_artifact_paths, check_run_path, review_attested
from request_definition import resolve_request
from snapshots import freeze_round,verify_round,round_paths
from review_state import validate_reviews,derive_final
from compare_matrices import compare_final
from quality_report import render_quality
from report_metrics import compute_report_metrics
from build_excel import build_report_sheets
from xlsx_writer import write_xlsx
from excel_layout import layout_findings
ROOT=Path(__file__).resolve().parents[1]

def _root_path(p):
    p=Path(p);return p if p.is_absolute() else ROOT/p

def context(args):
    rd=Path(args.run_dir) if args.run_dir else Path(args.run).parent
    rp=rd/"run.json"
    if args.run and Path(args.run).name!="run.json":raise ValueError("Run filename must be run.json")
    run=read_json(rp);catalog=load_catalog(Path(args.catalog))
    strict = run.get("restrictions_version") == 1
    technical = args.technical_test
    if strict:
        if technical or "request_ref" not in run:
            raise ValueError("E_RUN_MODE: operational run requires a bound request")
        check_run_path(rd, run["run_id"])
        if args.command != "validate" and args.run_id != run["run_id"]:
            raise ValueError("E_RUN_PATH: --run-id must identify the assigned operational run")
    elif technical:
        if run.get("execution_context", {}).get("surface") != "offline-python-acceptance" or "request_ref" in run:
            raise ValueError("E_RUN_MODE: synthetic fixture required")
        if rd.absolute() != rd.resolve():
            raise ValueError("E_RUN_PATH: redirected fixture directory")
    elif args.command != "validate":
        raise ValueError("E_RUN_MODE: historical run is read-only; define a new operational request")
    else:
        print("Historischer Regelstand: Fähigkeiten und Reviewherkunft damals nicht erfasst.")
    check_artifact_paths(rd, getattr(args, "round", None))
    init_receipt=rd/'init.receipt.json'
    if init_receipt.exists():
        if read_json(init_receipt).get('run_sha256')!=sha256_file(rp):raise ValueError('E_ORIGINAL_HASH: run changed after initialization')
    elif args.command!='init' or (rd/'research.json').exists():
        raise ValueError('E_ORIGINAL_HASH: init receipt missing; incomplete initialization or unregistered run')
    request = rd / "request.json"
    if "request_ref" in run or request.exists():
        if run != resolve_request(request, run["created_at"], restrictions=strict):
            raise ValueError("E_ORIGINAL_HASH: request or derived run changed")
        if Path(args.baselines).resolve() != ROOT / read_json(ROOT / "prompts/routing.json")["baseline_registry_path"]:
            raise ValueError("Request-bound runs require the registered baseline file")
    ref=run.get("catalog_ref")
    if not ref or ref.get("sha256")!=sha256_file(Path(args.catalog)):raise ValueError("E_ORIGINAL_HASH: catalog version missing or changed")
    for ref in run.get("instruction_refs",[]):
        if sha256_file(_root_path(ref["path"]))!=ref["sha256"]:raise ValueError("E_ORIGINAL_HASH: instruction changed")
    reg=read_json(Path(args.baselines))
    baseline=next((b for b in reg.get("baselines",[]) if b["baseline_id"]==run["baseline_id"]),None)
    if baseline is None:raise ValueError("E_REF: baseline not registered")
    if baseline["route_id"]!=run["route_id"] or baseline["as_of"]!=run["baseline_as_of"]:raise ValueError("E_SCHEMA: baseline channel/date mismatch")
    original=_root_path(baseline["original_path"]);actual=sha256_file(original)
    if actual!=run["baseline_sha256"] or actual!=baseline["original_sha256"]:raise ValueError("E_ORIGINAL_HASH: original bytes changed")
    initial=initial_research(run,catalog)
    errors=validate_contract(run,initial,catalog)
    if errors:raise ValueError("; ".join(p.code+": "+p.path+" "+p.message for p in errors))
    return rd,run,catalog,baseline

def reviewed(rd,run,catalog,round_id):
    problems=verify_round(rd,round_id=round_id)
    if problems:return None,problems,None,None
    sp,rp=round_paths(rd,round_id);snapshot=read_json(sp);receipt=read_json(rp)
    problems+=validate_contract(run,snapshot,catalog)
    if problems:return None,problems,None,snapshot
    vp=rd/"reviews"/(round_id+".json");vhash=sha256_file(vp) if vp.exists() else None
    v=read_json(vp) if vp.exists() else {"schema_version":"1.0","run_id":run["run_id"],"snapshot_ref":sp.name,
      "snapshot_sha256":receipt["research_sha256"],"review_kind":None,"reviewer_identity":None,"not_started":True,"decisions":[]}
    problems+=validate_reviews(run,snapshot,receipt,v,catalog)
    if v.get("snapshot_ref") not in {sp.name,str(Path("snapshots")/sp.name)}:
        problems.append(Problem("E_SNAPSHOT_HASH","reviews.snapshot_ref","Wrong snapshot path"))
    if any(p.code.startswith("E_") for p in problems):return None,problems,vhash,snapshot
    if vhash and sha256_file(vp) != vhash:
        raise ValueError("Review changed while reading")
    attested = run.get("restrictions_version") == 1 and review_attested(run,rd,round_id,v,vhash)
    final,derived=derive_final(run,snapshot,v,catalog,attested=attested)
    return final,problems+derived,vhash,snapshot

def baseline_state(baseline,run,catalog):
    if baseline.get("normalized_path"):
        p=_root_path(baseline["normalized_path"])
        if not baseline.get("normalized_sha256") or sha256_file(p)!=baseline["normalized_sha256"]:raise ValueError("E_ORIGINAL_HASH: normalized baseline changed")
        state=read_json(p)
        if ((isinstance(state, dict) and state.get("release_scope") == "technical_test") or baseline.get("approval_state")!="approved" or not isinstance(state,dict)
            or state.get("schema_version")!="1.0" or state.get("route_id")!=run["route_id"]
            or state.get("content_release")!="approved" or state.get("coverage_complete") is not True
            or state.get("technical_validation")!="passed"):
            raise ValueError("E_BASELINE_APPROVAL: normalized baseline is not an approved complete final state")
        scope=state.get("scope",{})
        for field,group in [("company_ids","companies"),("principle_ids","principles"),("technology_ids","technologies")]:
            ids=scope.get(field) if isinstance(scope,dict) else None
            if not isinstance(ids,list) or not ids or any(not isinstance(v,str) or v not in catalog[group] for v in ids) or len(ids)!=len(set(ids)):
                raise ValueError("E_BASELINE_APPROVAL: invalid normalized baseline scope")
        allowed={"ethernet_apl","poe","podl"} if run["route_id"]=="ethernet" else {"verification"}
        if not set(scope["technology_ids"])<=allowed:raise ValueError("E_BASELINE_APPROVAL: baseline technology/route mismatch")
        cells=state.get("cells")
        if not isinstance(cells,list) or any(not isinstance(c,dict) or not isinstance(c.get("final_status"),str)
            or c["final_status"] not in STATUSES or c.get("complete") is not True
            or c.get("coverage_id")!="|".join(str(c.get(k)) for k in ["company_id","principle_id","technology_id"]) for c in cells):
            raise ValueError("E_BASELINE_APPROVAL: unresolved or invalid normalized baseline cell")
        keys={c["coverage_id"] for c in cells}
        if len(keys)!=len(cells) or keys!={"|".join(k) for k in expected_keys({"scope":scope},catalog)}:
            raise ValueError("E_BASELINE_APPROVAL: normalized baseline coverage incomplete")
        if run["route_id"]=="ethernet":
            target=run["baseline_as_of"]
            if baseline.get("as_of")!=target:raise ValueError("E_BASELINE_DATE: registry cutoff mismatch")
            if "current_as_of" not in state:
                # Legacy compatibility only through immutable run + manifest linkage.
                def pinned(name):
                    ref=baseline.get(name)
                    if not isinstance(ref,dict) or not ref.get("path") or not ref.get("sha256"):
                        raise ValueError("E_BASELINE_DATE: legacy baseline requires pinned run and manifest")
                    path=_root_path(ref["path"])
                    if sha256_file(path)!=ref["sha256"]:raise ValueError("E_ORIGINAL_HASH: legacy baseline proof changed")
                    return read_json(path),ref["sha256"]
                prior,run_hash=pinned("normalized_run_ref");manifest,_=pinned("normalized_manifest_ref")
                if (prior.get("current_as_of")!=target or prior.get("route_id")!=run["route_id"] or prior.get("run_id")!=state.get("run_id")
                    or manifest.get("run_id")!=prior.get("run_id") or manifest.get("run_hash")!=run_hash
                    or manifest.get("output_hashes",{}).get("final.json")!=baseline["normalized_sha256"]):
                    raise ValueError("E_BASELINE_DATE: legacy proof does not bind final state to cutoff")
                state={**state,"current_as_of":target,"baseline_as_of":prior.get("baseline_as_of")}
            if state.get("current_as_of")!=target:raise ValueError("E_BASELINE_DATE: normalized baseline cutoff mismatch")
        return state
    r=initial_research(run,catalog)
    return {"schema_version":"1.0","scope":run["scope"],"cells":[{k:c[k] for k in ["coverage_id","company_id","principle_id","technology_id"]}|{
       "final_status":None,"historical_state":"open","approved_candidate_ids":[],"approved_profiles":[],"products":[]} for c in r["coverage"]],
       "sources":[],"evidence":[],"criteria":[]}

def execute(args):
    if args.command == "inspect":
        rd = Path(args.run_dir)
        run = read_json(rd / "run.json")
        version = run.get("restrictions_version")
        print(json.dumps({"run_id": run["run_id"], "restrictions_version": version,
                          "provenance": "recorded under DEV-03" if version == 1 else "damals nicht erfasst",
                          "execution_context": run.get("execution_context", {})}, ensure_ascii=False))
        return 0
    if args.command == "define":
        rd = Path(args.run_dir)
        run = resolve_request(rd / "request.json", datetime.now(timezone.utc).isoformat())
        count = len(expected_keys(run, {}))
        if not args.check_only:
            check_run_path(rd, run["run_id"])
            if args.run_id != run["run_id"]:
                raise ValueError("E_RUN_PATH: --run-id must identify the assigned operational run")
            check_artifact_paths(rd)
            if any((rd / name).exists() for name in ("research.json", "init.receipt.json")):
                raise ValueError("Run directory already initialized")
            write_json_atomic(rd / "run.json", run)
        print(f"Preflight OK: {run['route_id']}, {run['baseline_id']}, {count} Coverage-IDs.")
        return 0
    rd,run,catalog,baseline=context(args)
    if args.command=="init":
        p=rd/"research.json"
        if p.exists():
            existing=read_json(p)
            if validate_contract(run,existing,catalog):raise ValueError("E_SCHEMA: existing run incompatible")
            print("Lauf vorhanden; unverändert.");return 0
        write_json_atomic(p,initial_research(run,catalog))
        write_json_atomic(rd/'init.receipt.json',{'schema_version':'1.0','run_id':run['run_id'],'run_sha256':sha256_file(rd/'run.json')})
        print("Lauf initialisiert.");return 0
    if args.command=="import-legacy":
        p=rd/"research.json"
        if not p.exists():raise ValueError("Init required")
        existing=read_json(p)
        if (rd/"import_report.json").exists() or any(existing[k] for k in ["candidates","sources","evidence","criteria","searches"]) or any(c["research_state"]!="not_started" for c in existing["coverage"]) or (rd/"snapshots").exists():
            raise ValueError("E_OUTPUT_EXISTS: research already contains work")
        source=Path(args.input)
        if sha256_file(source)!=run["baseline_sha256"]:raise ValueError("E_ORIGINAL_HASH: import differs from registered baseline")
        func=import_baseline01_xlsx if args.format=="baseline01" else import_legacy_csv
        research,report=func(source,run,catalog)
        errors=validate_contract(run,research,catalog)
        if errors:raise ValueError(str([asdict(e) for e in errors]))
        write_json_atomic(rd/"import_report.json",report)
        write_json_atomic(p,research,overwrite=True);print("Legacy importiert, keine fachliche Freigabe.");return 0
    if args.command=="freeze":
        research=read_json(rd/"research.json");errors=validate_contract(run,research,catalog)
        if errors:raise ValueError(str([asdict(e) for e in errors]))
        freeze_round(rd,research,round_id=args.round);print("Snapshot eingefroren.");return 0
    if run["route_id"]!="ethernet" and args.command=="build":raise ValueError("E_ROUTE_NOT_IMPLEMENTED: verification export")
    final,problems,vhash,snapshot=reviewed(rd,run,catalog,args.round)
    if args.command=="validate":
        print(render_quality(run,final,problems,snapshot=snapshot))
        if any(p.code.startswith("E_") for p in problems) or final is None:return 1
        if args.require_complete and not final["coverage_complete"]:return 2
        return 0
    if any(p.code.startswith("E_") for p in problems):
        print(render_quality(run,final,problems));return 1
    if not final["coverage_complete"] and not args.allow_partial:
        print(render_quality(run,final,problems,snapshot=snapshot));return 2
    final["release_scope"] = "technical_test" if args.technical_test else "operational"
    old=baseline_state(baseline,run,catalog)
    changes,cp=compare_final(old,final,run);problems+=cp
    if any(p.code.startswith("E_") for p in problems):print(render_quality(run,final,problems));return 1
    metrics=compute_report_metrics(run,final,changes,problems,snapshot)
    sheets=build_report_sheets(run,final,changes,catalog,baseline=old,problems=problems,metrics=metrics)
    layout=layout_findings(sheets)
    problems.extend(Problem(x["code"],x["path"],x["message"]) for x in layout)
    if any(x["code"].startswith("E_") for x in layout):
        print(render_quality(run,final,problems,snapshot=snapshot,metrics=metrics));return 1
    target=rd/"output"/args.round
    if target.exists():raise FileExistsError("E_OUTPUT_EXISTS: "+str(target))
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix="."+args.round+"-",dir=target.parent))
    try:
        for name,value in [("final.json",final),("report_metrics.json",metrics),("comparison.json",{"changes":changes}),("changes.json",{"changes":[x for x in changes if x["delta_type"]!="unchanged"]}),
          ("open_coverage.json",{"coverage":[c for c in final["cells"] if not c["complete"]]}),("problems.json",{"problems":[asdict(p) for p in problems]})]:
            write_json_atomic(temp/name,value)
        if run["run_kind"]=="baseline_audit" and run["current_as_of"]==run["baseline_as_of"]:
            original=_root_path(baseline["original_path"])
            importer=import_baseline01_xlsx if original.suffix.lower()==".xlsx" else import_legacy_csv
            _,original_report=importer(original,run,catalog)
            write_json_atomic(temp/"baseline_reconstruction.json",reconstruction_draft(run,final,original_report))
        (temp/"quality_report.md").write_text(render_quality(run,final,problems,snapshot=snapshot,metrics=metrics),encoding="utf-8")
        write_xlsx(temp/"market_intelligence.xlsx",sheets)
        from zipfile import ZipFile
        from xml.etree import ElementTree
        with ZipFile(temp/"market_intelligence.xlsx") as z:
            for name in z.namelist():
                if name.endswith(".xml") or name.endswith(".rels"):ElementTree.fromstring(z.read(name))
        outputs={p.name:sha256_file(p) for p in temp.iterdir() if p.is_file()}
        sp,_=round_paths(rd,args.round)
        manifest={"schema_version":"1.0","run_id":run["run_id"],"round_id":args.round,"run_hash":sha256_file(rd/"run.json"),
           "snapshot_hash":sha256_file(sp),"review_hash":vhash,"review_state":"not_started" if vhash is None else "recorded",
           "catalog_hash":sha256_file(Path(args.catalog)),"baseline_hash":run["baseline_sha256"],"rule_version":run["rule_version"],
           "exporter_version":"1.0","created_at":datetime.now(timezone.utc).isoformat(),"output_hashes":outputs,
           "technical_data_validation":"passed","xml_package_check":"passed","print_layout_version":"1.0","layout_warning_count":sum(x["code"]=="W_LAYOUT_OVERFLOW" for x in layout),"independent_excel_validation":"not_run",
           "visual_excel_validation":"not_run","export_release":"pending_independent_and_visual_checks","content_release":final["content_release"]}
        manifest["restrictions_version"] = run.get("restrictions_version")
        manifest["release_scope"] = final["release_scope"]
        manifest["operational_release"] = final["release_scope"] == "operational" and final["content_release"] == "approved"
        write_json_atomic(temp/"manifest.json",manifest)
        os.rename(temp,target)
    finally:
        if temp.exists():shutil.rmtree(temp)
    print("Ausgabe erstellt: "+str(target)+"; Excel-Endabnahme separat erforderlich.")
    return 0

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    inspect = sub.add_parser("inspect",help="Read stored run metadata without granting a new release")
    inspect.add_argument("--run-dir",required=True)
    define = sub.add_parser("define", help="Resolve request.json and create run.json")
    define.add_argument("--run-dir", required=True)
    define.add_argument("--run-id",help="Assigned operational run ID for writes")
    define.add_argument("--check-only", action="store_true", help="Validate without writing")
    for op in ["init","import-legacy","freeze","validate","build"]:
        p=sub.add_parser(op);g=p.add_mutually_exclusive_group(required=True)
        g.add_argument("--run-dir");g.add_argument("--run")
        p.add_argument("--run-id",help="Assigned operational run ID for writes")
        p.add_argument("--technical-test",action="store_true",help="Run synthetic offline fixtures only")
        p.add_argument("--catalog",default=str(ROOT/"config/catalog.json"));p.add_argument("--baselines",default=str(ROOT/"config/baselines.json"))
        if op in {"freeze","validate","build"}:p.add_argument("--round",required=True)
        if op=="import-legacy":p.add_argument("--input",required=True);p.add_argument("--format",choices=["baseline01","csv"],required=True)
        if op=="validate":p.add_argument("--require-complete",action="store_true",help="Exit 2 if the reviewed round is incomplete (technical errors: 1)")
        if op=="build":p.add_argument("--allow-partial",action="store_true")
    args=parser.parse_args(argv)
    try:return execute(args)
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(type(e).__name__+": "+str(e),file=sys.stderr);return 1

if __name__=="__main__":raise SystemExit(main())

