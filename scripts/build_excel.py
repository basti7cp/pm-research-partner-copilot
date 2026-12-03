"""Derived Excel views; never use workbook colors as the data source."""
from xlsx_writer import write_xlsx
from source_weighting import source_access_ok
from excel_layout import apply_layout
import json
from report_metrics import compute_report_metrics, delta_sort_key, delta_priority, confirmed_product, display_status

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
    return display_status(cell)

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


PRINCIPLES_EN={"coriolis":"Coriolis","electromagnetic":"Electromagnetic","variable_area":"Variable area",
               "ultrasonic":"Ultrasonic","vortex":"Vortex","pressure":"Pressure","level":"Level","temperature":"Temperature"}

def _principle_label(pr,catalog,en):
    return PRINCIPLES_EN.get(pr,catalog["principles"][pr]) if en else catalog["principles"][pr]

def _approved_profiles(c):
    # The final state is already reviewed. Do not recover profiles from candidates or source text.
    return sorted(set(c.get("approved_profiles") or [])) if _status(c)=="available" else []

def render_apl_cell(c,catalog,en):
    s=_status(c)
    if s=="available":
        text=" / ".join(_approved_profiles(c)) or "Ethernet-APL"
        style="verfügbar"
    elif s is None:
        text=_work_label(c,en);style="normal"
    else:
        text=_status_label(s,catalog,en);style=catalog["statuses"][s]
    if s is not None and _work(c)!="completed":text+=" · "+_work_label(c,en)
    return text,style

def render_power_cell(cs,selected,catalog,en):
    sts=[_status(c) for c in cs]
    positive=[catalog["technologies"][t] for t in ("poe","podl") if t in selected and sts[selected.index(t)]=="available"]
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
    return text,style

def build_matrix_legend(selected,en):
    """Reuse the matrix's existing styles; do not infer status from a style."""
    de_en=lambda de,eng:eng if en else de
    rows=[[(de_en("Legende","Legend"),"header")]]
    if selected==["ethernet_apl"]:
        rows.append([(de_en("verfügbar","available"),"verfügbar"),
                     de_en("Nur bestätigtes APL: freigegebene Profile oder Ethernet-APL; Profile über mehrere Produkte zusammengefasst.",
                           "Confirmed APL only: approved profiles or Ethernet-APL; profiles may span multiple products.")])
    else:
        for tech,style in (("poe","PoE"),("podl","PoDL")):
            if tech in selected:rows.append([(style,style),de_en("Technologie verfügbar","Technology available")])
        if set(selected)=={"poe","podl"}:
            rows.append([("PoE + PoDL","PoE + PoDL"),de_en("Beide Technologien verfügbar","Both technologies available")])
    rows.extend([
        [(de_en("in Planung","planned"),"in Planung"),de_en("Offiziell belegte Planung","Officially supported plan")],
        [(de_en("keine Infos","no information"),"keine Infos"),de_en("Abgeschlossene Prüfung ohne ausreichenden Statusbeleg","Completed review without sufficient status evidence")],
        [(de_en("nicht vorhanden","not available"),"nicht vorhanden"),de_en("Offizieller Negativbeleg","Official negative evidence")],
        [(de_en("Bearbeitung offen","Work incomplete"),"normal"),de_en("Arbeitszustand, kein Fachstatus; auch bei bestätigten Teilständen möglich.","Work state, not a content status; also possible beside supported partial claims.")],
    ])
    if set(selected)=={"poe","podl"}:
        rows.append([de_en("Kombinierte Übersicht: Verfügbarkeit vor Planung; Rot nur bei zwei Negativbelegen, Grau bei übrigen abgeschlossenen Kombinationen. Einzelstatus siehe Prüfstand.",
                           "Combined overview: availability before planning; red only for two negative statuses, grey for other completed combinations. See Review status for individual states.")])
    rows.append([de_en("Fachstatus, Bearbeitungszustand, Produktzuordnung und Evidenz getrennt auswerten: Prüfstand.",
                       "Use Review status to analyse content status, work state, product mapping and evidence separately.")])
    return rows

