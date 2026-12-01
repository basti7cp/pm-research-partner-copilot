# FIX-04 – Search Failure Resolution

Stand 2026-12-01; Basis 9edc90b45ec98742064863cbfe6dcd77392f2087. Keine neue Herstellerrecherche. Regelstand 1.1, Schema 1.0 unverändert.

## Abnahme
23 neue synthetische Unit-Tests: Altverhalten, nur failed, gemischte Suchen ohne Auflösung, gültige Auflösung, failed/fremde/fehlende Alternativen, fehlende Begründung, Mehrfach-Coverage, mehrere Fehlversuche, Reviewpolicy, no_info, fehlender Anker, alte Datensätze, Duplikate, Rückverweise, unbegonnenes Review, falscher Zielstatus, Kompatibilität, Completion Gate/Bericht, ungültiger Fehlergrund, leere Alternativen und Verifikationsroute.

Vom Repository-Stamm:
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix04-preflight

Soll: 154 Unit-Tests (131 Bestand + 23 neu), 103 Offline-Preflight-Prüfungen. Nicht als bestanden aus Sollwerten ableiten. openpyxl bei Bedarf installieren. Testausführung und Merge separat dokumentieren.

## Grenzen und Entscheidungen
Keine neue Matrixstatusart, keine automatische Wiederholung oder semantische Gleichwertigkeitsprüfung. Reviewliste pro Coverage-/Fehlversuchspaar, keine automatische Auflösung. Vorhandene geeignete Alternativen dürfen begründet wiederverwendet werden. Rückverweise werden für failed technisch verpflichtend; alte konsistente Datensätze bleiben kompatibel, alte inkonsistente Datensätze müssen in einer neuen Runde korrigiert werden. Unveränderte alte Artefakte am ursprünglichen Commit reproduzieren. Direkte Quellenpflicht, historische Beleglücken und Completion Gate bleiben bestehen. Kein Beweis tatsächlicher LLM-Regelbefolgung durch synthetische Tests; Phase 3 ausstehend.
