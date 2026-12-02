# Lessons Learned – lokaler Vorbereitungsstand

Herkunft: freigegebene Regeln und lokale Implementierungsschritte 1–5, Stand 2026-10-19. Keine vollständige Migration des früheren Second Brain; keine neue Herstellerrecherche.

- „Nicht bearbeitet“ und „keine Infos“ dürfen nicht zusammenfallen. Coverage-IDs und dokumentierte Suchwege erhalten.
- APL- und Protokollbeleg trennen; Profile nur mit eigener Evidenz freigeben. PoE und PoDL getrennt nachweisen.
- Eine neue Fundstelle beweist keine Marktneuheit. Aktueller Abruf belegt keinen historischen Stichtag.
- Fehlende neue Zeile ist kein Abkündigungsereignis. Originale und Korrekturvergleich erhalten.
- Kandidaten mit Beleglücken bleiben Kandidaten. Prozentangaben und vorhandene Linkfelder ersetzen keine Quellenprüfung.
- Reviews an exakte Snapshotbytes binden. Auftrag und referenzierte Anweisungen nach Initialisierung nicht umschreiben; bei geändertem Regelstand neuen Lauf beginnen.
- Excel muss unabhängig gelesen und visuell geprüft werden. Die frühere minimale Testsuite allein erkannte einen Kompatibilitätsfehler nicht. Technischer Build-Erfolg ist keine fachliche Freigabe.
- Namen mehrerer Prüferrollen in derselben Sitzung erzeugen keine unabhängigen Prüfer. Tatsächliche Reviewherkunft dokumentieren.
- Vorhandene alte Outputs, Legacy-Master und das breite Sprachplan-Zielbild bilden keinen automatisch aktiven Regelstand.

## FIX-01 – Kategorieplanung (Regelstand 1.1)

- Offizielle Planungen auf Ebene einer Messkategorie sind keine verfügbaren Gerätemodelle. Der frühere gemeinsame Produktidentitätscheck widersprach dem zulässigen Kategoriescope des Ethernet-Masters.
- `scope_kind: category` erlaubt ausschließlich Ethernet-Planungsclaims ab Regelstand 1.1; kein erfundenes Modell, keine freigegebenen Profile, keine Produktintegration oder Produktkriterien. Produktclaims behalten sämtliche bisherigen Checks.
- Status-Anchor, offizielle abgerufene Quelle, passende Kategorie, Planchecks, PDF-Sichtprüfung (falls erforderlich), Gegenprobe, Widerspruchsauflösung und Sicherheitsgrenze bleiben verbindlich. Ein älterer Roadmapbeleg allein beweist weder aktuelle Umsetzung noch einen Einführungstermin.
- Synthetische Regressionen in `tests/test_fix01_category_planning.py`; bisherige Snapshots und Ausgangsmatrizen unverändert. Geänderter Regelstand erfordert neuen Lauf mit aktuellen Instruktionshashes; alte Läufe zur Reproduktion am ursprünglichen Commit ausführen. Keine fachliche Marktfreigabe durch Softwaretests.

### Abnahme 2026-12-01

- FIX-01 technisch abgeschlossen; 117/117 Unit-Tests (97 Bestand, 20 neue Regressionen) und 103/103 Offline-Preflight-Prüfungen im Codespace bestanden. Nachweis und Grenzen: `docs/qa/fix-01-acceptance.md`.
- Testumgebung: fehlendes `openpyxl` verhindert die unabhängige Excel-Leseprüfung; Abhängigkeit im selben Python-Interpreter installieren und abgebrochenen Preflight mit neuem Ausgabepfad wiederholen. Kein fachlicher Fehler.
- Windows-Kompatibilität aus früherer Enterprise-Erprobung: temporäre CSV-Testdaten explizit mit UTF-8 schreiben; kein stiller Encoding-Fallback im Importer. Der Enterprise-Fix ist separat zu synchronisieren.
- Fix-Commit `e0383302d98c1c7a592483492577ebc838981a4e`, Merge in main über PR #1 (`8988983025ee341a30f568f1103ca0c77c9e3c4f`) verifiziert. Kein neuer Marktcheck und keine Baseline-Promotion.
- Entwicklungsentscheidung: zuerst bekannte Fehler einzeln korrigieren (FIX), dann Python/LLM-Auftragssteuerung und Restriktionen ausbauen (DEV), erst danach weitere reale Recherchetests (TEST). Technische Regressionen nach jedem Fix bleiben Pflicht. Second-Brain-Gesamtsynchronisierung am Ende; zwischenzeitliche Dokumentation im Repository.