def build_review_rows(final,catalog,en):
    """One row per coverage, not per product. Preserve historical and work data."""
    history_by_coverage={}
    for p in final.get("historical_claims",[]):history_by_coverage.setdefault(p["coverage_id"],[]).append(p)
    profile_audit={}
    for a in final.get("evidence_review",[]):
        if (a.get("target_type")=="candidate" and a.get("target_released") is True
                and a.get("usage")=="decisive" and "communication_profiles" in a.get("effective_fields",[])):
            for profile in a.get("effective_profiles",[]):
                profile_audit.setdefault((a["target_id"],profile),set()).add(a["evidence_id"])
    rows=[]
    for c in final["cells"]:
        status=_status(c)
        products=c.get("products",[])
        mapping=[];names=[];evidence_ids=set()
        for p in products:
            cid=p.get("candidate_id")
            ids=sorted(set(p.get("evidence_ids") or []))
            profiles=sorted(set(p.get("approved_profiles") or [])) if p.get("claim_status")=="available" else []
            # Do not infer a product's profiles from the coverage-level union.
            mapping.append({"candidate_id":cid,"product_scope":p.get("product_scope"),
                "product_scope_id":p.get("product_scope_id"),"scope_kind":p.get("scope_kind","product"),
                "mode":p.get("mode"),"claim_status":p.get("claim_status"),"approved_profiles":profiles,
                "evidence_ids":ids,"profile_evidence_ids":{profile:sorted(profile_audit.get((cid,profile),set()) & set(ids)) for profile in profiles}})
            if p.get("product_scope"):
                prefix=("Category plan: " if en else "Kategorieplanung: ") if p.get("scope_kind")=="category" else ""
                names.append(prefix+p["product_scope"])
            evidence_ids.update(ids)
        # Preserve older candidate references even if the corresponding detail is missing.
        present={p["candidate_id"] for p in mapping}
        mapping.extend({"candidate_id":cid} for cid in c.get("approved_candidate_ids",[]) if cid not in present)
        histories=history_by_coverage.get(c["coverage_id"],[])
        rows.append([c["coverage_id"],catalog["companies"][c["company_id"]],_principle_label(c["principle_id"],catalog,en),
            catalog["technologies"][c["technology_id"]],_status_label(status,catalog,en),
            " / ".join(_approved_profiles(c)),"\n".join(names),mapping,sorted(evidence_ids),
            c.get("complete"),_work_label(c,en),c.get("research_state"),c.get("review_state"),c.get("block_reason"),c.get("historical_state"),
            "\n".join(p["candidate_id"]+" · "+p["product_scope"]+" · "+p["as_of"]+" · "+p["work_state"]+" · "+p["gap_reason"] for p in histories if p["historical_state"]!="supported"),
            "\n".join(p["candidate_id"]+" · "+p["product_scope"]+" · "+p["as_of"]+" · "+str(p["status"])+" · "+", ".join(p["evidence_ids"]) for p in histories if p["historical_state"]=="supported")])
    return rows

REVIEW_HEADERS=["Coverage-ID","Unternehmen","Messprinzip","Technologie","Fachstatus","Freigegebene Kommunikationsprofile",
                "Freigegebene Produkte / Lösungen","Produktbezogene Profilzuordnung","Evidenz-IDs","Bearbeitung vollständig",
                "Bearbeitungsstand","Recherchezustand (Snapshot)","Reviewzustand (Snapshot)","Blocker","Historie",
                "Historisch offene Kandidaten","Historisch belegte Kandidaten"]
REVIEW_HEADERS_EN=["Coverage ID","Company","Measurement principle","Technology","Content status","Approved communication profiles",
                   "Approved products / solutions","Product-specific profile mapping","Evidence IDs","Review complete",
                   "Work state","Research state (snapshot)","Review state (snapshot)","Blocker","Historical evidence",
                   "Open historical claims","Supported historical claims"]


