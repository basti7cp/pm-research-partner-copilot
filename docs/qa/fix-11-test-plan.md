# FIX-11 – Management Summary und Delta

Stand 2026-12-02; Ausgangscommit 6beafcd440615ccad5433f948f60f93416ab165d, FIX-10 abgenommen.

## Entscheidungen und Grenzen

- Nutzer genehmigte alle elf Ansätze; Implementierung nur eigener Branch. Keine selbstständigen Merges.
- Ethernet: lauflokale Quellen- und Kriterien-IDs sind Referenzen, keine stabile Identität. Dokumentvergleich über exakte Referenz/Version, produktbezogen; Hashvergleich nur bei beidseitigen Hashes. Kriterien über stabile Produkt-/Modusidentität, key/value/unit. Ungelöste Identität => unclear. Bisherige Produkt-/Zeit-/Coverage-/Review-Gates unverändert; Verifikation unverändert.
- Report-Metriken aus geprüften Datenobjekten, report_metrics.json im Manifest. Sechs Summary-Abschnitte, Zahlen statt Zahlentext. 24 Change-Log-Spalten, Priorisierung ohne Reklassifikation, alle unclear erhalten, unchanged intern. Quellenreferenzen getrennt je Lauf. DE/EN sichtbare Labels; technische Detail-JSON-Enums bleiben original. Keine neuen Blätter oder Fachstatus. Keine echte Recherche, keine Baseline-Promotion, keine visuelle Abnahme, kein Drucklayout.
- Vergleich zählt Coverage-Claims und Produkt-/Coverage-Claims getrennt; keine Marktanteile oder eindeutige physische Produktstückzahlen. Scope-Entfall kein Marktereignis. Historische Aufgaben nicht mit aktueller Fertigstellung verrechnen.
- Tests: 39 neue Unit-Tests (T01–T40 über Tests/Subtests; bestehende positionsgebundene Excel-Assertions auf Header umgestellt, konsistente Kandidaten-ID-Umbenennung im Alt-Test). Zusätzliche Preflight-Prüfungen: 4 automatische Manifest-Hashprüfungen für die neue Datei, 3 je vier synthetischen Szenarien und 3 Real-Baseline-Prüfungen = 19. Erwartet 379 Unit-Tests und 163 Preflight-Prüfungen; Ist-Ergebnisse offen.

    python -m pip install openpyxl
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix11-preflight

Für Wiederholungen neuen Ausgabepfad verwenden. Visuelle Prüfung separat. Kein eigener Testlauf behauptet.