## FIX-02 – Suchstrategie (Prompt-Revision 2026-12-01)

- Full-Scope-Test: fehlerhafte Domainoperatoren, überbreite Sammelabfragen mit mehreren Technologien und zu großzügige Zuordnung zu Coverage-IDs. Strukturell gültige Search-Records sind noch keine fachlich geeigneten Suchwege.
- Verbindliche drei Stufen im Ethernet-Master § 3.1: quellenoffene Discovery, gezielte Category Search, Product-/Plan-Verifikation. Herstellerquellen haben Evidenzvorrang; Sekundärquellen bleiben Discovery-Hinweise. Keine starre Suchquote; geeignete Quellen dürfen wiederverwendet werden.
- Tatsächliche Query/Pfad, Filter, Resultate und passende Coverage-IDs erfassen; fehlerhafte Versuche nicht überschreiben. Review prüft Suchscope und Eignung, nicht nur Existenz der Search-ID.
- Technischer Regelstand 1.1 bleibt wegen der bestehenden exakten Versionsprüfung für FIX-01 erhalten; neue Prompt-Revision über Instruktionshashes und Git-Commit nachvollziehen. Neue verbindliche Instruktionen gelten für neue Läufe. Keine Schema-/Codeänderung, keine Veränderung der Verifikationsroute oder Matrixstatus.
- Automatische Suchsyntaxprüfung und Auftragssteuerung bleiben DEV-Arbeit; Abschlusslogik und fehlgeschlagene Suchversuche werden gesondert in FIX-03/04 behandelt. Kein neuer Marktcheck.
- Prüfszenarien und noch ausstehende technische Abnahme: `docs/qa/fix-02-test-plan.md`.

## FIX-03 – Vorzeitiger Rechercheabschluss (2026-12-01)

- Teilstand des Enterprise Full-Scope-Tests: 16/288 vollständig bearbeitet, 272 offen laut damaliger Auswertung. Reguläre Build-Sperre funktionierte; Entwurfs-Build und rein technische Validierung erlaubten weiterhin Exit 0. Konkreter Sitzungsabbruch nicht vollständig rekonstruierbar.
- Optionaler `validate --require-complete` nutzt bestehende coverage_complete-Logik: 0 vollständig, 1 technischer Fehler, 2 unvollständig. Alte validate- und build-Verträge unverändert.
- Prüfbericht unterscheidet COMPLETE/INCOMPLETE/BLOCKED anhand der geprüften Runde, zählt offene und vollständige Zellen, listet dokumentierte Arbeitszustände/Blocker und weitere Kriterien-/Reviewpolicy-Lücken. Python verifiziert keine externen Blocker.
- Verbindliche Fortsetzung bearbeitbarer Aufgaben; zulässige Unterbrechung konkret begründen, Entwürfe weiterhin möglich. Keine erzwungene Endlosschleife, kein automatisches Orchestrieren in FIX-03.
- FIX-04/06/09 und DEV-02/03/04/05 bleiben getrennt. Datenvertrag, Matrixstatus und technische Regelversion 1.1 bleiben strukturell unverändert. Neue Instruktionshashes für neue Läufe.
- Prüfplan: `docs/qa/fix-03-test-plan.md`. Keine neue Herstellerrecherche.

### Abnahmestand FIX-03 – 2026-12-01

- Nutzer meldet erfolgreichen Offline-Preflight; Merge in main über PR #3 (db6618df3d5965163e21338cd5c2e7ee8f0f0ee8) verifiziert.
- 131 Unit-Tests und 103 Preflight-Prüfungen sind Sollwerte. Kein separater Unit-Testnachweis oder Preflight-Rohlog vorgelegt; keine eigene erneute Testausführung. Details: `docs/qa/fix-03-test-plan.md`.
- FIX-03 integriert; verbleibenden Testnachweis nachtragen. Fortsetzung mit FIX-04. Keine neue Recherche und keine fachliche Marktfreigabe.

## FIX-04 – Fehlgeschlagene Suchversuche (2026-12-01)

