# Schritt 7 – Vorprüfung der Gesamtinfrastruktur

Datum: 19.10.2026. Ausgangsstand: lokaler Schritt-6-Commit 3e3551ce0ae52292e6d36a698f122b76e7b98491. Prüfung und Korrekturen erfolgten lokal als Selbstprüfung, ohne zusätzliche Agenten und ohne GitHub-Änderung.

## Ergebnis

Die geprüften lokalen Abläufe funktionieren nach drei gezielten Korrekturen. 97 Softwaretests und 103 einzelne Prüfungen eines wiederholbaren Gesamtworkflows bestehen. Excel wurde unabhängig gelesen; zwölf Vorschauen wurden visuell kontrolliert. Dies ist eine technische Vorbereitung für den Enterprise-Test, keine Freigabe realer Marktinformationen und kein Nachweis, dass ein bestimmtes Copilot-Modell die Anweisungen bereits zuverlässig befolgt.

## Gefundene Fehler und Korrekturen

| Befund | Auswirkung vorher | Korrektur und Nachweis |
|---|---|---|
| PDF-Pflicht bei Kriterien war schwächer als bei Produktclaims | Ein Kriterium konnte mit pdf_visual_check=not_applicable freigegeben werden, obwohl die URL eine PDF oder pdf_required=true ausgewiesen hatte. | Gemeinsame Evidenzprüfung; PDF-Pflicht verlangt passed. Zwei vorher fehlschlagende Gegenproben bestehen. Ein vollständiger CLI-Fall bestätigt, dass das betroffene Kriterium offen und die Gesamtfreigabe partial bleibt. |
| Gegenbelege konnten als Unterstützung eines Kriteriums/Profils zählen | supports_fields allein genügte auch bei relationship=contradicts; ungelöste Kriterienwidersprüche blockierten den Kriterienwert nicht. | Unterstützende Evidence muss anchor/support sein. Relevante Kriterienwidersprüche müssen ausdrücklich referenziert und aufgelöst sein. Drei vorher fehlschlagende Gegenproben bestehen; gültige und ausdrücklich aufgelöste Fälle bleiben zulässig. |
| Normalisierte Baseline wurde nicht hinreichend als freigegebener Endstand geprüft | Ein Hash und das Vorhandensein eines cells-Feldes reichten; Entwürfe oder unvollständige Daten konnten scheinbar verbindliche Altwerte liefern. | Registerfreigabe und Endstandsflags, Route, Scope sowie vollständige gültige Zellen prüfen. Sechs vorher fehlschlagende Gegenproben bestehen; eine regulär freigegebene vollständige synthetische Baseline bleibt nutzbar. |

Diese Korrekturen verbessern die Einhaltung der bereits festgelegten Regeln. Sie machen aus eingetragenen Reviewbehauptungen keine automatisch geprüften Quellenwahrheiten. Tatsächlicher Quellenzugriff, inhaltliche Zuordnung und Reviewerherkunft bleiben fachlich zu prüfen.

## Ausgeführte Gesamtfälle

| Fall | Beobachtetes Ergebnis |
|---|---|
| Vollständiger synthetischer Ethernet-Auftrag, Deutsch | 12 Positionen, separate APL/PoE/PoDL-Belege, Statusdarstellung und Kriterienfreigabe; genau ein datiertes synthetisches Neu-Ereignis. |
| Derselbe synthetische Fachstand, Englisch | Identische finale Zell-/Kriteriendaten, übersetzte Ausgabe; keine durch Übersetzung erfundene Änderung. |
| independent_required mit ausschließlich self-Review | Keine finale Zellfreigabe; regulärer Build endet mit Exit 2, erlaubter Teilbuild erzeugt Entwurf. Die Policy wird nicht abgeschwächt. |
| Kriterium mit erforderlicher, aber nicht durchgeführter PDF-Sichtprüfung | Kriterienwert bleibt null und Gesamtstand partial; der vollständige Export ist gesperrt, Teilstand möglich. |
| Echte Originalbaseline 01 ohne neue Quellenrecherche | Originalbytes erhalten, 288 Positionen offen, keine erfundenen Marktänderungen, Excel als Entwurf. Das ist keine erledigte Marktprüfung. |
| Wiederaufnahme und neue Runde | Neue Runde erfolgreich gebaut; erster Snapshot und erste Excel-Datei bleiben bytegleich. Erneutes Schreiben in dieselbe Outputrunde wird blockiert. |

