# FIX-08 – Quellengewichtung

Stand 2026-12-01; Basis ab8f73fa261302eadcf4381ed778e96e402d525b. Schema 1.0, Regelstand 1.1. Ethernet-spezifisches Evidence Gate; keine Herstellerrecherche.

## Sollprüfung

41 neue synthetische Unit-Tests in tests/test_fix08_source_weighting.py. Abdeckung: direkter offizieller Statusanker, explizite Belegfelder und Statuszuordnung, Scope/Authentizität, Roadmap/Planung und Kategorieclaim, offizielle Mitteilung, Zertifikat als technischer Profilbeleg und nicht als alleiniger Statusbeleg, Sekundär-/Kontext-/Snippet-Quellen, keine additive Sicherheit, 94/99/100-Fälle, PDF-Prüfung, ungelöste/aufgelöste/unzugängliche/umklassifizierte Konflikte, nicht passende Auflösungsbelege und Snippet-Konflikte, fremde/fehlende/doppelte Referenzen, unbelegte Felder und konkrete Profile, historische/Event-Teilgruppen, fehlende alte Einzelbewertungen, Kriterien, DE/EN-Export und unveränderte Verifikationsroute.

Ältere synthetische Test-Fixtures werden ausschließlich im Testbereich explizit mit synthetic_review_with_assessments angepasst. Sie führen anschließend die echten produktiven Prüfungen aus; keine fehlenden Referenzen werden repariert. Bereits explizit gesetzte Bewertungen bleiben unverändert. Neue FIX-08-Tests rufen direkt derive_final auf, ohne Fixture-Adapter. Der ältere historische Nicht-Status-Test aus FIX-07 erhält einen separaten aktuellen Status-Anker, damit die historische Lücke weiterhin isoliert getestet wird. Vierzehn bestehende Testdateien und helpers.py angepasst; keine alten Testmethoden entfernt.

Sechs zusätzliche Offline-Preflight-Prüfungen (je drei in complete-de und complete-en): sekundäre Kontext-Evidenz bleibt im Claim dokumentiert und wird nicht entscheidend, effektive Felder bleiben leer, Quellenart und Verwendung im Excel sichtbar. Alle bestehenden Szenarien und 288 offenen Legacy-Coverages bleiben zu prüfen.

Vom Repository-Stamm, im richtigen Branch:
    python -m pip install openpyxl
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix08-preflight

Für Wiederholung neuen Ausgabeordner verwenden. Soll: 270 Unit-Tests (229 Bestand + 41 neu), 120 Offline-Preflight-Prüfungen (114 + 6). Keine Ist-Ergebnisse; technische Abnahme und Merge gesondert dokumentieren.

## Grenzen und Entscheidungen

- Kein numerisches Gewichtungsmodell. Claimbezogene Zulässigkeit plus dokumentierte Einzelprüfungen. status_supported und konkrete approved_profiles ergänzen die geplante Reviewstruktur. Die konservative Zertifikatsregel erlaubt konkrete technische Felder/Profile, nicht den entscheidenden Status-/Eventbeleg; Roadmap ausschließlich ausdrückliche Planung. Offizielle Produktseite, Handbuch oder Mitteilung sind nicht automatisch wahr oder geeignet.
- Context ohne freigegebene Felder ist zulässig, auch als nicht erreichbarer Hinweis; keine Freigabewirkung. Conflict muss mit tatsächlich geprüfter Quelle, expliziter Begründung und gültigen entscheidenden Auflösungsbelegen derselben Entscheidung dokumentiert werden. Tatsächlich freigegebene strittige Felder müssen durch die Auflösungsbelege abgedeckt sein. Snippet-Konflikt nicht ohne tatsächliche Quelle lösen.
- Alle belegpflichtigen Ethernet-Statusclaims benötigen einen offiziellen entscheidenden status-Anchor; no_info und negativer Kategoriescope nach FIX-06/07 unverändert. Profile ohne Einzelbeleg werden zurückgehalten und gemeldet, ohne einen ausreichend belegten Status zu verwerfen. Historie/Ereignisse zusätzlich gemäß FIX-07. Delta-Algorithmus unverändert.
- Review-Audit pro Evidenz und Reviewziel, nicht pro Quelle pauschal. Review-Sicherheit = dokumentiertes Urteil, keine statistische Wahrscheinlichkeit. Keine neuen fachlichen Statuswerte oder Excel-Blätter. Keine Änderung der Baseline-Freigabe/CLI, der Originalbaselines oder des Regelstands. Alte Reviews strukturell lesbar; fehlende neue Einzelbewertungen bei erneuter Ableitung nicht als bestanden behandeln. Alte Artefakte nicht überschreiben.
- Neue Freigabelogik nur Route ethernet; Verifikationsroute behält bisherigen Gate-Algorithmus. Semantische Quellenprüfung und tatsächliche LLM-Befolgung sind nicht durch Python bewiesen; historische Datums- und Suchstrategie in FIX-09. Keine neue Marktprüfung oder Baseline-Promotion.