- Ursache: all() verlangte jeden Suchversuch als nicht fehlgeschlagen, auch bei fachlich geeigneter Alternativsuche. Bloßes any() würde offene Lücken verdecken.
- Lösung: optionales failure_reason, snapshotgebundene search_failure_resolutions pro Coverage-/Fehlversuchspaar, gültige nicht fehlgeschlagene Alternative-IDs und Begründung. Policy und übrige Freigabegates unverändert. Fehlversuch bleibt erhalten; Rückverweise werden technisch geprüft. Alte konsistente Datensätze ohne Zusatzfelder bleiben gültig.
- Suchbedingung: gültige Zuordnung, mindestens ein nicht fehlgeschlagener Suchweg, alle betroffenen Fehlversuche je Coverage aufgelöst. Offene Suchfehler und Auflösungszahlen im Prüfbericht; FIX-03 nutzt weiterhin coverage_complete. Python prüft Struktur, nicht fachliche Gleichwertigkeit.
- Regelstand 1.1/Schema 1.0 bleiben unverändert, Verifikationsroute nutzt gemeinsame technische Logik, keine neue Fachregel oder Exportfunktion. Keine echte Recherche, keine automatische Wiederholung (DEV). Alte Artefakte unverändert; zur Reproduktion ursprünglichen Commit verwenden.
- Technische Prüfungen und Grenzen: docs/qa/fix-04-test-plan.md.

### Abnahmestand FIX-04 – 2026-12-01

- Implementierungscommit: 002f6555f7f0100822c6bcc7e757fc326aab6230.
- Merge in main über PR #4 (d3bd75a26a93dccb49210e9de9ebb4c6b3cce6b6) anhand Merge-Metadaten und Elterncommit verifiziert.
- Offline-Preflight laut Nutzer erfolgreich; 103 Prüfungen sind der Sollwert, kein Rohlog oder gesonderter Ist-Zähler vorgelegt.
- 154 Unit-Tests (131 Bestand + 23 neu) sind der Sollwert; gesonderter Ist-Nachweis nicht vorgelegt. Keine eigene erneute Testausführung. FIX-04 integriert, technische Vollabnahme erst mit gesondertem Unit-Testnachweis dokumentierbar.
- Keine neue Marktprüfung oder Baseline-Promotion. Tatsächliche LLM-Befolgung, Enterprise-Übertragung und dortige Prüfung ausstehend. Nächster Arbeitsschritt: FIX-05 – Delta-Logik (Unklar ≠ Unverändert).

## FIX-05 – Delta-Logik: Unklar ist nicht unverändert (2026-12-01)

- Ursache: compare_final klassifizierte null → null als unchanged; changes.json und Excel filterten diese Unsicherheit aus. Unit-Test und Offline-Preflight erwarteten fälschlich das Ausblenden ungeprüfter Vergleiche. Bestehende grüne Tests bewiesen nur die falsche Sollanforderung.
- Lösung: gemeinsame Vorprüfung auf final_status und explizites complete=true je Zelle; null oder unvollständiger Stand auf einer Seite => unclear/unresolved/unknown. Gleichstand bei zwei vollständig geprüften no_info bedeutet ausschließlich gleichen Kenntnisstand (unchanged/unresolved/unknown). Bekannter Status → no_info bleibt unklar.
- Alle unclear-Vergleiche sichtbar in comparison.json, changes.json, Excel; W_DELTA_UNCLEAR im Build-Prüfbericht. Vorhandene Exportfilter und Formatierung unverändert. Nicht vergleichbare Zellen blockieren nicht zusätzlich das aktuelle Completion Gate.
- Regression: falsche Testerwartung berichtigt; reale ungeprüfte Legacy-Baseline im Offline-Preflight muss 288 unclear-Deltas und keine erfundenen Marktveränderungen erzeugen. Separate JSON-/Excel-Prüfungen. Keine neue Herstellerrecherche.
- Baseline-Gate, Scope-Änderungen, Ereignisgrenzen, fachliche Statusableitung, Schema 1.0 und technischer Regelstand 1.1 bleiben unverändert. Alte Artefakte am Originalcommit reproduzieren. Neue Instruktionshashes für neue Läufe.
- Offene Folgeprüfungen: FIX-06 Statusdarstellung, FIX-09 historische Beleglogik, FIX-11 Übersicht/Filter bei vielen unclear-Deltas, gesonderter Vergleich stabiler fachlicher Identitäten statt laufabhängiger Quellen-/Kriterien-IDs sowie offene Kriterienwerte. Keine Vorwegnahme dieser Aufgaben.
- Prüfplan: docs/qa/fix-05-test-plan.md.

### Abnahmestand FIX-05 – 2026-12-01