DELTA_EN={"new":"New","changed":"Changed","removed":"Removed / discontinued","unclear":"Unclear","unchanged":"Unchanged"}
CAUSE_LABELS={"market_event":("Marktereignis","Market event"),"baseline_correction":("Baseline-Korrektur","Baseline correction"),
    "source_change":("Quellenänderung","Source change"),"criteria_change":("Kriterienänderung","Criteria change"),
    "scope_change":("Umfangsänderung","Scope change"),"product_status":("Produktstatus","Product status"),
    "unresolved":("Ungeklärt","Unresolved")}
MARKET_LABELS={"yes":("Ja","Yes"),"no":("Nein","No"),"unknown":("Unklar","Unknown")}
DELTA_HEADERS=["Priorität","Unternehmen","Messprinzip","Technologie","Delta","Änderungsursache","Marktänderung",
    "Alter Fachstatus","Neuer Fachstatus","Alte Profile","Neue Profile","Alte Produkte","Neue Produkte",
    "Alter Bearbeitungsstand","Neuer Bearbeitungsstand","Begründung","Ereignisdatum","Ereignisintervalle",
    "Produktänderungen","Evidenz-IDs","Quellenreferenzen","Baseline-Stichtag","Aktueller Stichtag","Coverage-ID"]
DELTA_HEADERS_EN=["Priority","Company","Measurement principle","Technology","Delta","Change cause","Market change",
    "Old content status","New content status","Old profiles","New profiles","Old products","New products",
    "Old work state","New work state","Reason","Event date","Event intervals","Product changes","Evidence IDs",
    "Source references","Baseline cutoff","Current cutoff","Coverage ID"]

def _local(mapping,value,en):
    return mapping.get(value,("",""))[int(en)]

def _delta_label(value,en):
    return DELTA_EN.get(value,"") if en else (DISPLAY.get(value,"Unverändert") if value=="unchanged" else DISPLAY.get(value,""))

def _display_work(c,en):
    return _work_label(c,en) if c else ("No comparison state" if en else "kein Vergleichsstand")

def _product_detail(c):
    return [{k:p.get(k) for k in ("candidate_id","product_scope_id","product_scope","scope_kind","mode","claim_status","approved_profiles","evidence_ids")}
            for p in (c or {}).get("products",[])]

def _source_refs(state,c,extra=()):
    if state is None:return {"available":False,"references":[]}
    ids={eid for p in (c or {}).get("products",[]) for eid in p.get("evidence_ids",[])}|set(extra)
    candidates=set((c or {}).get("approved_candidate_ids",[]))
    # Criteria references only when the criterion has a released value.
    ids.update(eid for k in state.get("criteria",[]) if k.get("candidate_id") in candidates and k.get("value") is not None and k.get("review_outcome")=="approved"
               for eid in k.get("evidence_ids",[]))
    evidence={e["evidence_id"]:e for e in state.get("evidence",[])}
    sources={s["source_id"]:s for s in state.get("sources",[])}
    rows=[]
    for eid in sorted(ids):
        e=evidence.get(eid,{})
        s=sources.get(e.get("source_id"),{})
        rows.append({"evidence_id":eid,"source_id":e.get("source_id"),"url":s.get("url"),"local_copy_ref":s.get("local_copy_ref"),
                     "publication_date":s.get("publication_date"),"revision_date":s.get("revision_date"),"resolved":bool(s)})
    return {"available":True,"references":rows}

