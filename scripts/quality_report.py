"""Technical reports do not claim to have verified market sources."""
from contracts import Problem
from report_metrics import completion_metrics


def render_completion(final:dict|None,problems:list[Problem],snapshot:dict|None=None)->list[str]:
    """Describe the validated round, not the live working file or external access."""
    lines=["## Abschlussprüfung (FIX-03)",""]
    if final is None or any(p.code.startswith("E_") for p in problems):
        return lines+["Completion Gate: nicht auswertbar (technische Prüfung fehlgeschlagen)",
                      "Nächste Handlung: technische Fehler beheben; keine Abschlussfreigabe.",""]
    metrics=completion_metrics(final,snapshot)
    cells=final["cells"]
    opened=[c for c in cells if c.get("complete") is not True]
    done=metrics["completed"]
    labels={"blocked":"blockiert dokumentiert","not_started":"nicht begonnen","searching":"in Recherche",
            "search_open":"Suchprüfung offen","review_open":"in Prüfung / Abschluss offen","unknown":"Arbeitszustand unbekannt"}
    groups={label:metrics["work_groups"][state] for state,label in labels.items()}
    criteria=sorted({p.path for p in problems if p.code=="W_CRITERION_OPEN"})
    policy=any(p.code=="W_REVIEW_POLICY" for p in problems)
    blocked=len(groups["blockiert dokumentiert"])
    if final["coverage_complete"]:
        state="COMPLETE"
        action="Regulärer Build zulässig, sofern alle weiteren Build-Prüfungen bestehen; Exportabnahme bleibt separat."
    elif opened and blocked==len(opened) and not criteria and not policy:
        state="BLOCKED"
        action="Dokumentierte Blocker und Alternativen prüfen; nur bei tatsächlicher Nichtfortsetzbarkeit Teilstand sichern."
    else:
        state="INCOMPLETE"
        action="Bearbeitbare Positionen und offene Prüfungen fortsetzen; tatsächliche Blocker separat behandeln."
    lines += [f"Completion Gate: {state}",
              f"Beauftragte Coverage-IDs: {len(cells)}",
              f"Vollständig bearbeitete Coverage-IDs: {done}",
              f"Offene Coverage-IDs: {len(opened)}",
              f"Bearbeitungsfortschritt: {100*done/len(cells):.1f} %" if cells else "Bearbeitungsfortschritt: nicht auswertbar",
              f"Offene verpflichtende Kriterien: {len(criteria)}",
              f"Vorgeschriebene Reviewart nicht erfüllt: {'ja' if policy else 'nein'}",
              "Arbeitszustände sind aus der geprüften Runde abgeleitet; Blocker stammen aus dem dokumentierten Snapshot. Tatsächliche Bearbeitbarkeit ist fachlich zu prüfen.",
              f"Nächste Handlung: {action}",""]
    for label,ids in groups.items():
        lines.append(f"- {label}: {len(ids)}")
        lines.extend(f"  - {cid}" for cid in sorted(ids))
    if criteria:
        lines.append("- Offene Kriterien-IDs: "+", ".join(criteria))
    lines += ["","Historische Beleglücken bleiben separat sichtbar; FIX-03 ändert ihre bestehende Freigabelogik nicht.",""]
    return lines