- Implementierungscommit: 2dd99ae75c1814e4148955047f02593bec819d34.
- Merge PR #5 in main: 0cdd740954f537f721885321cdf40d97bec40fc3; Merge-Metadaten und Elterncommit verifiziert.
- Nutzer-Screenshot des Codespaces auf fix/FIX-05-delta-logic: Ran 172 tests in 5.501s; OK. Offline-Preflight: passed_checks=105; complete-de, complete-en, independent-review-missing, criterion-pdf-missing, real-baseline-draft. Beide Sollwerte erreicht. Nutzer bestätigt erfolgreichen Lauf und Merge.
- Technische Regression und Offline-Preflight bestanden. Kein eigenes erneutes Ausführen, kein vollständiges Rohlog und kein lokaler Commit-Hash im Screenshot. Die kumulative Suite umfasst auch FIX-03/04; deren frühere separate Testläufe sind damit nicht rückwirkend nachgewiesen.
- Fachliche LLM-Befolgung, Enterprise-Übertragung und reale Recherchequalität bleiben ausstehend. Kein neuer Marktcheck und keine Baseline-Promotion. Nächster Arbeitsschritt: FIX-06 – Offene Statuswerte.

## FIX-06 – Offene Statuswerte (2026-12-01)

- Ursache: Arbeitsmetadaten fehlten in abgeleiteten Zellen; pauschales nicht geprüft und unmarkierte positive Teilstände verdeckten Recherche-/Reviewlücken. no_info konnte vor der Blockerprüfung vergeben werden.
- Lösung: complete und final_status getrennt von abgeleitetem work_state und dokumentierten Snapshotzuständen. no_info/not_available nur bei vollständiger Coverage; gültige available/planned-Claims bleiben im Teilstand. claim_status erhält den geprüften Einzelclaim in products, auch bei zurückgehaltenem Negativstatus.
- Excel: neutrale offene Zustände, positive Teilstände mit Hinweis, benannte offene PoE/PoDL-Gegentechnologie, erweiterter Prüfstand, Alt-/Neu-Text. Alte fehlende Arbeitsdaten bleiben unbekannt. Keine neuen Fachstatus/Farben/Blätter; APL-Profilanzeige bis FIX-10.
- Completion Gate nutzt dieselbe abgeleitete Arbeitsdiagnose; FIX-04 und FIX-05 bleiben maßgeblich. Offene Kriterien und Historie weiterhin separat. Keine Änderung der Baseline-Freigabe/CLI oder der Vergleichsregeln.
- Schema 1.0/Regelstand 1.1 unverändert; additive Ergebnisfelder; nichtleerer Text für Blocker erforderlich. Keine neue Recherche, keine Baseline-Promotion, keine rückwirkende Änderung alter Artefakte. Unbelegt bleibt spätere Idee.
- Prüfplan: docs/qa/fix-06-test-plan.md.

### Abnahmestand FIX-06 – 2026-12-01

- Implementierungscommit: 924b955ce2d031ebc6bf61701385d0b96d111ca0.
- Merge PR #6 in main: 2d798bd49461b4135af240d5867cb0f67ffabb6e; Merge-Metadaten und Elterncommit verifiziert.
- Nutzer meldet 108 passed checks im Offline-Preflight und bestätigt alle 197 Unit-Tests als OK. Sollwerte laut Nutzerrückmeldung erreicht; kein eigener erneuter Testlauf, kein Rohlog oder Screenshot für diesen Lauf.
- Technische Abnahme gemäß Nutzerrückmeldung bestanden; keine fachliche Marktfreigabe. Enterprise-Übertragung und tatsächliche LLM-Befolgung in Phase 3 bleiben ausstehend.
- Künftige Optimierung: automatische Python-Abhängigkeitsinstallation im Codespace (requirements.txt und Dev Container); vom Nutzer ausdrücklich auf später verschoben, nicht Teil der laufenden FIX-/DEV-/TEST-Planung.
- Nächster Arbeitsschritt: FIX-07 – Historische Sammelclaims.

## FIX-07 – Historische Sammelclaims (2026-12-01)

