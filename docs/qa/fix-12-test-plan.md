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
