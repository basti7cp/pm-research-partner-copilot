"""Original-preserving imports. All historic assertions remain provisional."""
import csv
import re
from pathlib import Path
from contracts import expected_keys, valid_date
from storage import sha256_file
from xlsx_reader import read_workbook

ALIASES={
"company":["company","Unternehmen"],"measurement_principle":["measurement_principle","Messprinzip"],
"technology":["technology","Technologie"],"status":["status","Neuer Status"],"product":["product","Produkt / Lösung"],
"communication_profile":["communication_profile","Kommunikationsprofil / Technologie","Kommunikationsprofil / Zusatzinfo"],
"reason":["reason","Begründung"],"source":["source","Quelle"],"link":["link","Link"],
"source_type":["source_type","Quellenart"],"publication_date":["publication_date","Veröffentlichungsdatum / Stand"],
"retrieval_date":["retrieval_date","Abrufdatum"],"confidence":["confidence","Sicherheitslevel"]}
def clean_date(value):
    value=str(value or "").strip()
    if valid_date(value):return value
    m=re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})",value)
    if m:
        iso=f"{m[3]}-{m[2]}-{m[1]}"
        if valid_date(iso):return iso
    return None

def initial_research(run,catalog):
    return {"schema_version":"1.0","coverage":[{"coverage_id":"|".join(k),"company_id":k[0],"principle_id":k[1],"technology_id":k[2],
      "research_state":"not_started","review_state":"not_started","candidate_ids":[],"search_ids":[],"provisional_status":None,"block_reason":None}
      for k in sorted(expected_keys(run,catalog))],"candidates":[],"sources":[],"evidence":[],"criteria":[],"searches":[]}

def _import(rows,path,run,catalog):
    research=initial_research(run,catalog);coverage={r["coverage_id"]:r for r in research["coverage"]}
    report={"schema_version":"1.0","input_path":str(path),"input_sha256":sha256_file(path),"baseline_id":run["baseline_id"],
       "baseline_as_of":run["baseline_as_of"],"rows":[],"approval_state":"legacy_unreviewed"}
    reverse={group:{v.casefold():k for k,v in catalog[group].items()} for group in ["companies","principles"]}
    for number,raw in enumerate(rows,2):
        v={k:next((str(raw[a]) for a in names if raw.get(a) is not None),"") for k,names in ALIASES.items()}
        entry={"source_row":number,"legacy_payload":raw,"mapping_state":"unmapped","generated_ids":[],"warnings":[]}
        report["rows"].append(entry)
        company=reverse["companies"].get(v["company"].strip().casefold(),v["company"].strip())
        principle=reverse["principles"].get(v["measurement_principle"].strip().casefold(),v["measurement_principle"].strip())
        tech=v["technology"].casefold().replace(" ","")
        if tech in {"ethernet-apl","ethernet_apl"}:techs=["ethernet_apl"]
        elif tech in {"poe","podl"}:techs=[tech]
        elif "poe" in tech and "podl" in tech:
            techs={"PoE":["poe"],"PoDL":["podl"],"PoE + PoDL":["poe","podl"]}.get(v["status"].strip(),[])
        else:techs=[]
        if not techs or any("|".join((company,principle,t)) not in coverage for t in techs):
            entry["warnings"].append("W_LEGACY_AMBIGUOUS: technology/category not explicitly mapped")
            continue
        entry["mapping_state"]="mapped"
        if v["status"] not in {"verfügbar","in Planung","PoE","PoDL","PoE + PoDL"} or not v["product"].strip():
            entry["warnings"].append("Legacy observation retained, not a researched conclusion")
            continue
        for t in techs:
            cid=f"legacy-{number}-{t}";cov=coverage["|".join((company,principle,t))]
            cand={"candidate_id":cid,"coverage_id":cov["coverage_id"],"product_scope":v["product"],
               "product_scope_id":f"legacy-scope-{number}","solution_name":None,"integration":"unknown","mode":None,
               "provisional_status":"planned" if v["status"]=="in Planung" else "available",
               "communication_profiles":[v["communication_profile"]] if v["communication_profile"] else [],
               "evidence_ids":[],"search_ids":[],"open_gaps":["Legacy assertion; official product, function and historical evidence not reviewed"],
               "origin":{"kind":"legacy_import","baseline_id":run["baseline_id"],"source_row":number,"input_sha256":report["input_sha256"]}}
            research["candidates"].append(cand);cov["candidate_ids"].append(cid);entry["generated_ids"].append(cid)
        if v["source"] and v["link"].startswith(("https://","http://")):
            sid=f"legacy-source-{number}"
            research["sources"].append({"source_id":sid,"title":v["source"],"url":v["link"],"publisher":v["company"],
               "source_type":"internal_secondary","retrieved_at":clean_date(v["retrieval_date"]),
               "access_state":"not_retrieved","publication_date":clean_date(v["publication_date"]),"revision_date":None,
               "date_note":v["publication_date"],"local_copy_ref":None,"content_sha256":None})
            entry["generated_ids"].append(sid)
    return research,report

def import_legacy_csv(path:Path,run:dict,catalog:dict)->tuple[dict,dict]:
    with Path(path).open(newline="",encoding="utf-8-sig") as f:return _import(list(csv.DictReader(f)),Path(path),run,catalog)

def import_baseline01_xlsx(path:Path,run:dict,catalog:dict)->tuple[dict,dict]:
    sheets=read_workbook(Path(path))
    table=sheets["Quellenverzeichnis"];headers=table[0]
    rows=[{k:row[i] if i<len(row) else "" for i,k in enumerate(headers)} for row in table[1:] if any(row)]
    return _import(rows,Path(path),run,catalog)

