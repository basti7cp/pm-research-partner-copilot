# FIX-10 – Matrixdarstellung

Stand 2026-12-02. Basis FIX-09 972858cb4c83a1fbf462435459be009c51d792cb. Nutzer hat FIX-09-Merge bestätigt; Connector zeigt weiterhin vorherigen main-Stand. Kein Merge durch Assistenten. FIX-10 nur auf eigenem Branch.

## Entscheidungen
- Variante C: Hauptmatrix behält verfügbare APL-Profile bzw. Ethernet-APL als Fallback, Fachstatus bei übrigen Positionen, FIX-06-Arbeitshinweise und Farben. Profilunion ist kein Produktclaim. PoE/PoDL kompakte Zusammenfassung, keine gegenseitige Freigabe.
- 17 Spalten im Prüfstand, eine Zeile pro Coverage-ID. Produkt-/Profil-/Evidenzzuordnung als JSON-Liste innerhalb derselben Zeile; Kandidaten-ID erhalten, historische Spalten erhalten. Produktbelegliste nicht pauschal Profilbeleg. Nur effektive entscheidende aktuelle Kandidatenevidenz für konkrete Profile. Keine neue Matrix, keine neuen Status. Matrixlegenden technologiespezifisch und DE/EN. Keine fachliche Bewertungs-/Delta-/Schemaänderung, keine reale Recherche. Drucklayout bleibt FIX-12.
- Einzelne Profilfilter über Enthält in Excel; JSON bleibt operative Quelle. Visuelle Prüfung separat. Bei mehreren Produktdetails kann die Zeile lang werden; vollständige Daten liegen in JSON.

## Prüfplan
27 neue Unit-Tests in tests/test_fix10_matrix_presentation.py; T01–T28 über einzelne Tests und Subtests: Profile, Fallback, Nichtfreigabe, Statusfarben/Labels, offene und teilweise positive Coverage, getrennte Felder, produktspezifische Evidenzzuordnung und deren Grenzen, historische und alte Kandidatenreferenzen, sämtliche 16 abgeschlossenen PoE/PoDL-Kombinationen, Teilumfang, Legenden, Sprache, 288 eindeutige Coverage-Zeilen, sechs Blätter, unabhängiger XLSX-Readback und Nichtmutation. Bestehende Tests unverändert, historische Detailspalten weiterhin am Ende. 15 zusätzliche Offline-Preflight-Prüfungen (6 je complete-de/en und 3 real-baseline-draft). Alle APL-Positionen gegen die JSON-Fachstatus und Farben prüfen, zusätzlich exakte aktuelle Profil-Evidenzzuordnung und vollständige offene APL-Matrix prüfen.

    python -m pip install openpyxl
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix10-preflight

Soll: 340 Unit-Tests, 144 Preflight-Prüfungen. Neuer Ausgabepfad für Wiederholung. Ist-Tests, Merge und unabhängige visuelle Abnahme nicht vorwegnehmen.

## Technische Abnahme – 2026-12-02

- Nutzer meldet 340 Unit-Tests OK und 144 Offline-Preflight-Prüfungen bestanden; beide Sollwerte erreicht. Kein eigener Testlauf, keine Rohlogs eingesehen.
- Implementierung 15de4e5ec17e5ac6927d106334f647e144d433fa; Merge PR #9 in main fe1c182bf758702742011abfb6ba61eae61b29f7. Eltern und Tree verifiziert, Branch ist vollständig enthalten (0 ahead). FIX-09-Implementierung 972858cb ist über die Branch-Abstammung ebenfalls enthalten. Kein separater FIX-09-Merge-Commit verifiziert.
- Technisch abgenommen gemäß Nutzerbestätigung. Keine echte Marktstudie, keine fachliche Herstellerverifikation, keine Baseline-Promotion, keine unabhängige visuelle Abnahme, keine Enterprise-Abnahme.
- Phase 1: FIX-01 bis FIX-10 integriert; FIX-11 (Management Summary und Delta) und FIX-12 (Drucklayout) offen. Nächster Schritt: ausschließlich Ursachenanalyse FIX-11.
