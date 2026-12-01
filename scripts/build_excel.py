"""Derived Excel views; never use workbook colors as the data source."""
from xlsx_writer import write_xlsx
import json

DISPLAY={"new":"Neu","changed":"Geändert","removed":"Entfernt / abgekündigt","unclear":"Unklar"}
def _value(v):
    if v is None:return ""
    return json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list)) else str(v)
def _stand(cell,catalog,en):
    if not cell:return 'No comparison state' if en else 'kein Vergleichsstand'
    status=cell.get('final_status')
    labels={'available':'available','planned':'planned','no_info':'no information','not_available':'not available'} if en else catalog['statuses']
    text=labels.get(status,'not reviewed' if en else 'nicht geprüft')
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
                cs=[cell(co,pr,t) for t in selected];sts=[c.get("final_status") for c in cs]
                if selected==["ethernet_apl"]:
                    c=cs[0];s=sts[0]
                    if s=="available":text=" / ".join(c.get("approved_profiles",[])) or "Ethernet-APL";style="verfügbar"
                    elif s is None:text="not reviewed" if en else "nicht geprüft";style="normal"
                    else:text={"planned":"planned","no_info":"no information","not_available":"not available"}[s] if en else catalog["statuses"][s];style=catalog["statuses"][s]
                else:
                    positive=[catalog["technologies"][t] for t,s in zip(selected,sts) if s=="available"]
                    if positive:text=" + ".join(positive);style=text
                    elif any(s is None for s in sts):text="not reviewed" if en else "nicht geprüft";style="normal"
                    elif "planned" in sts:text="planned" if en else "in Planung";style="in Planung"
                    elif all(s=="not_available" for s in sts):text="not available" if en else "nicht vorhanden";style="nicht vorhanden"
                    else:text="no information" if en else "keine Infos";style="keine Infos"
                row.append((text,style))
            rows.append(row)
        rows += [[],[("Legende","header")],["Grün: verfügbar / PoE; Gelb: Planung; Grau: keine Infos; Rot: Negativbeleg."],
                 ["Blau: PoDL; Türkis: PoE + PoDL. Nicht geprüft ist kein endgültiger Fachstatus."],
                 ["Offene Gegen-Technologie und Reviewdetails: siehe Prüfstand."]]
        from xlsx_writer import col_name
        sheets.append({"name":name,"rows":rows,"widths":[25]+[29]*len(principles),"merges":[f"A1:{col_name(len(principles)+1)}1",f"A2:{col_name(len(principles)+1)}2"],"freeze_row":4})
    sources={s["source_id"]:s for s in final.get("sources",[])}
    erows=[]
    for e in final.get("evidence",[]):
        s=sources[e["source_id"]];erows.append([e["evidence_id"],e["candidate_id"],s["source_id"],s["title"],s.get("url"),e["locator"],e["claim_scope"],e["relationship"],s.get("revision_date"),s.get("retrieved_at"),e["pdf_visual_check"]])
    for s in sources.values():
        if not any(e["source_id"]==s["source_id"] for e in final.get("evidence",[])):erows.append(["","",s["source_id"],s["title"],s.get("url"),"Keine geprüfte Claimzuordnung","","",s.get("revision_date"),s.get("retrieved_at"),""])
    sheets.append(table_sheet("Quellenverzeichnis",["Evidenz-ID","Kandidat-ID","Quelle-ID","Quelle","Link","Fundstelle","Claim","Beziehung","Revision","Abruf","PDF-Prüfung"],erows,[18,20,20,45,60,30,45,18,16,16,18]))
    drows=[[x.get("coverage_id"),(DISPLAY[x["delta_type"]],DISPLAY[x["delta_type"]]),x.get("change_cause"),x.get("market_change"),_stand(x.get("old_value"),catalog,en),_stand(x.get("new_value"),catalog,en),x.get("event_date"),x.get("evidence_ids")] for x in changes if x["delta_type"]!="unchanged"]
    sheets.append(table_sheet("Delta- und Change-Log",["Coverage-ID","Delta","Änderungsart","Marktänderung","Alt","Neu","Ereignisdatum","Evidenz"],drows,[35,20,24,20,55,55,18,30]))
    sheets.append(table_sheet("Management Summary",["Merkmal","Wert"],[
       ["Kennzeichnung",label],["Baseline",run["baseline_id"]],["Zeitraum",run["baseline_as_of"]+" / "+run["current_as_of"]],
       ["Coverage vollständig",final.get("coverage_complete")],["Fachlicher Stand",final.get("content_release")],
       ["Reviewart",final.get("review_kind")],["Offene historische Nachweise",sum(c.get("historical_state")=="open" for c in final["cells"])],
       ["Technische Exportprüfung","Separat im Manifest; keine automatische Quellenprüfung"]],[38,90]))
    sheets.append(table_sheet("Prüfstand",["Coverage-ID","Technologie","Fachstatus","Bearbeitung vollständig","Historie","Kandidaten"],[
       [c["coverage_id"],c["technology_id"],c.get("final_status"),c.get("complete"),c.get("historical_state"),c.get("approved_candidate_ids")] for c in final["cells"]],[40,22,24,25,20,40]))
    if en:
        translated={'Evidenz-ID':'Evidence ID','Kandidat-ID':'Candidate ID','Quelle-ID':'Source ID','Quelle':'Source','Fundstelle':'Location','Beziehung':'Relationship','Abruf':'Retrieved','PDF-Prüfung':'PDF check',
          'Änderungsart':'Change cause','Marktänderung':'Market change','Alt':'Before','Neu':'New','Ereignisdatum':'Event date','Evidenz':'Evidence','Merkmal':'Item','Wert':'Value',
          'Kennzeichnung':'Label','Zeitraum':'Period','Coverage vollständig':'Coverage complete','Fachlicher Stand':'Content release','Reviewart':'Review kind',
          'Offene historische Nachweise':'Open historical evidence','Technische Exportprüfung':'Technical export check','Technologie':'Technology','Fachstatus':'Content status',
          'Bearbeitung vollständig':'Review complete','Historie':'Historical evidence','Kandidaten':'Candidates','Legende':'Legend',
          'Coriolis':'Coriolis','Magnetisch-induktiv':'Electromagnetic','Schwebekörper':'Variable area','Ultraschall':'Ultrasonic','Druck':'Pressure','Füllstand':'Level','Temperatur':'Temperature',
          'Grün: verfügbar / PoE; Gelb: Planung; Grau: keine Infos; Rot: Negativbeleg.':'Green: available / PoE; yellow: planned; grey: no information; red: negative evidence.',
          'Blau: PoDL; Türkis: PoE + PoDL. Nicht geprüft ist kein endgültiger Fachstatus.':'Blue: PoDL; cyan: PoE + PoDL. Not reviewed is not a final content status.',
          'Offene Gegen-Technologie und Reviewdetails: siehe Prüfstand.':'See Review status for outstanding technology checks.',
          'Separat im Manifest; keine automatische Quellenprüfung':'Separate manifest; sources not automatically verified',
          'Keine geprüfte Claimzuordnung':'No reviewed claim relationship'}
        names={'Quellenverzeichnis':'Sources','Delta- und Change-Log':'Change log','Prüfstand':'Review status'}
        for sheet in sheets:
            sheet['name']=names.get(sheet['name'],sheet['name'])
            sheet['rows']=[[(translated.get(v[0],v[0]),v[1]) if isinstance(v,tuple) else translated.get(v,v) if isinstance(v,str) else v for v in row] for row in sheet['rows']]
    return sheets

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py build mit --run-dir verwenden.")