Die synthetischen Quellen liegen unter example.invalid. Als retrieved/approved gespeicherte Testwerte sind bewusste Prüfeingaben und keine tatsächlichen Herstellerabrufe oder menschlichen Freigaben. Die realen Originaldateien wurden nicht fachlich hochgestuft.

## Technische und visuelle Prüfung

- 97 Tests mit `python -m unittest discover -s tests -v`, einschließlich 16 zusätzlicher Regressionen und erhaltener positiver Fälle.
- 103 Prüfschritte mit `qa/step7/run_preflight.py`; Einzelprotokoll unter `docs/qa/step7-workflow-checks.json`.
- Python-Dateien unter scripts, tests und qa kompilieren ohne Fehler.
- Vier synthetische Workbooks unabhängig mit openpyxl gelesen; Outputhashes gegen die jeweiligen Manifeste geprüft. Der reale Baseline-Entwurf wurde zusätzlich gerendert; Originalhash im Prüflauf kontrolliert.
- Zwölf Vorschauen: alle sechs deutschen Blätter, drei englische Ansichten, Matrix und Summary beim fehlenden unabhängigen Review sowie die volle Kopf-/Spaltenbreite der echten Baseline-Matrix. Titel, Farben, Zellwerte, Quellen-/Evidenzbezug, Delta und sichtbare Prüfstände kontrolliert.
- Die Vorschauprüfung betrifft diese Ansichten, nicht jede Zelle der großen Originalmatrix oder einen Excel-Drucklauf. Keine Microsoft-Excel-/LibreOffice-Ausführung im Zielgerät behauptet.
- Renderprotokoll enthält Dateihashes und geprüfte Bereiche. Die ursprünglichen Exportmanifeste bleiben unverändert; externe Prüfung wird separat dokumentiert.

## Bewusste Grenzen

| Thema | Tatsächlicher Stand |
|---|---|
| Copilot-Routing | Anweisungen und Register vorhanden; Reaktion auf natürlichsprachliche Aufträge im Tenant noch ungeprüft. Die 103 Checks sind keine 103 Copilot-Antworten. |
| Übergeordnete Systemregeln | Projektinterne Konvention; ersetzt keine Plattform-/Unternehmenshierarchie und erzwingt kein automatisches Laden verlinkter Inhalte. |
| Modelle und Werkzeuge | Modell-/Providerwechsel, Web-/PDF-/Terminalzugriff und Unternehmensberechtigungen müssen in der konkreten Oberfläche geprüft werden. |
| Baseline 01/02 | Historische Originale erhalten, keine vollständige fachliche Freigabe. Die technischen Korrekturen verändern ihre Marktinhalte nicht. |
| Teilweise normalisierte Ausgangsstände | V1 akzeptiert für endgültige Altfakten ausschließlich einen vollständig freigegebenen normalisierten Stand. Teilweise normalisierte Vergleichsmatrizen werden zurückgewiesen; Original-Audits können mit unbekannten Altwerten als Entwurf fortgesetzt werden. |
| Verifikation | Fachmaster und Strukturvalidierung vorhanden; produktiver Baseline-02-Import und Excel-Exporter fehlen. |
| Second Brain | Vollständige Übernahme weiterhin offen; Wissensindex benennt Herkunft und Lücken. |
| Unabhängigkeit | Abschließende Code-/Dokumentenprüfung ist Selbstprüfung. Ein anderer Dateileser ist eine unabhängige technische Kontrolle, kein unabhängiger fachlicher Reviewer. |

## Wiederholung und nächster Schritt

Anleitung: `qa/step7/README.md`. Ein neuer Zielordner ist erforderlich; bestehende Laufartefakte nicht überschreiben. Vollständiger Code und Korrekturpatch auf Schritt 6 gehören zur Übergabe. Zwischenzeitliche Repository-Änderungen vor Integration abgleichen.

Schritt 8 beginnt, sobald Enterprise-Zugang verfügbar ist. `docs/step8-enterprise-test.md` führt durch Fähigkeitsprobe, kleinen realen Auftrag und beobachtetes Routing. Vorher kann die Kollegin das lokale Paket prüfen; eine abschließende Enterprise-Freigabe ist hier noch nicht erfolgt.