- Ursache: historische Prüfung nur als Coverage-Sammelstatus; pauschales baseline_supported und irgendein altes Dokument genügten; Ereignisse wurden gesammelt und der erste Treffer auf Coverage angewandt. claim_status fehlte im Geschäftsvergleich.
- Lösung: explizite historische und Ereignis-Reviewteilmengen je Kandidat, genaue Scope-Abgrenzung und separate historische Produktfelder; alte fehlende Metadaten bleiben offen. Historische Restaufgaben mit Candidate-ID; aktuelle Belegfreigabe bleibt getrennt.
- Produktvergleich über stabile product_scope_id/scope_kind/mode. Keine Zuordnung per laufabhängiger Candidate-ID oder automatische Trennzeichen-Aufspaltung. Mehrdeutige Identität bleibt unklar. product_changes erhält alle bestätigten Einzelereignisse, nicht nur den ersten Treffer; zusätzliche Produkteinführung ist Coverage changed, nicht erstmals verfügbar. Fehlende Zeile ist keine Abkündigung.
- Produktbezogener Ethernet-Negativclaim ausdrücklich negative_scope=product mit direktem offiziellen Statusanker und allen gemeinsamen Checks; keine negative Kategorieaggregation. Bestehende Kategorie-Negativanforderungen bleiben bestehen. FIX-05/06 weiterhin maßgeblich; kein neues Completion Gate.
- Excel-Quellenverzeichnis, Prüfstand, Change-Log erweitert; keine neuen Sheets/Fachstatus. Schema 1.0/Regelstand 1.1 bleiben strukturell kompatibel. Alte Artefakte nicht verändern; neue Instruktionshashes für neue Läufe. Historische Datums-/Quellenbewertung vertieft in FIX-08/09; keine neue Marktprüfung oder Baseline-Promotion.
- Prüfplan: docs/qa/fix-07-test-plan.md.

### Abnahmestand FIX-07 – 2026-12-01

- Implementierung 46268d0d735d8820110c012708e07f578b4e5163; Korrekturcommit 2f62846b16ca9c8da376a449fb7179892e6c79fe; Merge PR #7 in main ebd877d3c97913b294622c0637a7407005db8e26. Merge-Metadaten und Elterncommit verifiziert.
- Erster Testlauf: 229 Tests, 1 Failure und 11 Errors; sichtbare Importfehler wegen fehlendem openpyxl, historische FIX-01-Fixture nicht aktualisiert. Korrektur ausschließlich synthetische Fixture (explizite historische Freigabe und zusätzliche Assertions), keine Abschwächung produktiver Checks. Installation und git pull.
- Erneuter Nutzer-Screenshot: Ran 229 tests in 5.504s, OK. Erster erneuter Preflight-Abbruch: FileExistsError, da data/runs/fix07-preflight bereits existierte; unveränderte Schutzfunktion gegen Überschreiben. Neuer Ausgabepfad fix07-preflight-002 empfohlen. Nutzer meldet anschließend 114 passed checks. Sollwerte erreicht; kein eigener erneuter Testlauf, kein vollständiges Rohlog/Commit-Hash im Screenshot, kein Screenshot des erfolgreichen Preflights.
- Lessons Learned: vor Wiederholung stets neuen Ausgabepfad wählen; bei verschärften Reviewpflichten auch alte synthetische Fixtures prüfen; Abhängigkeiten installieren. Automatische Installation bleibt auf später verschoben.
- Technische Abnahme gemäß Nutzerbelegen bestanden. Keine neue Herstellerrecherche, keine Baseline-Promotion, keine fachliche Marktfreigabe. Enterprise-Übertragung und reale LLM-Erprobung bleiben ausstehend. Nächster Arbeitsschritt FIX-08 – Quellengewichtung.

## FIX-08 – Quellengewichtung (2026-12-01)

- Ursache: binäre offizielle Quellenprüfung, nicht immer expliziter Status-Anker, all(evidence_ready) blockiert Kontext, pauschale Profile und nicht ausreichend begründete Widerspruchsauflösungen.
- Lösung: Ethernet-spezifisches Evidence Gate in scripts/source_weighting.py; explizite Einzelevidenzverwendung, tatsächliche Freigabefelder und Profile, geeignete Quellenart, exakter Status-Anker, dokumentierte Konfliktauflösung. Kein additives Punktesystem, confidence bleibt Reviewerurteil. Zertifikate für technische Details, nicht als entscheidender Status-/Eventbeleg; Roadmap nur für Planung. Kontext kann bei gültigem Primärnachweis erhalten bleiben, ohne Freigabewirkung.
- Historische und Event-Teilgruppen aus FIX-07 benötigen gültige entscheidende Feldbelege; Delta-Logik unverändert. Verifikationsroute behält vorherige Freigaberegeln. Offene Profile getrennt vom belegten Status; keine neuen Fachstatus/Sheets.
- Evidence-Review-Audit in final.json, detaillierte Quellentabelle je Evidenz/Entscheidung, Prüfbericht mit Diagnose. Keine automatische Quellenauthentizitäts- oder Inhaltsprüfung. Alte fehlende Bewertungen bleiben bei erneuter Ableitung offen; alte Artefakte nicht verändern.
- Alte synthetische Fixtures werden explizit im Testbereich adaptiert; keine Produktionsfunktion zur automatischen Erfindung von Reviewchecks. Neue FIX-08-Tests verwenden direkt die produktiven Gates.
- Prüfplan: docs/qa/fix-08-test-plan.md. Keine neue Herstellerrecherche, keine Baseline-Promotion, historische Datumsprüfung weiterhin FIX-09.

