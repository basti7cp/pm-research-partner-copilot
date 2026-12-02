# FIX-12 – Excel-Drucklayout

Stand 2026-12-02; Ausgangscommit 08d3168240c07dd240b5fe542f19d325c881a6e5. FIX-11 integriert, alle Tests laut Nutzer bestanden.

## Umsetzung und Grenzen

- Genehmigt: A–J plus Filter und dekorative KROHNE-Farben. Keine zusätzlichen Blätter, fachlichen Status oder LLM-Aufgaben. Writer bleibt ohne Fremdbibliothek. Neu excel_layout.py, Layoutkonfiguration vor Export.
- Matrix A4 bis 140 Breiten-Einheiten, sonst A3, Querformat, eine Seite breit, beliebige Seitenhöhe; dynamische Druckbereiche inklusive Legende; Filter nur A4 bis letzte Unternehmenszeile. Freeze B5, Drucktitel Zeilen 1–4 und A. Details A3/100 %, Kopfzeile wiederholen, Quellen Freeze D2/Spalten A:C, Delta C2/A:D, Prüfstand C2/A:B. Management Summary A4/fit width, Freeze A3, Abschnittspositionen und advisory Umbrüche. Fit-to-page kann manuelle Umbrüche ignorieren; keine feste Seitenzahl.
- Kopf-/Fußzeilen DE/EN, Datum, Blatt, Run-ID bzw. Kurzreferenz/Hash und tatsächlicher Freigabestand, Seitenzahlen. Keine Druckfreigabe behauptet. Filter in Detailblättern erhalten; heterogene Summary nicht global filtern.
- Dekorativ Blau #005CA8 und Grau #788991 aus bereitgestelltem Bild angenähert; Untertitel-Tint #E4E8EA. Keine farbverbindliche CI-Prüfung; Orange/Grün nicht zusätzlich als dekorative Status-Signale verwenden. Alle semantischen Füllfarben unverändert.
- Zeilenhöhe konservativ geschätzt, max 409 pt. W_LAYOUT_OVERFLOW Zelladresse, vollständig gespeicherter Wert bis Excel-Grenze. E_XLSX_CELL_LIMIT >32767 UTF-16-Einheiten: Export verweigern statt kürzen. Quellartefakte unverändert, Fehlermeldung im CLI. Layoutwarnungen in problems.json/quality_report.md und Manifestanzahl; kein fachlicher Statuswechsel. Visuelle Abnahme weiterhin separat mit Workbook-Hash, tatsächliche Drucklesbarkeit nicht automatisiert bestätigt.

## Technische Tests

28 neue Unit-Tests (T01–T34 gruppiert). 7 zusätzliche Preflight-Prüfungen je vier synthetischen Fällen sowie 2 im Real-Baseline-Entwurf = 30 neue Prüfungen. Bestehende Freeze-Pane-Assertions auf neue bewusst definierte Fixierungen aktualisiert, keine fachlichen Regressionen entfernt.

    python -m pip install openpyxl
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix12-preflight

Soll: 407 Unit-Tests, 193 Preflight-Prüfungen. Ist offen, kein eigener Gesamttestlauf. Für Wiederholung neuer Ausgabeordner. In Excel visuell alle tatsächlich erzeugten Blätter prüfen: Druckbereiche, Querformat, Schriftgröße, Legenden, Überschriften auf Folgeseiten, Entwurfsmarkierung, Seitenzahlen, ggf. Umbrüche manuell korrigieren, lange Zellen über vollständige Anzeige/JSON prüfen. Dokumentation der visuellen Prüfung mit SHA256 der geprüften XLSX; keine automatische Änderung des ursprünglichen Manifests.

### Abnahmestand FIX-12 – 2026-12-02

