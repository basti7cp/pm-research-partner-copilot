# FIX-03 – Completion Gate, Prüfplan

Stand 2026-12-01; Basis 1d64f8648628bc50ca756d31f4007eb822c387b5. Technische Regelversion 1.1 bleibt unverändert. Kein neuer Marktcheck.

## Sollprüfung

14 neue synthetische Regressionstests in tests/test_fix03_completion_gate.py: vollständiger/unbegonnener/teilweise geprüfter Stand, kompatibles validate, technische Fehlerpriorität, Build-Sperre und Entwurfsmodus, fehlende Reviewart, offene Kriterien trotz vollständiger Zellen, alle offenen Zellen dokumentiert blockiert, gemischte offene/blockierte Zellen, Fortschrittszählung, unveränderte Arbeits-/Snapshotbytes, fehlender Snapshotkontext und Fehlerbericht. Bestehende FIX-01-Regressionsprüfungen bleiben verpflichtend; FIX-02-Promptregeln unverändert.

Vom Repository-Stamm:
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix03-preflight

Soll: 131 Unit-Tests (117 Bestand + 14 neu), 103 bestehende Offline-Preflight-Prüfungen. Kein Erfolg aus Sollwerten ableiten. Codespaces ggf. openpyxl installieren. Neuen Ausgabepfad wählen.

## Grenzen

Das Gate nutzt bestehendes coverage_complete; keine automatische externe Blockerprüfung oder LLM-Steuerung. BLOCKED bedeutet ausschließlich dokumentierte Blocker aller offenen Coverage-Zellen ohne zusätzliche Kriterien-/Reviewpolicy-Warnung, nicht nachgewiesene Unmöglichkeit. Exit 2 auch bei BLOCKED. Historische Beleglücken, fehlgeschlagene Suchversuche und Matrixstatus bleiben Gegenstand separater FIXs. Keine neue Baseline-Promotion. Tatsächliche Befolgung der Fortsetzungsregeln in Phase 3 testen. Neue Instruktionshashes gelten für neue Läufe. Technische Abnahme und Merge noch ausstehend.