### Abnahmestand FIX-08 – 2026-12-01

- Implementierung b1b20b17ce17c5682af8b1977663f49ec00212db; Testkorrektur e7377f4d8f98870da3b5aeec10cdf86fd692dc3d; Merge PR #8 in main e88ff3b5a0c9a481f433cfbb13296a862e003b72. Merge-Metadaten und Elterncommit verifiziert.
- Erster Testlauf laut Screenshot: 270 Tests in 5.662s, 1 Failure, keine Errors. Excel-Test erwartete Python-Liste statt serialisiertem JSON-Text. Korrektur nur Test und Prüfprotokoll: JSON dekodieren, leere Kontextfreigabe und positive Primärfreigabe prüfen, tatsächliche JSON-Liste separat prüfen. Keine Änderung produktiver Schutzmechanismen.
- Nutzer bestätigt nach Korrektur 270 Unit-Tests OK und 120 passed checks im Offline-Preflight; beide Sollwerte erreicht. Kein eigener Testlauf, kein vollständiges Rohlog oder Screenshot des erfolgreichen Wiederholungslaufs. Merge verifiziert, technische Abnahme gemäß Nutzerrückmeldung bestanden.
- Lessons Learned: Exportformate und Datenmodell getrennt testen; positive und negative Kontrollfälle verwenden. Synthetische Alt-Fixtures ausdrücklich an neue Reviewpflichten anpassen, niemals fehlende produktive Freigaben automatisch erzeugen. Bei Wiederholung neuen Preflight-Ausgabepfad wählen. Automatische Abhängigkeitsinstallation im Codespace auf später verschoben.
- Keine reale Herstellerrecherche, keine Baseline-Promotion und keine fachliche Marktfreigabe. Enterprise-Übertragung und reale LLM-Erprobung weiterhin offen.
- Tagesabschluss 01.12.2026 auf ausdrücklichen Nutzerwunsch: Phase 1, FIX-01 bis FIX-08 technisch integriert; FIX-09 bis FIX-12 offen. Nächster Schritt: Ursachenanalyse FIX-09 – Historische Recherche. Keine Implementierung für FIX-09 begonnen. DEV-01 bis DEV-06 und TEST-01 bis TEST-04 folgen gemäß bestehendem Plan; Erweiterung unbelegt und Codespace-Optimierung separat zurückgestellt.

## FIX-09 – Historische Recherche (2026-12-02)

- Ursachen: Datumsfallback vermischt Dokument- und Claimzeit, fehlende unabhängige historische Statusfreigabe, fehlende Zeitintervall-/Stichtagsprüfung und historische Arbeitsdiagnose. Preflight erzeugte Altstand mit aktuellem Stichtag.
- Lösung: temporal_validation.py, eigenständige snapshotgebundene historische Kandidatenreviews, explizite zeitliche Methoden, aktuelle Gültigkeitsprüfung ohne Ausschluss alter gültiger Belege. Suchzwecke, historischer Arbeitszustand und Restaufgaben separat; FIX-04/05/06/07/08 bleiben maßgeblich. Ereignisse nur tatsächliche bestätigte Vorkommnisse, exakte/Intervall-Datierung, keine erfundenen Tage. Stichtagsgebundene normalisierte Baselines; Legacy nur mit hashgebundenem Run-/Manifestnachweis. Entwurf der Baseline-Rekonstruktion bei Same-Cutoff-Audit, keine Promotion. Excel/JSON/Prüfbericht erweitert.
- Alte synthetische Fixtures zeitlich präzisiert, keine echten Reviewaussagen erzeugt. Verifikationsroute fachlich unverändert, Regelstand 1.1/Schema 1.0. Keine reale Recherche und keine Baseline-Freigabe. Semantische Prüfung und Enterprise-Erprobung bleiben Phase 3. Prüfplan: docs/qa/fix-09-test-plan.md.


### Abnahmestand FIX-09 – 2026-12-02