def _reason(x,en,catalog,problems):
    de=lambda a,b:b if en else a
    cause=x.get("change_cause");old=x.get("old_value") or {};new=x.get("new_value") or {}
    reasons=[]
    if cause=="market_event":reasons.append(de("Marktereignis im Betrachtungszeitraum belegt.","Market event supported within the period."))
    elif cause=="baseline_correction":reasons.append(de("Historischer Status belegt; Korrektur des Kenntnisstands, keine Marktneuheit.","Historical status supported; correction of recorded knowledge, not a market launch."))
    elif cause=="source_change":reasons.append(de("Geprüfte Dokumentreferenz oder Version unterscheidet sich; keine bestätigte Marktänderung.","Reviewed document reference or version differs; no confirmed market change."))
    elif cause=="criteria_change":reasons.append(de("Dokumentierter Kriterienstand unterscheidet sich; keine bestätigte Marktänderung.","Recorded criterion state differs; no confirmed market change."))
    elif cause=="scope_change":reasons.append(de("Position im Untersuchungsumfang ergänzt." if not old else "Position aus Untersuchungsumfang entfallen.","Position added to scope." if not old else "Position removed from scope."))
    else:
        if old.get("complete") is not True:reasons.append(de("Alter Vergleichsstand nicht vollständig freigegeben.","Old comparison state not fully released."))
        if new.get("complete") is not True:reasons.append(de("Aktueller Bearbeitungsstand offen oder nicht vergleichbar.","Current work incomplete or not comparable."))
        if old.get("approved_profiles",[])!=new.get("approved_profiles",[]):
            reasons.append(de("Freigegebene Profile unterscheiden sich; Änderungszeitpunkt nicht bestätigt.","Approved profiles differ; timing of change not confirmed."))
        if not reasons:reasons.append(de("Vergleich oder zeitliche Beleglage nicht ausreichend geklärt.","Comparison or temporal evidence not sufficiently resolved."))
    codes={p.code for p in (problems or []) if p.path==x.get("coverage_id")}
    for code,labels in {"W_BASELINE_DATE_OPEN":("Stichtagsbindung offen.","Cutoff binding unresolved."),
                        "W_PRODUCT_IDENTITY_OPEN":("Produktidentität mehrdeutig.","Product identity ambiguous."),
                        "W_COMPARE_IDENTITY_OPEN":("Quellen-/Kriterienidentität offen.","Source/criterion identity unresolved."),
                        "W_PRODUCT_DELTA_OPEN":("Weitere Einzeländerungen ungeklärt.","Other product changes unresolved.")}.items():
        if code in codes:reasons.append(labels[int(en)])
    if any(confirmed_product(p) for p in x.get("product_changes",[])) and x.get("market_change")!="yes":
        reasons.append(de("Separat bestätigtes Einzelereignis vorhanden; Coverage-Delta bleibt unverändert klassifiziert.",
                          "Separately confirmed product event present; coverage classification retained."))
    return " ".join(reasons)

def build_change_sheet(run,final,changes,catalog,en,baseline=None,problems=None):
    rows=[]
    for x in sorted((x for x in changes if x.get("delta_type")!="unchanged"),key=delta_sort_key):
        cid=x.get("coverage_id","");parts=cid.split("|")
        co,pr,tech=parts if len(parts)==3 else ("","","")
        old=x.get("old_value");new=x.get("new_value")
        evidence_ids=sorted(set(x.get("evidence_ids",[]))|{eid for p in x.get("product_changes",[]) for eid in p.get("evidence_ids",[])})
        detail=[]
        for p in x.get("product_changes",[]):
            detail.append({**p,"display_delta":_delta_label(p.get("delta_type"),en),
                "display_cause":_local(CAUSE_LABELS,p.get("change_cause"),en),"display_market_change":_local(MARKET_LABELS,p.get("market_change"),en),
                "display_old_status":_status_label(p.get("old_status"),catalog,en),"display_new_status":_status_label(p.get("new_status"),catalog,en)})
        delta=x.get("delta_type")
        rows.append([delta_priority(x),catalog["companies"].get(co,co),_principle_label(pr,catalog,en) if pr in catalog["principles"] else pr,
            catalog["technologies"].get(tech,tech),(_delta_label(delta,en),DISPLAY.get(delta,"normal")),
            _local(CAUSE_LABELS,x.get("change_cause"),en),_local(MARKET_LABELS,x.get("market_change"),en),
            _status_label(_status(old or {}),catalog,en),_status_label(_status(new or {}),catalog,en),
            " / ".join(_approved_profiles(old or {}))," / ".join(_approved_profiles(new or {})),_product_detail(old),_product_detail(new),
            _display_work(old,en),_display_work(new,en),_reason(x,en,catalog,problems),x.get("event_date"),x.get("event_intervals",[]),
            detail,evidence_ids,{"baseline":_source_refs(baseline,old),"current":_source_refs(final,new,evidence_ids)},
            run["baseline_as_of"],run["current_as_of"],cid])
    s=table_sheet("Change log" if en else "Delta- und Change-Log",DELTA_HEADERS_EN if en else DELTA_HEADERS,rows,
        [12,25,24,20,22,25,20,23,23,30,30,55,55,28,28,65,20,50,75,30,75,20,20,40])
    for target,source in zip(s["rows"][1:],rows):target[0]=source[0]
    return s

