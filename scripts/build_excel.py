"""Derived Excel views; never use workbook colors as the data source."""
from xlsx_writer import write_xlsx
import json

DISPLAY={"new":"Neu","changed":"Geändert","removed":"Entfernt / abgekündigt","unclear":"Unklar"}
def _value(v):
    if v is None:return ""
    return json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list)) else str(v)
WORK_LABELS={
    "not_started":("Nicht begonnen","Not started"),
    "searching":("In Recherche","Searching"),
    "search_open":("Suchprüfung offen","Search incomplete"),
    "review_open":("Review offen","Review open"),
    "blocked":("Blockiert","Blocked"),
    "completed":("Abgeschlossen","Completed"),
    "unknown":("Bearbeitungsstand unbekannt","Work state unknown"),
}

def _work(cell):
    if cell.get("complete") is True and cell.get("final_status") is not None:return "completed"
    state=cell.get("work_state")
    return state if state in WORK_LABELS and state!="completed" else "unknown"

def _work_label(cell,en):
    return WORK_LABELS[_work(cell)][int(en)]

def _status(cell):
    # Defensive display for older draft artifacts without reliable completion.
    status=cell.get("final_status")
    return None if status in {"no_info","not_available"} and cell.get("complete") is not True else status

def _status_label(status,catalog,en):
    labels={'available':'available','planned':'planned','no_info':'no information','not_available':'not available'} if en else catalog['statuses']
    return labels.get(status,"")

def _stand(cell,catalog,en):
    if not cell:return 'No comparison state' if en else 'kein Vergleichsstand'
    status=_status(cell)
    text=_status_label(status,catalog,en) if status else _work_label(cell,en)
    if status and _work(cell)!="completed":text+=" · "+_work_label(cell,en)
    details=cell.get('approved_profiles',[])+[
        (('Category plan: ' if en else 'Kategorieplanung: ') if p.get('scope_kind')=='category' else '')+p['product_scope']
        for p in cell.get('products',[]) if p.get('product_scope')]
    return text+(' · '+'; '.join(details) if details else '')
def table_sheet(name,headers,rows,widths=None):
    data=[[(h,"header") for h in headers]]+[[(_value(v[0]),v[1]) if isinstance(v,tuple) else _value(v) for v in row] for row in rows]
    from xlsx_writer import col_name
    return {"name":name,"rows":data,"widths":widths or [24]*len(headers),"freeze_row":1,
            "auto_filter":f"A1:{col_name(len(headers))}{max(1,len(data))}"}