- Nutzer meldet 313 Unit-Tests OK und 129 Offline-Preflight-Prüfungen bestanden; Sollwerte erreicht. Nutzer bestätigt Merge in main. Connector zeigt weiterhin 5064d167 und FIX-09-Implementierungscommit 972858cb als einen Commit voraus; PR 9 nicht abrufbar. Merge daher nicht unabhängig bestätigt, kein eigener erneuter Merge. Keine reale Recherche.
- GitHub-Berechtigung auf Allow read actions geändert und verifiziert; Schreibaktionen erfordern Genehmigung. Nutzer führt Merges selbst aus.
- Wissenspflege ausdrücklich im Entwicklungsrepo pm-research-partner-copilot und der ChatGPT-Library; separates Second-Brain-Repo später gesammelt.

## FIX-10 – Matrixdarstellung (2026-12-02)

- Korrigierte Ursachenanalyse: Profilanzeige statt available ist beabsichtigte Präsentation und kein nachgewiesener Bewertungs-/Delta-Fehler. Fachstatus und Profile bleiben in JSON getrennt. Externe Excel-/LLM-Auswertung kann aggregierte Profile oder Farben missinterpretieren.
- Nutzer genehmigt Variante C und alle acht Lösungsansätze: Hauptmatrix mit Profilanzeige beibehalten, Prüfstand auf 17 Spalten erweitern, produktbezogene Profile und Evidenzreferenzen aus final.json, PoE/PoDL-Einzelstatus, technologiespezifische Legenden, isolierte Darstellungsfunktionen, DE/EN, JSON-Excel-Abgleich. Keine neuen Blätter/Status, keine Änderung der fachlichen Gates/Delta-Logik.
- Base 972858cb (FIX-09) wegen widersprüchlichem main-Lesestand; keine main-Schreibaktion. Prüfplan docs/qa/fix-10-test-plan.md. Ist-Tests und Merge separat dokumentieren.

### Abnahmestand FIX-10 – 2026-12-02

- Implementierungscommit 15de4e5ec17e5ac6927d106334f647e144d433fa, Nutzer-Merge PR #9 fe1c182bf758702742011abfb6ba61eae61b29f7 (Eltern und Tree verifiziert, Branch 0 ahead). FIX-09 über den Implementierungscommit 972858cb in der Abstammung enthalten; eigener FIX-09-Merge nicht verifiziert.
- Nutzer bestätigt 340 Unit-Tests OK und 144 Offline-Preflight-Prüfungen bestanden, Soll erreicht. 27 neue Unit-Tests und 15 zusätzliche Preflight-Prüfungen. Kein eigener Testlauf oder unabhängiges Rohlog. Prüfplan docs/qa/fix-10-test-plan.md.
- Lessons Learned: vor Darstellungsänderungen Datenfluss und tatsächliche Konsumenten prüfen; eine bewusst abgeleitete Profilanzeige ist kein Fehler der Fachlogik. Variante C bewahrt den Informationswert; Prüfstand 17 Spalten mit einer Zeile pro Coverage, separate Fachstatus/Profile, produktspezifische Zuordnung und effektive Evidenz, sprachspezifische Legenden. Keine Statusableitung aus Farbe, keine Rückführung von Excel, keine Änderung der fachlichen Gates. PoE/PoDL-Aggregation kompakt lassen und Einzelstatus separat erhalten; Reihenfolge unabhängig von Scope-Reihenfolge kanonisch. Historische Detailspalten erhalten. Bei umfangreichen Produktzuordnungen und visueller Lesbarkeit bleibt FIX-12 relevant.
- Technisch integriert: FIX-01 bis FIX-10 (10/12, 83,3 % nach Anzahl). Keine echte Recherche, keine Baseline-Promotion, keine fachliche oder visuelle Endabnahme. FIX-11 Ursachenanalyse als nächster Auftrag, keine Implementierung ohne neue Zustimmung. FIX-12, DEV-01–06, TEST-01–04 sowie zurückgestellte Ideen bleiben offen.
- Governance: Nutzer verlangt ausdrücklich keine GitHub-Aktion mit Schreibwirkung ohne konkrete Aufforderung; niemals selbst mergen. Die Zustimmung zur Implementierung gilt nur für den bezeichneten FIX. Aktueller Auftrag umfasst Abschlussdokumentation in Entwicklungsrepo und ChatGPT-Library sowie lesende Ursachenanalyse FIX-11, keine FIX-11-Implementierung. Separates Second-Brain-Repo vorerst nicht pflegen.

## FIX-11 – Management Summary und Delta (2026-12-02)