def build_management_sheet(run,m,catalog,en,label,changes):
    L=lambda de,eng:eng if en else de
    rows=[];merges=[];section_rows=[]
    def section(de,eng):
        rows.append([(L(de,eng),"header")]);merges.append(f"A{len(rows)}:F{len(rows)}");section_rows.append(len(rows))
    def item(de,eng,value):
        rows.append([L(de,eng),value])
    def note(de,eng):
        rows.append([L(de,eng)]);merges.append(f"A{len(rows)}:F{len(rows)}")
    def header(values):rows.append([(v,"header") for v in values])
    rows.append([("Market Intelligence – Management Summary","title")]);merges.append("A1:F1")
    rows.append([(label,"subtitle")]);merges.append("A2:F2")
    section("01 Rechercheauftrag","01 Research scope")
    item("Lauf","Run",run["run_id"]);item("Baseline","Baseline",run["baseline_id"])
    item("Zeitraum","Period",run["baseline_as_of"]+" / "+run["current_as_of"])
    item("Unternehmen","Companies",len(run["scope"]["company_ids"]))
    item("Messprinzipien","Measurement principles",len(run["scope"]["principle_ids"]))
    item("Technologien","Technologies",", ".join(catalog["technologies"][t] for t in run["scope"]["technology_ids"]))
    section("02 Marktüberblick","02 Market overview")
    ts=m["technologies"]
    header([L("Fachstatus","Content status")]+[catalog["technologies"][t] for t in ts])
    for status in ("available","planned","no_info","not_available","without_status"):
        name=L("Ohne Fachstatus","Without content status") if status=="without_status" else _status_label(status,catalog,en)
        rows.append([(name,catalog["statuses"].get(status,"normal"))]+[a["statuses"][status] for a in ts.values()])
    for key,de,eng in (("total","Positionen gesamt","Total positions"),("completed","Vollständig bearbeitet","Completed"),
                        ("open","Offen (auch positive Teilstände)","Open (including positive partial states)"),
                        ("available_open","Verfügbar, noch offen","Available, still open"),("planned_open","Geplant, noch offen","Planned, still open")):
        rows.append([L(de,eng)]+[a[key] for a in ts.values()])
    note("Positionen = Unternehmen × Messprinzip × Technologie; keine Produktzahlen oder Marktanteile. Bearbeitungsstände überschneiden sich mit Fachstatus.",
         "Positions = company × measurement principle × technology; not product counts or market shares. Work states overlap content statuses.")
    section("03 KROHNE und Wettbewerber – APL","03 KROHNE and competitors – APL")
    if m["krohne_comparison"] is None:note("KROHNE oder APL nicht im Scope; kein KROHNE-Vergleich.","KROHNE or APL outside scope; no KROHNE comparison.")
    else:
        header([L("Unternehmen","Company"),L("Verfügbar","Available"),L("Geplant","Planned"),L("Offen","Open"),L("Positionen","Positions")])
        for a in sorted(m["apl_companies"],key=lambda a:(a["company_id"]!="krohne",a["company_id"])):
            rows.append([catalog["companies"][a["company_id"]],a["statuses"]["available"],a["statuses"]["planned"],a["open"],a["total"]])
        header([L("Messprinzip","Measurement principle"),"KROHNE",L("KROHNE vollständig","KROHNE complete"),
                L("Wettbewerber verfügbar","Competitors available"),L("Wettbewerber offen","Competitors open"),L("Wettbewerber gesamt","Competitors total")])
        for a in m["krohne_comparison"]:
            rows.append([_principle_label(a["principle_id"],catalog,en),_status_label(a["krohne_status"],catalog,en) or L("Ohne Fachstatus","Without content status"),
                L("Ja","Yes") if a["krohne_complete"] else L("Nein","No"),a["competitors_available"],a["competitors_open"],a["competitors_total"]])
        note("Dokumentierte Portfolioabdeckung, kein Ranking. Fehlende Informationen beweisen keinen Rückstand.","Recorded portfolio coverage, not a ranking. Missing information does not prove a competitive gap.")
    section("04 Bestätigte Marktänderungen","04 Confirmed market changes")
    d=m["delta"]
    if d is None:note("Vergleich nicht berechnet.","Comparison not computed.")
    else:
        for k,de,eng in (("confirmed_market_coverage","Bestätigte Marktänderungen (Coverage)","Confirmed market changes (coverage)"),
                         ("confirmed_market_new_coverage","Neue Verfügbarkeit (Coverage)","New availability (coverage)"),
                         ("confirmed_market_removed_coverage","Entfernt (Coverage)","Removed (coverage)"),
                         ("confirmed_market_changed_coverage","Weitere Marktänderungen (Coverage)","Other market changes (coverage)"),
                         ("confirmed_product_introductions","Produkteinführungen (Claims)","Product introductions (claims)"),
                         ("confirmed_product_discontinuations","Produktabkündigungen (Claims)","Product discontinuations (claims)"),
                         ("unclear_coverage_with_confirmed_product_event","Unklare Coverage mit bestätigtem Einzelereignis","Unclear coverage with confirmed product event")):
            item(de,eng,d[k])
        header([L("Technologie","Technology"),L("Markt-Coverage","Market coverage"),L("Einführungsclaims","Introduction claims"),L("Abkündigungsclaims","Discontinuation claims")])
        for t,a in (m["delta_by_technology"] or {}).items():
            rows.append([catalog["technologies"][t],a["confirmed_market_coverage"],a["confirmed_product_introductions"],a["confirmed_product_discontinuations"]])
        header([L("Unternehmen","Company"),L("Messprinzip","Measurement principle"),L("Technologie","Technology"),L("Delta","Delta"),L("Marktänderung","Market change"),L("Produktclaims","Product claims")])
        for x in sorted(changes or [],key=delta_sort_key):
            if x.get("market_change")!="yes" and not any(confirmed_product(p) for p in x.get("product_changes",[])):continue
            co,pr,tech=x["coverage_id"].split("|")
            rows.append([catalog["companies"].get(co,co),_principle_label(pr,catalog,en) if pr in catalog["principles"] else pr,catalog["technologies"].get(tech,tech),
                         _delta_label(x.get("delta_type"),en),_local(MARKET_LABELS,x.get("market_change"),en),
                         "\n".join(p.get("product_scope","") for p in x.get("product_changes",[]) if confirmed_product(p))])
        note("Coverage- und Produktclaims sind verschiedene Zählebenen, nicht addieren; derselbe Produktname kann mehrere Coverage-Claims haben.",
             "Coverage and product claims are different counting levels, do not add them; one product name may have multiple coverage claims.")
    section("05 Sonstige Veränderungen","05 Other changes")
    if d is not None:
        item("Vergleichspositionen (Alt-/Neu-Scope)","Comparison positions (old/new scope)",d["comparison_total"])
        item("Change-Log-Positionen","Change log positions",d["published"])
        for k in ("new","changed","removed","unclear","unchanged"):
            rows.append([_delta_label(k,en),d["types"][k]])
        item("Unveränderter Kenntnisstand, Markt unklar","Unchanged recorded knowledge, market unknown",d["unchanged_knowledge_only"])
        for k in ("baseline_correction","source_change","criteria_change","scope_change","product_status","unresolved"):
            rows.append([_local(CAUSE_LABELS,k,en),d["nonmarket_causes"].get(k,0)])
        note("Unklar bleibt im Change-Log. Unverändert ist keine Aussage über lückenlose Marktstabilität. Scope-Entfall ist keine Abkündigung.",
             "Unclear remains in the change log. Unchanged does not prove continuous market stability. Scope removal is not discontinuation.")
    section("06 Recherchequalität","06 Research quality")
    c=m["completion"]
    for k,de,eng in (("total","Beauftragte Positionen","Requested positions"),("completed","Vollständig bearbeitete Positionen","Completed positions"),("open","Offene Positionen","Open positions"),("progress_pct","Bearbeitungsfortschritt (%)","Completion progress (%)")):
        item(de,eng,c[k])
    for k,v in c["work_counts"].items():rows.append([WORK_LABELS[k][int(en)],v])
    history=m["history"];search=m["searches"]
    item("Historisch offene Einzelclaims","Open historical claims",history["open_claims"] if history is not None else None)
    item("Historisch betroffene Positionen","Coverage with open history",history["affected_coverage"] if history is not None else None)
    for k,de,eng in (("total","Suchversuche","Search attempts"),("failed","Fehlgeschlagene Suchversuche","Failed searches"),("resolved","Vollständig aufgelöst","Fully resolved"),("open","Offene Suchfehler","Open search failures")):
        item(de,eng,search[k] if search is not None else None)
    item("Offene Kriterien","Open criteria",m["open_criteria"])
    item("Vorgeschriebene Reviewart nicht erfüllt","Required review policy not met",
         L("Ja","Yes") if m["review_policy_open"] is True else L("Nein","No") if m["review_policy_open"] is False else None)
    item("Coverage vollständig","Coverage complete",L("Ja","Yes") if m["coverage_complete"] else L("Nein","No"))
    item("Fachlicher Freigabestand","Content release",_local({"approved":("Freigegeben","Approved"),"partial":("Entwurf / Teilstand","Draft / partial"),"blocked":("Blockiert","Blocked")},m["content_release"],en) or L("Unbekannt","Unknown"))
    item("Reviewart","Review kind",_local({"self":("Selbstprüfung","Self-review"),"independent":("Unabhängige Prüfung","Independent review")},m["review_kind"],en) or L("Nicht durchgeführt / unbekannt","Not performed / unknown"))
    item("Technische Datenprüfung","Technical data validation",_local({"passed":("Bestanden","Passed"),"failed":("Fehlgeschlagen","Failed")},m["technical_validation"],en) or L("Unbekannt","Unknown"))
    item("Unabhängige und visuelle Excel-Abnahme","Independent and visual Excel checks",L("Separat im Manifest; nicht automatisch freigegeben","Separate manifest; not automatically released"))
    note("Leere Kennzahlen = nicht auswertbar. Historie getrennt von aktueller Freigabe. Keine automatische Quellenprüfung.","Blank metrics = not evaluable. History separate from current release. No automated source verification.")
    return {"name":"Management Summary","rows":rows,"widths":[48,35,28,28,28,28],"merges":merges,"freeze_row":2,"section_rows":section_rows}