def build_report_sheets(run:dict,final:dict,changes:list[dict],catalog:dict)->list[dict]:
    if run["route_id"]!="ethernet":raise ValueError("E_ROUTE_NOT_IMPLEMENTED: verification")
    scope=run["scope"];companies=scope["company_ids"];principles=scope["principle_ids"];techs=scope["technology_ids"]
    lookup={c["coverage_id"]:c for c in final["cells"]};sheets=[]
    draft=final.get("content_release")!="approved"
    label="ENTWURF – NICHT FINAL FREIGEGEBEN" if draft else "FACHLICH FREIGEGEBEN – technische Exportabnahme separat"
    en=run.get("language")=="en"
    if en:label="DRAFT – NOT RELEASED" if draft else "CONTENT APPROVED – export verification separate"
    def cell(co,pr,t):return lookup.get("|".join((co,pr,t)),{})
    for name,selected in [("Ethernet-APL Matrix",[t for t in techs if t=="ethernet_apl"]),
                          ("PoE-PoDL Matrix",[t for t in techs if t in {"poe","podl"}])]:
        if not selected:continue
        rows=[[(label+" | "+run["run_id"],"title")],[(str(run["current_as_of"])+" · "+", ".join(selected),"subtitle")],[],
              [("Company" if en else "Unternehmen","header")]+[(catalog["principles"][p],"header") for p in principles]]
        for co in companies:
            row=[catalog["companies"][co]]
            for pr in principles:
                cs=[cell(co,pr,t) for t in selected];sts=[_status(c) for c in cs]
                if selected==["ethernet_apl"]:
                    c=cs[0];s=sts[0]
                    if s=="available":text=" / ".join(c.get("approved_profiles",[])) or "Ethernet-APL";style="verfügbar"
                    elif s is None:text=_work_label(c,en);style="normal"
                    else:text=_status_label(s,catalog,en);style=catalog["statuses"][s]
                    if s is not None and _work(c)!="completed":text+=" · "+_work_label(c,en)
                else:
                    positive=[catalog["technologies"][t] for t,s in zip(selected,sts) if s=="available"]
                    opened=any(_work(c)!="completed" for c in cs)
                    if positive:text=" + ".join(positive);style=text
                    elif "planned" in sts:text=_status_label("planned",catalog,en);style="in Planung"
                    elif opened:text="";style="normal"
                    elif all(s=="not_available" for s in sts):text=_status_label("not_available",catalog,en);style="nicht vorhanden"
                    else:text=_status_label("no_info",catalog,en);style="keine Infos"
                    if opened:
                        notes=[]
                        for t,c,s in zip(selected,cs,sts):
                            if _work(c)!="completed":
                                label=(_status_label(s,catalog,en)+" · " if s and s not in {"available"} else "")+_work_label(c,en)
                            elif not text or s=="planned":
                                label=_status_label(s,catalog,en)
                            else:continue
                            notes.append(catalog["technologies"][t]+": "+label)
                        text="\n".join(([text] if text else [])+notes)
                row.append((text,style))
            rows.append(row)
        rows += [[],[("Legende","header")],["Grün: verfügbar / PoE; Gelb: Planung; Grau: keine Infos; Rot: Negativbeleg."],
                 ["Blau: PoDL; Türkis: PoE + PoDL. Bearbeitungshinweise sind keine Fachstatus."],
                 ["Offene Gegen-Technologie, Bearbeitungszustand und Blocker: siehe Prüfstand."]]
        from xlsx_writer import col_name
        sheets.append({"name":name,"rows":rows,"widths":[25]+[29]*len(principles),"merges":[f"A1:{col_name(len(principles)+1)}1",f"A2:{col_name(len(principles)+1)}2"],"freeze_row":4})
    sources={s["source_id"]:s for s in final.get("sources",[])}
    historical_ids={eid for c in final["cells"] for p in c.get("products",[])
                    for eid in p.get("historical_evidence_ids",[]) if p.get("historical_state")=="supported"}
    historical_ids.update(eid for p in final.get("historical_claims",[]) if p["historical_state"]=="supported" for eid in p["evidence_ids"])
    event_ids={eid for c in final["cells"] for p in c.get("products",[]) for eid in p.get("event_evidence_ids",[])}
    audit={}
    for row in final.get("evidence_review",[]):audit.setdefault(row["evidence_id"],[]).append(row)
    erows=[]
    for e in final.get("evidence",[]):
        s=sources[e["source_id"]];rows=audit.get(e["evidence_id"],[])
        if not rows:rows=[{}]
        for a in rows:
            resolution=a.get("resolution") or {}
            erows.append([e["evidence_id"],e["candidate_id"],s["source_id"],s["title"],s.get("url"),e["locator"],e["claim_scope"],e["relationship"],s.get("revision_date"),s.get("retrieved_at"),e["pdf_visual_check"],
                s["source_type"],s["access_state"],a.get("decision_id"),a.get("target_type"),a.get("target_id"),a.get("usage","unassessed"),
                a.get("requested_fields",[]),a.get("effective_fields",[]),a.get("effective_profiles",[]),a.get("review_confidence"),a.get("target_released"),
                a.get("scope_matches"),a.get("authenticity_checked"),a.get("direct_claim"),a.get("reason"),
                ("resolved" if a.get("conflict_resolved") else "open") if e["relationship"]=="contradicts" else "",
                resolution.get("resolution_evidence_ids",[]),resolution.get("reason"),
                s.get("publication_date"),e.get("temporal_basis"),e.get("valid_from"),e.get("valid_to"),e.get("event_date"),e.get("event_date_from"),e.get("event_date_to"),
                a.get("as_of"),(a.get("temporal_check") or {}).get("method"),(a.get("temporal_check") or {}).get("reason"),
                "yes" if e["evidence_id"] in historical_ids and a.get("target_type")=="historical_candidate" and a.get("target_released") else "",
                "yes" if e["evidence_id"] in event_ids and a.get("target_type")=="candidate" and a.get("target_released") else ""])
    for s in sources.values():
        if not any(e["source_id"]==s["source_id"] for e in final.get("evidence",[])):
            erows.append(["","",s["source_id"],s["title"],s.get("url"),"Keine geprüfte Claimzuordnung","","",s.get("revision_date"),s.get("retrieved_at"),"",s["source_type"],s["access_state"]]+[""]*16+[s.get("publication_date")]+[""]*11)
    sheets.append(table_sheet("Quellenverzeichnis",["Evidenz-ID","Kandidat-ID","Quelle-ID","Quelle","Link","Fundstelle","Claim","Beziehung","Revision","Abruf","PDF-Prüfung","Quellenart","Zugriff","Review-ID","Zielart","Ziel-ID","Verwendung","Beantragte Felder","Freigegebene Felder","Freigegebene Profile","Review-Sicherheit","Zielfreigabe","Scope bestätigt","Herkunft geprüft","Direkter Claim","Bewertungsgrund","Widerspruch","Auflösungsbelege","Auflösungsgrund","Veröffentlichung","Zeitliche Belegart","Gültig ab","Gültig bis","Belegtes Ereignisdatum","Ereignis frühestens","Ereignis spätestens","Review-Stichtag","Zeitliche Methode","Zeitliche Begründung","Historisch freigegeben","Ereignis freigegeben"],erows,[18,20,20,45,60,30,45,18,16,16,18,24,20,20,18,20,18,32,32,32,20,20,20,20,20,50,20,32,50,18,22,18,18,22,22,22,20,32,50,24,24]))
    drows=[[x.get("coverage_id"),(DISPLAY[x["delta_type"]],DISPLAY[x["delta_type"]]),x.get("change_cause"),x.get("market_change"),_stand(x.get("old_value"),catalog,en),_stand(x.get("new_value"),catalog,en),x.get("event_date"),x.get("evidence_ids"),"\n".join(
        p["product_scope"]+" ["+p["product_scope_id"]+"] · "+p["delta_type"]+" · "+p["market_change"]+
        (" · "+", ".join(sorted({ev.get("event_date") or str(ev.get("event_date_from"))+" / "+str(ev.get("event_date_to")) for ev in p["events"]})) if p["events"] else "")+
        (" · "+", ".join(p["evidence_ids"]) if p["evidence_ids"] else "")
        for p in x.get("product_changes",[]))] for x in changes if x["delta_type"]!="unchanged"]
    for row,x in zip(drows,(x for x in changes if x["delta_type"]!="unchanged")):
        row.extend([x.get("event_intervals",[]),run["baseline_as_of"],run["current_as_of"]])
    sheets.append(table_sheet("Delta- und Change-Log",["Coverage-ID","Delta","Änderungsart","Marktänderung","Alt","Neu","Ereignisdatum","Evidenz","Produktänderungen","Ereignisintervalle","Baseline-Stichtag","Aktueller Stichtag"],drows,[35,20,24,20,55,55,18,30,65,65,20,20]))
    sheets.append(table_sheet("Management Summary",["Merkmal","Wert"],[
       ["Kennzeichnung",label],["Baseline",run["baseline_id"]],["Zeitraum",run["baseline_as_of"]+" / "+run["current_as_of"]],
       ["Coverage vollständig",final.get("coverage_complete")],["Fachlicher Stand",final.get("content_release")],
       ["Reviewart",final.get("review_kind")],["Offene historische Nachweise",sum(c.get("historical_state")=="open" for c in final["cells"])],
       ["Technische Exportprüfung","Separat im Manifest; keine automatische Quellenprüfung"]],[38,90]))
    history_by_coverage={}
    for p in final.get("historical_claims",[]):history_by_coverage.setdefault(p["coverage_id"],[]).append(p)
    sheets.append(table_sheet("Prüfstand",["Coverage-ID","Technologie","Fachstatus","Bearbeitung vollständig","Historie","Kandidaten","Bearbeitungsstand","Recherchezustand (Snapshot)","Reviewzustand (Snapshot)","Blocker","Historisch offene Kandidaten","Historisch belegte Kandidaten"],[
       [c["coverage_id"],c["technology_id"],_status_label(_status(c),catalog,en),c.get("complete"),c.get("historical_state"),c.get("approved_candidate_ids"),_work_label(c,en),c.get("research_state"),c.get("review_state"),c.get("block_reason"),
        "\n".join(p["candidate_id"]+" · "+p["product_scope"]+" · "+p["as_of"]+" · "+p["work_state"]+" · "+p["gap_reason"] for p in history_by_coverage.get(c["coverage_id"],[]) if p["historical_state"]!="supported"),
        "\n".join(p["candidate_id"]+" · "+p["product_scope"]+" · "+p["as_of"]+" · "+str(p["status"])+" · "+", ".join(p["evidence_ids"]) for p in history_by_coverage.get(c["coverage_id"],[]) if p["historical_state"]=="supported")]
        for c in final["cells"]],[40,22,24,25,20,40,32,28,28,55,55,60]))
    if en:
        translated={'Evidenz-ID':'Evidence ID','Kandidat-ID':'Candidate ID','Quelle-ID':'Source ID','Quelle':'Source','Fundstelle':'Location','Beziehung':'Relationship','Abruf':'Retrieved','PDF-Prüfung':'PDF check',
          'Änderungsart':'Change cause','Marktänderung':'Market change','Alt':'Before','Neu':'New','Ereignisdatum':'Event date','Evidenz':'Evidence','Merkmal':'Item','Wert':'Value',
          'Kennzeichnung':'Label','Zeitraum':'Period','Coverage vollständig':'Coverage complete','Fachlicher Stand':'Content release','Reviewart':'Review kind',
          'Offene historische Nachweise':'Open historical evidence','Technische Exportprüfung':'Technical export check','Technologie':'Technology','Fachstatus':'Content status',
          'Bearbeitung vollständig':'Review complete','Historie':'Historical evidence','Kandidaten':'Candidates','Legende':'Legend',
          'Coriolis':'Coriolis','Magnetisch-induktiv':'Electromagnetic','Schwebekörper':'Variable area','Ultraschall':'Ultrasonic','Druck':'Pressure','Füllstand':'Level','Temperatur':'Temperature',
          'Grün: verfügbar / PoE; Gelb: Planung; Grau: keine Infos; Rot: Negativbeleg.':'Green: available / PoE; yellow: planned; grey: no information; red: negative evidence.',
          'Blau: PoDL; Türkis: PoE + PoDL. Bearbeitungshinweise sind keine Fachstatus.':'Blue: PoDL; cyan: PoE + PoDL. Work states are not content statuses.',
          'Offene Gegen-Technologie, Bearbeitungszustand und Blocker: siehe Prüfstand.':'See Review status for outstanding technology checks, work states and blockers.',
          'Bearbeitungsstand':'Work state','Recherchezustand (Snapshot)':'Research state (snapshot)','Reviewzustand (Snapshot)':'Review state (snapshot)','Blocker':'Blocker','Historisch freigegeben':'Historical approval','Ereignis freigegeben':'Event approval',
          'Quellenart':'Source type','Zugriff':'Access state','Review-ID':'Review ID','Zielart':'Target type','Ziel-ID':'Target ID',
          'Verwendung':'Usage','Beantragte Felder':'Requested fields','Freigegebene Felder':'Released fields','Freigegebene Profile':'Released profiles',
          'Review-Sicherheit':'Review confidence','Zielfreigabe':'Target released','Scope bestätigt':'Scope confirmed','Herkunft geprüft':'Authenticity checked',
          'Direkter Claim':'Direct claim','Bewertungsgrund':'Assessment reason','Widerspruch':'Conflict','Auflösungsbelege':'Resolution evidence','Auflösungsgrund':'Resolution reason',
          'Veröffentlichung':'Publication date','Zeitliche Belegart':'Temporal basis','Gültig ab':'Valid from','Gültig bis':'Valid to','Belegtes Ereignisdatum':'Supported event date','Ereignis frühestens':'Earliest event date','Ereignis spätestens':'Latest event date','Review-Stichtag':'Review cutoff','Zeitliche Methode':'Temporal method','Zeitliche Begründung':'Temporal reason','Ereignisintervalle':'Event intervals','Baseline-Stichtag':'Baseline cutoff','Aktueller Stichtag':'Current cutoff',
          'Produktänderungen':'Product changes','Historisch offene Kandidaten':'Open historical claims','Historisch belegte Kandidaten':'Supported historical claims',
          'Separat im Manifest; keine automatische Quellenprüfung':'Separate manifest; sources not automatically verified',
          'Keine geprüfte Claimzuordnung':'No reviewed claim relationship'}
        names={'Quellenverzeichnis':'Sources','Delta- und Change-Log':'Change log','Prüfstand':'Review status'}
        for sheet in sheets:
            sheet['name']=names.get(sheet['name'],sheet['name'])
            sheet['rows']=[[(translated.get(v[0],v[0]),v[1]) if isinstance(v,tuple) else translated.get(v,v) if isinstance(v,str) else v for v in row] for row in sheet['rows']]
    return sheets

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py build mit --run-dir verwenden.")