- Ursachen A–K: technische statt managementorientierte Übersicht, fehlende getrennte Kennzahlen und KROHNE-Sicht, Priorisierung/Alt-Neu-/Historien-/Sprachdarstellung, IDs als laufübergreifende Quellen-/Kriterienidentität, fehlende Kriterien-Einheit. Nutzer genehmigt alle elf Lösungsansätze.
- Ethernet-Identitätskorrektur eng begrenzt; FIX-05/07/08/09-Gates unverändert. report_metrics.py für gemeinsame deterministische Kennzahlen, report_metrics.json im Manifest. Management Summary sechs Abschnitte; Change-Log 24 Spalten, lokalisiert, priorisiert, alle unklaren Vergleiche behalten; Alt-/Neuquellen getrennt. Numerische Summary-Werte, keine zusätzlichen Sheets, keine echte Recherche, keine Baseline-Promotion. Verifikation und Drucklayout separat. Prüfplan docs/qa/fix-11-test-plan.md. Ist-Tests/Merge noch offen.

### Abnahmestand FIX-11 – 2026-12-02

- Nutzer meldet sämtliche Unit-Tests OK und sämtliche Offline-Preflight-Prüfungen bestanden; Soll: 379 Unit-Tests und 163 Preflight-Prüfungen (340+39 bzw. 144+19). Exakte Ist-Zahlen wurden nicht erneut genannt; kein eigenes Rohlog oder Testlauf. Technische Abnahme gemäß Nutzerrückmeldung bestanden.
- Implementierungscommit 3c3612d8d4a06497dd8ffdf4e5fd8bf4851fe0ff; Nutzer-Merge PR #10 in main 799f2650d6601572d45dcd770aca00fe693226c0. Eltern, Tree und Branchvergleich (0 ahead) unabhängig verifiziert.
- Lessons Learned: interne IDs nur für Referenzauflösung; stabile Produkt-/Dokumentidentität und Kriterien key/value/unit für laufübergreifende Vergleiche. Bei fehlender eindeutiger Identität unklar statt erfundener Übereinstimmung. Hash nur bei beidseitig vergleichbarem Wert; neu erfasster Hash allein keine Revision. Coverage- und Produktclaims, Scope- und Marktänderungen, Fachstatus und Arbeitsfortschritt getrennt. Alt-/Neuquellen aus jeweiligem Lauf, kein ID-Crosslink. Gemeinsame deterministische Metriken und Manifest-Hash; Excel-Kennzahlen numerisch, DE/EN-Labels lokalisiert. Spaltenbezogene Regressionstests über Header statt Positionsindex. Keine zusätzlichen Sheets oder Fachstatus.
- Management Summary sechs Abschnitte, Change-Log 24 Spalten, report_metrics.py/report_metrics.json. Unklare Deltas erhalten, unveränderte intern. Kein eigener Hersteller-Recherchelauf, keine Baseline-Promotion, keine unabhängige visuelle oder Enterprise-Abnahme. FIX-12 Drucklayout und DEV-/TEST-Phasen offen.
- Phase 1: FIX-01–11 technisch integriert (11/12 = 91,7 % nach Anzahl). Nächster Schritt: nur Ursachenanalyse FIX-12, keine Implementierung ohne ausdrückliche Freigabe. Dokumentation im Entwicklungsrepo und ChatGPT-Library, separates Second-Brain-Repo bleibt unverändert. Nutzer führt Merges selbst aus.

## FIX-12 – Excel-Drucklayout (2026-12-02)

- Nutzer genehmigt alle zehn Ansätze plus Filter und dekorative KROHNE-Farbpalette. Individuelle Druckprofile, dynamische Druckbereiche, wiederholte Titel/Identifikationsspalten, Freeze Panes, Matrixfilter ohne Legende, Summary-Abschnitte, Kopf-/Fußzeilen, Layoutwarnungen. Neue excel_layout.py, Writer bleibt dependency-free. Semantische Farben unverändert; Blau/Grau aus gelieferten Swatches angenähert. Keine neue fachliche Bewertungsregel oder zusätzliche Recherche.
- Layoutwarnung ist kein Fachstatus; Excel-Zellgrenze nicht still umgehen. Print-Properties technisch testbar, Drucklesbarkeit erfordert echte visuelle Abnahme; Fit-to-page und manuelle Umbrüche können kollidieren. Keine automatische Exportfreigabe. Prüfplan docs/qa/fix-12-test-plan.md. Ist-Tests/Merge noch offen.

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