## Korrekturlauf – 2026-12-01

- Nutzer-Screenshot: Ran 270 tests in 5.662s, FAILED (failures=1), keine Errors. 269 Tests bestanden. Betroffen: test_excel_and_report_show_effective_fields.
- Ursache: Test erwartete Python-Liste [], table_sheet in build_excel.py serialisiert Listen regulär über _value/json.dumps zu Excel-Text '[]'. Kein Hinweis auf falsche fachliche Freigabe aus diesem Fehler.
- Korrektur ausschließlich Test und Prüfprotokoll: JSON-Text der DE/EN-Excelansicht dekodieren und weiterhin leere Liste für Kontext prüfen; positive Kontrolle des Primärbelegs (status, communication_profiles) ergänzt; tatsächliche leere Liste im final.json-Audit separat geprüft. Keine Änderung der Produktionslogik, keine Abschwächung der Prüfbedingungen, keine Änderung der Testanzahl.
- Erneuter vollständiger Testlauf und Preflight ausstehend; Soll 270/120. Bei Wiederholung neuen Ausgabeordner verwenden. Kein Merge vor erfolgreicher Abnahme.

### Abnahmestand FIX-08 – 2026-12-01

- Implementierung b1b20b17ce17c5682af8b1977663f49ec00212db; Testkorrektur e7377f4d8f98870da3b5aeec10cdf86fd692dc3d; Merge PR #8 in main e88ff3b5a0c9a481f433cfbb13296a862e003b72. Merge-Metadaten und Elterncommit verifiziert.
- Erster Testlauf laut Screenshot: 270 Tests in 5.662s, 1 Failure, keine Errors. Excel-Test erwartete Python-Liste statt serialisiertem JSON-Text. Korrektur nur Test und Prüfprotokoll: JSON dekodieren, leere Kontextfreigabe und positive Primärfreigabe prüfen, tatsächliche JSON-Liste separat prüfen. Keine Änderung produktiver Schutzmechanismen.
- Nutzer bestätigt nach Korrektur 270 Unit-Tests OK und 120 passed checks im Offline-Preflight; beide Sollwerte erreicht. Kein eigener Testlauf, kein vollständiges Rohlog oder Screenshot des erfolgreichen Wiederholungslaufs. Merge verifiziert, technische Abnahme gemäß Nutzerrückmeldung bestanden.
- Lessons Learned: Exportformate und Datenmodell getrennt testen; positive und negative Kontrollfälle verwenden. Synthetische Alt-Fixtures ausdrücklich an neue Reviewpflichten anpassen, niemals fehlende produktive Freigaben automatisch erzeugen. Bei Wiederholung neuen Preflight-Ausgabepfad wählen. Automatische Abhängigkeitsinstallation im Codespace auf später verschoben.
- Keine reale Herstellerrecherche, keine Baseline-Promotion und keine fachliche Marktfreigabe. Enterprise-Übertragung und reale LLM-Erprobung weiterhin offen.
- Tagesabschluss 01.12.2026 auf ausdrücklichen Nutzerwunsch: Phase 1, FIX-01 bis FIX-08 technisch integriert; FIX-09 bis FIX-12 offen. Nächster Schritt: Ursachenanalyse FIX-09 – Historische Recherche. Keine Implementierung für FIX-09 begonnen. DEV-01 bis DEV-06 und TEST-01 bis TEST-04 folgen gemäß bestehendem Plan; Erweiterung unbelegt und Codespace-Optimierung separat zurückgestellt.