- Nutzer meldet 407 Unit-Tests OK (Screenshot: 407 Tests in 7,268 s) auf Implementierungsstand; initialer Offline-Preflight startete wegen SyntaxError: unterminated string literal in qa/step7/run_preflight.py, Zeile 255, nicht. Ursache: unvollständige eingefügte Prüfzeile und duplizierter Dateischluss.
- Auf ausdrücklichen Auftrag nur Preflight korrigiert: fbac814 (fbac81445e6890f70fd16b2d85cf33ac2b0c0da2), anschließend ddc2634d125f9746c9ca5fd4e8d6e12153f14261; zwei vorgesehene Prüfungen wiederhergestellt, dupliziertes Ende entfernt, erneutes Lesen exakt verifiziert. Keine produktiven Skripte in diesen Korrekturen geändert, keine Testanforderung abgeschwächt. Nutzer meldet 193 Preflight-Prüfungen bestanden auf korrigiertem Branch; erneuter Unit-Testlauf nach reiner Preflight-Korrektur nicht berichtet.
- Implementierungscommit 413ef23862309a55f94263a751b234370d2bd1f7; Nutzer-Merge PR #11 in main de0b640e2b1864d82b935197f5a77f3df7dfdd30, Eltern und Branchvergleich (0 ahead) unabhängig verifiziert. Technische Abnahme gemäß Nutzerbestätigung. Keine eigene Testausführung. Keine visuelle Druckabnahme, CI-Farbfreigabe, Enterprise-Abnahme, reale Herstellerrecherche oder Baseline-Promotion.
- Lessons Learned: vor Veröffentlichung auch separat gestartete Prüfskripte syntaktisch prüfen (py_compile bzw. compileall); nach jeder automatisierten Dateibearbeitung vollständiges Readback einschließlich Dateiende und eindeutiger Prüf-/Einstiegspunkte. Erfolgreiche Unit-Tests garantieren nicht, dass nicht importierte Preflight-Skripte syntaktisch korrekt sind. Layout bleibt abgeleitet, semantische Statusfarben unverändert. Matrixfilter schließen Legenden aus; Summary ohne globalen Filter. Druckeigenschaften sind nicht gleich Drucklesbarkeit. Bei Zellgrenzen explizit scheitern, keine stille Kürzung.
- Phase 1: 12/12 FIXs technisch abgenommen und integriert; abschließende Regression und Integration auf main vor Phase 2 empfohlen, noch nicht durchgeführt. Erwartet 407 Unit-Tests und 193 Preflight-Prüfungen, neuen Ausgabepfad verwenden, getesteten Commit und Ist-Zahlen protokollieren. Erst nach bestandener Gesamtreihe und Freigabe Phase 2 DEV-01 beginnen. Phase 3 fachliche/Enterprise-/visuelle Abnahme weiterhin separat. Keine eigenständigen Merges; Dokumentationsauftrag umfasst nur Entwicklungsrepo und ChatGPT-Library.

## Phase 1 – abschließende Regression und Integration (2026-12-02)

- Nutzer hat neuen Codespace auf main erstellt, openpyxl 3.1.5 installiert und pip aktualisiert. Screenshots zeigen Branch main, Python-Umgebung 3.14.2, fehlerfreie Ausführung von `python -m py_compile qa/step7/run_preflight.py`, 407 Unit-Tests in 7,655 s mit OK sowie 193 bestandene Offline-Preflight-Prüfungen.
- Preflight-Pfad: data/runs/phase1-main-regression-001. Fälle: complete-de, complete-en, independent-review-missing, criterion-pdf-missing, real-baseline-draft. Soll 407/193 vollständig erreicht.
- Remote main vor Dokumentation: 7d758a6438527f431418caef31d4f9b63e7fc8ef (FIX-12-Abnahmedokumentation, Merge PR #11 de0b640). Getesteter Branch durch Screenshots belegt; exakter lokaler HEAD nicht im Screenshot, daher keine behauptete Hashbindung der Testergebnisse. Keine eigene Testausführung/kein Rohlog; Screenshots als Nutzerbeleg.
- Entscheidung: Phase 1 technisch abgeschlossen, 12/12 FIXs integriert und gemeinsam getestet. Freigabe zur Phase 2 durch Nutzer. Keine reale neue Marktrecherche, keine visuelle/CI-Farb-/Enterprise-Endabnahme und keine Baseline-Promotion. Phase 3 bleibt erforderlich. DEV-01 zunächst IST-Analyse ohne produktive Änderungen. Keine eigenständigen Merges oder sonstigen Schreibaktionen außerhalb des konkreten Auftrags.
- Separate Dokumentation: docs/qa/phase1-final-acceptance.md; DEV-01-IST-Analyse: docs/dev/dev-01-current-state.md. ChatGPT-Library parallel pflegen; separates Second-Brain-Repo später gesammelt.