def render_quality(run:dict,final:dict|None,problems:list[Problem],*,snapshot:dict|None=None,metrics:dict|None=None)->str:
    report=final or {}
    lines=["# Prüfbericht","",f"Lauf: {run['run_id']}",f"Zeitraum: {run['baseline_as_of']} bis {run['current_as_of']}","",
      f"Technische Datenprüfung: {report.get('technical_validation','not_run')}",
      f"Bearbeitungsumfang vollständig: {report.get('coverage_complete',False)}",
      f"Fachlicher Freigabestand: {report.get('content_release','blocked')}",
      f"Reviewart: {report.get('review_kind') or 'nicht durchgeführt'}",
      f"Prüferidentität: {report.get('reviewer_identity') or 'keine'}","",
      "Fachliche Entscheidungen stammen aus dokumentierten Reviews. Das Programm hat die Quellen nicht selbst recherchiert oder als wahr verifiziert.",
      "Die technische Excel-Abnahme wird gesondert im Exportmanifest dokumentiert.",""]
    lines += render_completion(final,problems,snapshot)
    summary=report.get("search_failure_summary")
    if summary is not None and not any(p.code.startswith("E_") for p in problems):
        pairs=summary["coverage_pairs"]
        open_ids={p["failed_search_id"] for p in pairs if not p["resolved"]}
        resolved_ids={p["failed_search_id"] for p in pairs if p["resolved"]}-open_ids
        lines += ["## Suchfehler (FIX-04)","",
                  f"Dokumentierte Suchversuche: {summary['search_count']}",
                  f"Fehlgeschlagene Suchversuche: {summary['failed_search_count']}",
                  f"Vollständig aufgelöste Fehlversuche: {len(resolved_ids)}",
                  f"Weiterhin offene Fehlversuche: {summary['failed_search_count']-len(resolved_ids)}",
                  f"Aufgelöste Coverage-/Such-ID-Paare: {sum(p['resolved'] for p in pairs)}",
                  f"Offene Coverage-/Such-ID-Paare: {sum(not p['resolved'] for p in pairs)}",
                  "Auflösung = dokumentierte fachliche Reviewentscheidung, keine automatische Quellenprüfung.",""]
        for pair in pairs:
            r=pair["resolution"]
            detail=("aufgelöst durch "+", ".join(r["alternative_search_ids"])+" | "+r["reason"]) if r else "offen"
            lines.append(f"- {pair['coverage_id']} | {pair['failed_search_id']} | {detail}"+
                         (f" | Fehler: {pair['failure_reason']}" if pair["failure_reason"] else ""))
        lines.append("")
    if final is not None and not any(p.code.startswith("E_") for p in problems):
        historical_open=[(c["coverage_id"],p.get("candidate_id"),p.get("product_scope"))
                         for c in final["cells"] for p in c.get("products",[]) if p.get("historical_state")!="supported"]
        lines += ["## Historische Einzelclaims (FIX-07)","",
                  f"Historisch offene Einzelclaims: {len(historical_open)}",
                  "Historische Freigabe ist getrennt von der aktuellen Fachfreigabe.",""]
        for cid,pid,scope in historical_open:lines.append(f"- {cid} | {pid} | {scope}")
        lines.append("")
    if final is not None and "evidence_review" in final and not any(p.code.startswith("E_") for p in problems):
        audit=final["evidence_review"]
        lines += ["## Evidenzgewichtung (FIX-08)","",
                  "Sicherheitslevel sind dokumentierte Reviewerurteile, keine statistischen Wahrscheinlichkeiten.",
                  f"Entscheidende Evidenzbewertungen: {sum(a['usage']=='decisive' for a in audit)}",
                  f"Bewertungen mit freigegebenen Feldern: {sum(bool(a['effective_fields']) for a in audit)}",
                  f"Kontextbewertungen: {sum(a['usage']=='context' for a in audit)}",
                  f"Nicht bewertete Reviewreferenzen: {sum(a['usage']=='unassessed' for a in audit)}",
                  f"Nicht freigegebene Konfliktauflösungen: {sum(a['usage']=='conflict' and not a['conflict_resolved'] for a in audit)}",""]
    if final is not None and "historical_tasks" in final and not any(p.code.startswith("E_") for p in problems):
        lines += ["## Zeitliche Prüfung (FIX-09)","",
                  "Historischer Stichtag: "+final["baseline_as_of"],
                  "Aktueller Stichtag: "+final["current_as_of"],
                  f"Historisch offene Einzelclaims: {len(final['historical_tasks'])}",
                  "Historische Arbeit und heutige Fachfreigabe getrennt.",""]
        for task in final["historical_tasks"]:
            lines.append(f"- {task['candidate_id']} | {task['as_of']} | {task['work_state']} | {task['gap_reason']}")
        lines.append("")
    if metrics is not None and metrics.get("delta") is not None:
        d=metrics["delta"]
        lines += ["## Berichtskonsistenz (FIX-11)","",
                  f"Vergleichspositionen: {d['comparison_total']}",
                  f"Change-Log-Positionen: {d['published']}",
                  f"Bestätigte Marktänderungen (Coverage): {d['confirmed_market_coverage']}",
                  f"Unklare Vergleiche: {d['types']['unclear']}",
                  f"Bestätigte Produkteinführungen (Produkt-/Coverage-Claims): {d['confirmed_product_introductions']}",
                  f"Bestätigte Produktabkündigungen (Produkt-/Coverage-Claims): {d['confirmed_product_discontinuations']}",
                  "Kennzahlen aus report_metrics.json; keine zusätzliche fachliche Freigabe.",""]
    lines += ["## Befunde",""]
    lines += [f"- {p.code} · {p.path}: {p.message}" for p in problems] or ["Keine technischen Befunde; dies ersetzt keine fachliche Quellenprüfung."]
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py validate oder build mit --run-dir verwenden.")