def build_report_sheets(run:dict,final:dict,changes:list[dict],catalog:dict,*,baseline=None,problems=None,metrics=None)->list[dict]:
    if run["route_id"]!="ethernet":raise ValueError("E_ROUTE_NOT_IMPLEMENTED: verification")
    scope=run["scope"];companies=scope["company_ids"];principles=scope["principle_ids"];techs=scope["technology_ids"]
    lookup={c["coverage_id"]:c for c in final["cells"]};sheets=[]
    draft=final.get("content_release")!="approved"
    label="ENTWURF – NICHT FINAL FREIGEGEBEN" if draft else "FACHLICH FREIGEGEBEN – technische Exportabnahme separat"
    en=run.get("language")=="en"
    if en:label="DRAFT – NOT RELEASED" if draft else "CONTENT APPROVED – export verification separate"
    if final.get("release_scope") == "technical_test":
        label = ("SYNTHETIC TEST · " if en else "SYNTHETISCHER TEST · ") + label
    def cell(co,pr,t):return lookup.get("|".join((co,pr,t)),{})
    for name,selected in [("Ethernet-APL Matrix",[t for t in techs if t=="ethernet_apl"]),
                          ("PoE-PoDL Matrix",[t for t in techs if t in {"poe","podl"}])]:
        if not selected:continue
        rows=[[(label+" | "+run["run_id"],"title")],[(str(run["current_as_of"])+" · "+", ".join(selected),"subtitle")],[],
              [("Company" if en else "Unternehmen","header")]+[(_principle_label(p,catalog,en),"header") for p in principles]]
        for co in companies:
            row=[catalog["companies"][co]]
            for pr in principles:
                cs=[cell(co,pr,t) for t in selected]
                if selected==["ethernet_apl"]:
                    text,style=render_apl_cell(cs[0],catalog,en)
                else:
                    text,style=render_power_cell(cs,selected,catalog,en)
                row.append((text,style))
            rows.append(row)
        from xlsx_writer import col_name
        last=col_name(len(principles)+1)
        merges=[f"A1:{last}1",f"A2:{last}2"]
        rows.append([])
        for legend_row in build_matrix_legend(selected,en):
            rows.append(legend_row);n=len(rows)
            if len(legend_row)==1:merges.append(f"A{n}:{last}{n}")
            elif len(principles)>1:merges.append(f"B{n}:{last}{n}")
        sheets.append({"name":name,"rows":rows,"widths":[25]+[29]*len(principles),"merges":merges,"freeze_row":4})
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
            pdf_result = e["pdf_visual_check"]
            if run.get("restrictions_version") == 1 and pdf_result == "passed":
                pdf_result = " · ".join([("passed" if source_access_ok(s,e,True) else "open"), str(e.get("access_method") or "unknown"),
                                         str(e.get("view_basis") or "undocumented")])
            erows.append([e["evidence_id"],e["candidate_id"],s["source_id"],s["title"],s.get("url"),e["locator"],e["claim_scope"],e["relationship"],s.get("revision_date"),s.get("retrieved_at"),pdf_result,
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
    metrics=metrics if metrics is not None else compute_report_metrics(run,final,changes,problems)
    sheets.append(build_change_sheet(run,final,changes,catalog,en,baseline,problems))
    sheets.append(build_management_sheet(run,metrics,catalog,en,label,changes))
    sheets.append(table_sheet("Review status" if en else "Prüfstand",REVIEW_HEADERS_EN if en else REVIEW_HEADERS,
        build_review_rows(final,catalog,en),[40,25,26,22,24,35,45,75,30,25,32,28,28,55,20,55,60]))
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
            if sheet['name'] in {'Ethernet-APL Matrix','PoE-PoDL Matrix','Review status','Change log','Management Summary'}:continue
            sheet['name']=names.get(sheet['name'],sheet['name'])
            sheet['rows']=[[(translated.get(v[0],v[0]),v[1]) if isinstance(v,tuple) else translated.get(v,v) if isinstance(v,str) else v for v in row] for row in sheet['rows']]
    return apply_layout(sheets,run,final)

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py build mit --run-dir verwenden.")

