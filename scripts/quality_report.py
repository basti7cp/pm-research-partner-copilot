"""Technical reports do not claim to have verified market sources."""
from contracts import Problem

def render_quality(run:dict,final:dict|None,problems:list[Problem])->str:
    final=final or {}
    lines=["# Prüfbericht","",f"Lauf: {run['run_id']}",f"Zeitraum: {run['baseline_as_of']} bis {run['current_as_of']}","",
      f"Technische Datenprüfung: {final.get('technical_validation','not_run')}",
      f"Bearbeitungsumfang vollständig: {final.get('coverage_complete',False)}",
      f"Fachlicher Freigabestand: {final.get('content_release','blocked')}",
      f"Reviewart: {final.get('review_kind') or 'nicht durchgeführt'}",
      f"Prüferidentität: {final.get('reviewer_identity') or 'keine'}","",
      "Fachliche Entscheidungen stammen aus dokumentierten Reviews. Das Programm hat die Quellen nicht selbst recherchiert oder als wahr verifiziert.",
      "Die technische Excel-Abnahme wird gesondert im Exportmanifest dokumentiert.","","## Befunde",""]
    lines += [f"- {p.code} · {p.path}: {p.message}" for p in problems] or ["Keine technischen Befunde; dies ersetzt keine fachliche Quellenprüfung."]
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    raise SystemExit("Bitte scripts/run_pipeline.py validate oder build mit --run-dir verwenden.")

