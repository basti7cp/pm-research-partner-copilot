# Schritt 05 – Python-Workflow: Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task in the current session. No subagents are authorized by this plan. Steps use checkbox syntax for tracking.

**Goal:** Den bestehenden Python-Workflow in einen nachvollziehbaren JSON-basierten Ethernet-APL-/PoE-/PoDL-Durchlauf mit kontrolliertem Import, Prüfung, Snapshot, Review, konservativem Delta und gültiger Excel-Ausgabe überführen.

**Architecture:** Der Laufauftrag legt Scope und Versionen fest. Recherche, eingefrorener Stand und Reviewentscheidungen bleiben getrennt. Python validiert diese Daten und leitet daraus Endstand, Änderungen und Ausgabe ab; es bescheinigt keine selbst durchgeführte Quellenrecherche.

**Tech Stack:** Python 3.10+, Standardbibliothek für die produktive Pipeline; unittest für Tests. openpyxl nur als unabhängiger Entwicklungs-/Abnahmeleser, nicht als zusätzliche Produktionsabhängigkeit. Keine Datenbank, kein autonomer Hintergrunddienst.

**Spec:** Schritt-04-Zielstruktur-und-Datenvertrag.md, Version 1.0 vom 19.10.2026; bei Umsetzung zusammen mit diesem Plan als docs/data-contract.md versioniert übernehmen.

**Planstand:** 19.10.2026. Dies ist ein ausführbarer Umbauplan, keine bereits implementierte Änderung.

## Global Constraints

- Format UTF-8 JSON; schema_version zunächst 1.0.
- IDs und interne Enumerationen bleiben sprachneutral; Anzeige über Übersetzungen.
- Unbekannte Werte als null; fehlende Recherche nicht als false speichern.
- Listen enthalten echte Einträge, keine durch Semikolon verketteten Quellennamen.
- Status wird aus geprüften Claims abgeleitet, niemals aus Excel-Farben.
- Originalbaseline und korrigierter Stand erhalten unterschiedliche IDs.
- Hashes sind SHA256 über die unveränderten gespeicherten Dateibytes.
- Ein späterer Review ändert nicht den eingefrorenen Kandidaten.
- Zuerst den APL-/PoE-/PoDL-Durchlauf umsetzen. Verifikation ist im Vertrag berücksichtigt und folgt als eigener technischer Ausbau.

Zusätzlich gilt für diese erste Umsetzung:
- Normalisierte Baseline darf offene Claims enthalten; sie darf nicht als approved registriert werden.
- Produktive Verarbeitung liest config/catalog.json als maßgeblichen Katalog. Bestehende YAML-Dateien sind nur Legacy-Referenzen, nicht parallel gepflegte Fachregeln.
- Kein Export überschreibt einen anderen Lauf oder eine frühere Snapshot-Runde.
- Eine finale Veröffentlichung benötigt einen technisch geprüften Export. Ein technisch gültiger Teilstand ist erlaubt und muss sichtbar als Entwurf gekennzeichnet sein.
- Produktive Aufrufe für route_id=verification enden vor Export mit E_ROUTE_NOT_IMPLEMENTED. Der gemeinsame Validator kann die Verifikationsfelder bereits kontrollieren.
- In diesem Plan erfolgen keine Webrecherche, keine Baseline-Gesamtfreigabe und keine Änderung tatsächlicher Unternehmensberechtigungen.

## Review Focus

Fünf zusätzliche Eingabeklassen, die über die einfachen Positivfälle hinaus geprüft werden:
1. Alte Datumsfelder enthalten deutschen Freitext oder mehrere Revisionsdaten: nicht als erfundenes Ereignisdatum importieren; Aufgabe 2.
2. Ein explizit positiver PoDL-Import trifft auf einen gemeinsamen PoE-/PoDL-Kontext: nur die ausdrücklich genannte Technologie wird Kandidat; Aufgabe 2.
3. Nach Freeze ändert sich nur die JSON-Formatierung: Hashabweichung muss Reviews ungültig machen; Aufgabe 3.
4. Zwei gleichzeitige Reviewentscheidungen widersprechen sich, ohne supersedes-Verbindung: keine zufällige Auswahl; Aufgabe 4.
5. Aus Excel-Zelltexten stammen XML-Steuerzeichen, Sonderzeichen oder sehr lange URLs: normgerechte Behandlung ohne stillen Datenverlust; Aufgabe 6.

---

## 1. Ausgangsbefund und Umfang

Untersucht wurde die bereits vorliegende lokale Reviewkopie von market-research-agent. Sie ist kein Git-Checkout. Beim späteren Umsetzen den tatsächlichen Repository-Stand lesen und Unterschiede dokumentieren, bevor Änderungen angewendet werden.

Am 19.10.2026 erneut ausgeführt:
- Vier bestehende unittest-Tests: bestanden.
- compare([], [row], project) mit change_date_evidence=1999-01-01: fälschlich Neu.
- compare([row], [], project): fälschlich Entfernt / abgekündigt.
- XLSX-Export mit anschließendem openpyxl-Leseversuch: TypeError wegen alignmentId.

Diese Beobachtungen sind Ausgangsbefunde, keine durch diesen Plan bereits behobenen Fehler. Die bestehenden Tests prüfen den XLSX-Export mit dem eigenen Leser und erkennen dadurch die Interoperabilitätsstörung nicht.

Die Umsetzung wird in sechs prüfbare Arbeitspakete geteilt:
1. Vertrag, Katalog und Scope.
2. Originalerhaltender Legacy-Import.
3. Snapshot und sichere Wiederaufnahme.
4. Reviewableitung und technische Validierung.
5. Konservativer Vergleich.
6. Excel-Ausgabe und integrierter kleiner End-to-End-Durchlauf.

## 2. Datei- und Verantwortungsplan

Alle Pfade ab hier relativ zum echten Repository.

| Datei | Änderung / Verantwortung |
|---|---|
| docs/data-contract.md | freigegebenen Schritt-4-Vertrag übernehmen |
| config/catalog.json | zwölf Unternehmens-IDs, acht Kategorien, vier Technologien, Status und Anzeigeübersetzungen |
| config/baselines.json | Originale und normalisierte Stände mit Hash, Stichtag und Freigabestatus |
| scripts/contracts.py | Typ-/Enum-/Referenz-/Scope-Validierung, keine Recherche und keine Ausgabe |
| scripts/storage.py | atomare JSON-Dateien, Hashes und Pfadauflösung |
| scripts/import_legacy.py | neue originalerhaltende Importlogik für die bekannte Baseline 01 und Legacy-CSV |
| scripts/snapshots.py | Freeze, Receipt und Hashprüfung |
| scripts/review_state.py | gültige Entscheidungen ermitteln und Endstand ableiten |
| scripts/compare_matrices.py | bestehende Vergleichslogik auf strukturierte freigegebene Endstände umstellen |
| scripts/quality_report.py | technische Befunde, Coverage, Reviewart und offene Claims; keine erfundene Quellenfreigabe |
| scripts/build_excel.py | Endstand und Coverage in Excel-Ansichten umsetzen |
| scripts/xlsx_writer.py | XML-/Stil-/Blattnamenfehler gezielt beheben |
| scripts/run_pipeline.py | explizite CLI-Unterbefehle, keine Ausführung beim bloßen Import |
| scripts/import_existing_matrix.py | alter Einstieg als ausdrücklichen Legacy-Modus kennzeichnen; kein unbemerkter Originalüberschreibpfad |
| scripts/common.py | bestehende CSV-Hilfen für Legacy beibehalten; fachliche Schlüssel nicht länger aus Status-Freitext ableiten |
| tests/helpers.py | in den folgenden Tests wiederverwendete gültige Pakete erzeugen |
| tests/test_contracts.py | Vertrag, Vollständigkeit und Referenzen |
| tests/test_import_legacy.py | Importtreue, Datierung und getrennte Technologien |
| tests/test_snapshots.py | Freeze, Hash und Schreibschutz |
| tests/test_review_state.py | Freigabekette, Kriterien und Konflikte |
| tests/test_compare_v2.py | Markt-/Datenänderung, Grenzen und Teilstände |
| tests/test_excel_v2.py | Zellen, Farben, Quellen-IDs und XML-Kompatibilität |
| tests/test_pipeline_v2.py | vollständiger kleiner Lauf und Wiederaufnahme |
| docs/workflow.md, README.md | echte Befehle, Abbruchbedingungen und offener Implementierungsumfang |

Keine parallele neue Businesslogik neben einer weiter produktiv genutzten alten Pipeline. Der alte Standardaufruf wird nach dem Umbau mit einer verständlichen Meldung auf die neue CLI verwiesen, statt unbeabsichtigt alte CSVs freizugeben.

## 3. Gemeinsame Schnittstellen und Fehlercodes

Die folgenden Schnittstellen gelten zwischen den Aufgaben. dictionary-Typen sind JSON-kompatible Python-dicts; datumsartige Werte bleiben im JSON Strings.

In scripts/contracts.py:
- Problem(code: str, path: str, message: str), als frozen dataclass.
- load_catalog(path: Path) -> dict
- expected_keys(run: dict, catalog: dict) -> set[tuple[str, str, str]]
- validate_contract(run: dict, research: dict, catalog: dict) -> list[Problem]

In scripts/storage.py:
- read_json(path: Path) -> dict
- write_json_atomic(path: Path, value: dict, *, overwrite: bool = False) -> None
- sha256_file(path: Path) -> str

In scripts/import_legacy.py:
- import_legacy_csv(path: Path, run: dict, catalog: dict) -> tuple[dict, dict]
- import_baseline01_xlsx(path: Path, run: dict, catalog: dict) -> tuple[dict, dict]
Rückgabe jeweils (research, import_report). Kein final.json und keine Reviews beim Import.

In scripts/snapshots.py:
- freeze_round(run_dir: Path, research: dict, *, round_id: str) -> dict
- verify_round(run_dir: Path, *, round_id: str) -> list[Problem]

In scripts/review_state.py:
- validate_reviews(run: dict, snapshot: dict, receipt: dict, reviews: dict, catalog: dict) -> list[Problem]
- derive_final(run: dict, snapshot: dict, reviews: dict, catalog: dict) -> tuple[dict, list[Problem]]

In scripts/compare_matrices.py:
- compare_final(old: dict, new: dict, run: dict) -> tuple[list[dict], list[Problem]]

In scripts/quality_report.py:
- render_quality(run: dict, final: dict | None, problems: list[Problem]) -> str

In scripts/build_excel.py:
- build_report_sheets(run: dict, final: dict, changes: list[dict], catalog: dict) -> list[dict]
Die bisherige write_xlsx(path, sheets)-Schnittstelle bleibt erhalten.

Fehlercode-Konvention:
E_* = sperrender Daten-/Referenz-/Integritätsfehler.
W_* = offener fachlicher Stand oder eingeschränkte Aussage.
Ein fehlender Recherchebeleg ist nicht automatisch ein kaputtes JSON-Dokument.

Mindestens erforderlich:
E_SCHEMA, E_ENUM, E_SCOPE_MISSING, E_SCOPE_DUPLICATE, E_REF,
E_ORIGINAL_HASH, E_ROUND_EXISTS, E_SNAPSHOT_HASH, E_REVIEW_CONFLICT,
E_REVIEW_TARGET, E_ROUTE_NOT_IMPLEMENTED, E_OUTPUT_EXISTS, E_XML_CHAR,
W_COVERAGE_OPEN, W_HISTORICAL_OPEN, W_LEGACY_AMBIGUOUS.

## Aufgabe 1 – Vertrag, Katalog und Scope

**Files:** create scripts/contracts.py, scripts/storage.py, config/catalog.json, config/baselines.json, tests/helpers.py, tests/test_contracts.py; create docs/data-contract.md.

**Consumes:** Schritt-4-Vertrag.
**Produces:** Problem, load_catalog, expected_keys, validate_contract sowie die Storage-Hilfen.

- [ ] **1.1 Tests schreiben.** tests/helpers.py stellt run_fixture(company_ids=None, principle_ids=None, technology_ids=None) -> dict und empty_research(run, catalog) -> dict bereit. Standard ist der volle Ethernet-Scope; leere Recherche enthält alle erwarteten Coverage-Zeilen mit null-Status und die übrigen fünf Listen als leere Listen. tests/test_contracts.py verwendet unittest.

Verbindliche Assertions:
```python
self.assertEqual(288, len(expected_keys(run_fixture(), catalog)))
run = run_fixture(["krohne", "abb"], ["coriolis", "pressure"], ["ethernet_apl"])
self.assertEqual(4, len(expected_keys(run, catalog)))
self.assertEqual([], validate_contract(run, empty_research(run, catalog), catalog))
```

Zusätzliche Tests:
- test_missing_and_duplicate_coverage: Entfernen einer Coverage-Zeile liefert E_SCOPE_MISSING; zweimal dieselbe ID bzw. Kombination liefert E_SCOPE_DUPLICATE.
- test_unknown_reference: evidence mit nicht existierender source_id liefert E_REF.
- test_null_is_not_false: unbearbeitete Prüffelder bleiben null; false und null werden nicht normalisiert.
- test_date_order: current_as_of vor baseline_as_of liefert E_SCHEMA.
- test_canonical_ids: PoE/PoDL als zusammengesetzte technology_id liefert E_ENUM.
- test_atomic_create_does_not_overwrite: zweiter Schreibversuch ohne overwrite=True scheitert; Datei unverändert.

- [ ] **1.2 Tests ausführen:** python -m unittest discover -s tests -p test_contracts.py -v. Neue Schnittstellen fehlen bzw. Prüfungen schlagen fehl.
- [ ] **1.3 Implementieren:** explizite Python-Prüfungen für die Pflichtfelder und Enumerationen aus Schritt 4; keine Wortsuche zur fachlichen Einstufung. Eindeutige IDs, alle Fremdschlüssel, Snapshot- und Reviewfelder sowie Verifikations-Zusatzfelder prüfen. Datumsprüfung über datetime, Dateihash über hashlib. Temporäre Datei im Zielverzeichnis schreiben und über atomaren Replace übernehmen; bei unzulässigem Überschreiben abbrechen. config/baselines.json registriert Original 01 mit Stichtag 2026-06-29 und Original 02 mit Stichtag 2026-07-06 als legacy_unreviewed; Pfade und Hashes tatsächlich prüfen. Keine normalized_path erfinden, bevor der Import sie erzeugt.
- [ ] **1.4 Dieselben Tests erneut ausführen:** alle bestanden. Unbearbeitete, aber strukturell vollständige Recherche ist gültig und fachlich offen.
- [ ] **1.5 Commit:** feat: add versioned research contract and scope validation.

## Aufgabe 2 – Originalerhaltender Legacy-Import

**Files:** create scripts/import_legacy.py, tests/test_import_legacy.py; modify scripts/import_existing_matrix.py; create importbezogene Fixtures unter tests/fixtures/.

**Consumes:** Aufgabe 1; bestehender read_workbook(path) aus scripts/xlsx_reader.py.
**Produces:** beide Importfunktionen sowie Importbericht ohne automatische Freigabe.

- [ ] **2.1 Tests schreiben.** Aus kleinen Original-Zeilenfixtures:
  - test_podl_not_both: technology „PoE / PoDL“, status „PoDL“, Produkt DELOS S02 erzeugt genau einen podl-Kandidaten und keinen poe-Kandidaten.
  - test_combined_no_info_is_unreviewed: gemeinsame „keine Infos“-Altzeile lässt die beiden Coverage-Status null und Research-State not_started; Originalinhalt im Bericht.
  - test_profile_preserved: „PROFINET / Modbus TCP over Ethernet-APL“ wird als ursprüngliche Information erhalten, nicht durch das Technologiefeld ersetzt und nicht als geprüfte Doppelunterstützung freigegeben.
  - test_no_baseline_from_delta: wenige Delta-Zeilen erzeugen keine angeblich vollständige alte Matrix; das Run-Datum bleibt maßgeblich, kein hardcodiertes 2026-06-03.
  - test_german_date_note: „2022/2026 Produktunterlagen; Abruf 29.06.2026“ liefert publication_date=null und den gesamten Wortlaut in date_note; kein event_date.
  - test_mapping_failure_visible: unbekannte Kategorie erzeugt W_LEGACY_AMBIGUOUS oder einen Mappingfehler im Importbericht; kein stilles Verwerfen.
  - test_product_list_not_invented: ungeklärte Sammelliste als abgegrenzter Legacy-Kandidat mit Lücke erhalten; keine Kompatibilität hinzuerfinden.
  - test_original_bytes_unchanged: Hash vor/nach Import gleich.
- [ ] **2.2 Ausführen:** python -m unittest discover -s tests -p test_import_legacy.py -v. Erwartet zunächst fehlende Importfunktion/fehlgeschlagene Assertions.
- [ ] **2.3 Implementieren:** Headeralias-Mapping für die tatsächlich beobachteten Baseline-01-Spalten. Scope vollständig aus run erzeugen. Positive historische Anzeigen nur als Kandidaten übernehmen. Quellen und Kriterien nicht aus fehlenden Angaben konstruieren. Report enthält jede Ursprungszeile, mapping_state, erzeugte IDs, nicht abbildbare Felder als legacy_payload und Warnungen.
- [ ] **2.4 Reale Baseline 01 als Integration prüfen:** unveränderter SHA256 5f48a30ae7054de9c32e379d98edc71762b067fd0def2ce53184acd3bb6bc349; 288 Coverage-Kombinationen für den vollen Netzwerkscope; alle 192 Quellen-Datenzeilen als verarbeitet oder begründet nicht zugeordnet im Importbericht. Keine finale Freigabe; keine fiktive alte Matrix. Die Registrierung verwendet den Stichtag 29.06.2026.
- [ ] **2.5 Tests erneut ausführen und Commit:** feat: import legacy evidence without implicit approval.

Die 192 Quellen-Datenzeilen der Originaldatei bestehen aus 96 APL- und 96 gemeinsamen Sekundärmatrix-Zeilen. Daraus entstehen nicht automatisch 192 oder 288 fachlich geprüfte Claims.

## Aufgabe 3 – Snapshot, Hashbindung und Wiederaufnahme

**Files:** create scripts/snapshots.py, tests/test_snapshots.py; ergänzen Storage-Hilfen nur bei Bedarf.

**Consumes:** Aufgaben 1–2.
**Produces:** freeze_round, verify_round.

- [ ] **3.1 Tests schreiben:**
  - test_freeze_preserves_before: nach Freeze verändertes research verändert Snapshotbytes nicht.
  - test_existing_round_refused: dieselbe round_id ein zweites Mal liefert E_ROUND_EXISTS, keine Überschreibung.
  - test_whitespace_change_invalidates: nachträgliche Leerzeichenänderung im Snapshot liefert E_SNAPSHOT_HASH.
  - test_receipt_contains_run_hash: Receipt enthält Hash des unveränderten run.json und Snapshothash.
  - test_resume_same_run: Wiederaufnahme derselben round_id liest denselben Stand, keine neue erfundene Runde.
  - test_changed_source_requires_new_round: neuer Quelleneintrag in Arbeitsdaten ändert keinen alten Snapshot und wird ohne neue Runde nicht reviewbar.
- [ ] **3.2 Ausführen:** python -m unittest discover -s tests -p test_snapshots.py -v; zunächst fehlschlagend.
- [ ] **3.3 Implementieren:** Snapshotdatei und Receipt mit round_id, run_id, created_at, research_sha256 und run_sha256. Receipt erst nach erfolgreichem Snapshot schreiben. Existiert nach Fehler nur ein Teil, keine automatische Nutzung; Diagnose und kontrollierte Wiederherstellung. Hash vor jedem Review-/Exportlauf prüfen.
- [ ] **3.4 Tests erneut ausführen und Commit:** feat: bind reviews to immutable research rounds.

## Aufgabe 4 – Reviewableitung und ehrlicher Qualitätsbericht

**Files:** create scripts/review_state.py, tests/test_review_state.py; modify scripts/quality_report.py.

**Consumes:** Aufgaben 1 und 3.
**Produces:** validate_reviews, derive_final, render_quality.

- [ ] **4.1 Fixture definieren:** approved_case(technology_id="ethernet_apl") -> tuple[dict, dict, dict] in tests/helpers.py liefert run, snapshot und Reviews für eine Firma/eine Kategorie. Die zugehörige Evidenz ist ausdrücklich synthetische Testinformation, keine reale Marktquelle. Alle erforderlichen Checks sind wahr, Confidence=95 und Snapshotbindung gültig.
- [ ] **4.2 Tests schreiben:**
  - test_complete_chain_available: vollständig bestätigter Kandidat -> available; 95 ist zulässig.
  - test_confidence_alone_insufficient: 99 mit direct/source check=null -> keine approved-Verfügbarkeit.
  - test_negated_apl_not_token_approved: Evidenz enthält „kein Ethernet-APL“, Review ist offen bzw. technology_or_function_explicit=false; derive_final liefert kein available.
  - test_unreviewed_keeps_null: fehlende Entscheidung -> null, W_COVERAGE_OPEN; kein no_info.
  - test_searched_and_rejected_candidate_no_info: abgeschlossene passende Suche plus begründeter Review -> no_info; Kandidat bleibt im Vorher-Snapshot.
  - test_negative_requires_category_scope: Ausschluss nur eines Produkts -> kein not_available für die Kategorie.
  - test_criterion_rejected_claim_preserved: abgelehntes Lizenzkriterium wird null; erfüllter Funktionsclaim bleibt available.
  - test_two_active_decisions_conflict: widersprüchliche Entscheidungen ohne supersedes -> E_REVIEW_CONFLICT.
  - test_supersedes_and_target_validation: ersetzende Entscheidung muss Ziel und früheren Entscheidungsstand referenzieren; Zyklen/Dangling-IDs -> E_REVIEW_TARGET.
  - test_historical_gap_visible: heutiger positiver Claim bleibt verfügbar, historischer Prüfstatus offen und W_HISTORICAL_OPEN.
  - test_review_kind_honest: self darf independent_required nicht erfüllen.
  - test_pdf_visual_requirement: PDF-Hauptbeleg mit not_done verhindert fachliche Freigabe.
- [ ] **4.3 Ausführen:** python -m unittest discover -s tests -p test_review_state.py -v; zunächst fehlgeschlagen.
- [ ] **4.4 Implementieren:** Endstand enthält cells mit coverage_id, final_status, approved_candidate_ids, approved_profiles, criteria und historical_state. Oben coverage_complete, technical_validation und content_release. Reviews validieren Bindung und Prüfpflichten; Ableitung erfolgt nur aus tatsächlich dokumentierten Entscheidungen. Ein technischer Validator rekonstruiert nicht selbst die fachliche Wahrheit.
- [ ] **4.5 Qualitätsbericht ändern:** klare Abschnitte zu technischer Prüfung, Bearbeitungsabdeckung, Reviewart und offenen Claims. Alte automatisch erzeugte „Chairman Approval“- und Advisor-Behauptungen entfernen. Nur ausgeführte Prüfschritte benennen.
- [ ] **4.6 Tests erneut ausführen und Commit:** feat: derive reviewed state without fabricated approval.

## Aufgabe 5 – Vergleich mit echter Datums- und Abdeckungslogik

**Files:** modify scripts/compare_matrices.py; create tests/test_compare_v2.py.

**Consumes:** derive_final-Ergebnis aus Aufgabe 4; baseline_as_of/current_as_of aus run.
**Produces:** compare_final, strukturierte Änderungen mit getrenntem change_cause und market_change.

- [ ] **5.1 Tests schreiben.** Zeitfenster im Test: 2026-06-29 bis 2026-10-19.
  - test_1999_not_new: Ereignis 1999-01-01 -> nicht new.
  - test_baseline_boundary_excluded: Ereignis 2026-06-29 -> nicht new.
  - test_current_boundary_included: explizite neue Verfügbarkeit am 2026-10-19 mit belastbarer Vergleichsbasis -> new.
  - test_future_excluded: 2026-10-20 -> nicht new.
  - test_missing_new_cell_not_removed: fehlender Schlüssel erzeugt E_SCOPE_MISSING, niemals removed.
  - test_out_of_scope_not_discontinued: eingeschränkter Scope -> scope_change, keine Markt-Abkündigung.
  - test_unknown_old_not_new: alter Status null und heutiger positiver Claim ohne eingeführtes Ereignis -> unclear bzw. source_change; keine erfundene Neuheit.
  - test_old_source_found_now: historischer offizieller Beleg erst jetzt gefunden -> baseline_correction oder source_change, market_change=no.
  - test_retrieval_language_order_not_delta: nur Abrufdatum, Anzeigeübersetzung oder Quellenreihenfolge geändert -> unchanged.
  - test_new_url_source_change: gleicher fachlicher Claim, aber neue Quelle -> source_change, market_change=no.
  - test_explicit_discontinuation: bestätigter produktspezifischer Lifecycle-Nachweis erzeugt Produktstatusänderung; Kategorie nur dann removed, wenn deren verfügbarer Umfang tatsächlich vollständig wegfällt.
  - test_partial_time_interval: Jahresangabe ohne vollständig ins Fenster passendes belegtes Intervall -> nicht new.
- [ ] **5.2 Ausführen:** python -m unittest discover -s tests -p test_compare_v2.py -v; zunächst fehlschlagend.
- [ ] **5.3 Implementieren:** Vergleich über stabile Coverage-/Kandidaten-IDs und kanonische fachliche Werte. Unzulässige Datumsangaben nicht als boolesches Feld behandeln. Baselinekorrekturvergleich getrennt vom Marktvergleich speichern. unchanged bleibt intern; veröffentlichte Änderungen enthalten es nicht.
- [ ] **5.4 Tests erneut ausführen und Commit:** fix: compare market changes using dated evidence and coverage.

## Aufgabe 6 – Gültige Excel-Ausgabe und durchgängige CLI

**Files:** modify scripts/build_excel.py, scripts/xlsx_writer.py, scripts/run_pipeline.py, README.md; create tests/test_excel_v2.py, tests/test_pipeline_v2.py, docs/workflow.md.

**Consumes:** sämtliche bisherigen Schnittstellen.
**Produces:** reproduzierbare Berichte und CLI mit explizitem run-dir/round-id.

### 6a – Excel

- [ ] **6.1 Tests schreiben:**
  - test_apl_text_and_color_separate: verfügbare APL-Zelle zeigt PROFINET, nicht „verfügbar“; grüne Stilzuordnung separat.
  - test_poe_podl_both_not_overwritten: getrennt freigegebene Claims -> Anzeige PoE + PoDL.
  - test_unreviewed_draft_visible: Teilstand zeigt „nicht geprüft“ und Entwurfskennzeichnung, nicht endgültiges „keine Infos“.
  - test_sheet_names_valid: insbesondere PoE-PoDL Matrix ohne Slash; Namen maximal 31 Zeichen.
  - test_independent_open: openpyxl.load_workbook öffnet erzeugte Datei ohne Fehler; Test wird bei fehlendem openpyxl ausdrücklich als nicht ausführbar protokolliert, niemals als bestanden.
  - test_status_style_matches_fill: APL verfügbar grün, geplant gelb; PoDL eigene Sekundärfarbe; Stilnummern zeigen auf richtige Fills.
  - test_filters_freeze_and_source_ids: Filter, fixierte Kopfzeilen und Beleg-/Kandidaten-IDs vorhanden.
  - test_xml_chars: &, <, > und Umlaute bleiben erhalten; unzulässiges XML-Zeichen U+0001 erzeugt E_XML_CHAR mit Zelladresse statt defektem Export.
- [ ] **6.2 Ausführen:** python -m unittest discover -s tests -p test_excel_v2.py -v; bestehende XLSX-Fehler und neue Erwartungen müssen zunächst fehlschlagen.
- [ ] **6.3 Implementieren:** alignmentId entfernen, Style-/Fill-Zuordnung korrigieren, Blattnamen vor Export validieren. XML-Sonderzeichen maskieren; illegale Zeichen melden. Tabellenwerte aus Endstand, nicht aus Status-Freitext oder fehlenden Lookup-Defaults erzeugen.
- [ ] **6.4 Standardblätter:** Ethernet-APL Matrix; PoE-PoDL Matrix; Quellenverzeichnis; Delta- und Change-Log; Management Summary; Prüfstand. Letzteres dokumentiert Coverage und Review. Bei Teilscopes nur angeforderte Technologieansichten erzeugen.
- [ ] **6.5 Alle Ausgabeblätter visuell prüfen:** kleiner End-to-End-Beispielumfang, lange Quellenbezeichnung, umgebrochene Header, Legenden und Filter. Eine einmalige Testdatei erzeugen, kein fertiges Marktrechercheergebnis vortäuschen.

### 6b – CLI und Testlauf

Neue, nach Umsetzung gültige Aufrufe:

```bash
python scripts/run_pipeline.py init --run data/runs/demo-ethernet-001/run.json
python scripts/run_pipeline.py import-legacy --run-dir data/runs/demo-ethernet-001 --input data/baselines/original/ausgangsmatrix-01.xlsx --format baseline01
python scripts/run_pipeline.py freeze --run-dir data/runs/demo-ethernet-001 --round round-001
python scripts/run_pipeline.py validate --run-dir data/runs/demo-ethernet-001 --round round-001
python scripts/run_pipeline.py build --run-dir data/runs/demo-ethernet-001 --round round-001 --allow-partial
python -m unittest discover -s tests -v
```

Dies sind Zielbefehle. Sie funktionieren vor der Implementierung noch nicht.

- init validiert vorhandenen Auftrag, registrierte Baseline und Katalog; legt Arbeitsdaten nur an, wenn der Lauf noch nicht existiert. Wiederholter identischer Aufruf bestätigt den vorhandenen Lauf; abweichende Auftragbytes blockieren die Wiederverwendung.
- import-legacy verlangt Originalhash-Abgleich und weigert sich, bereits vorhandene Recherche still zu überschreiben.
- freeze schreibt Snapshot und Receipt.
- validate prüft Vertrag, Snapshot, Reviews und technische Konsistenz; fehlende Fachprüfung kann Warnung/Teilstand sein, ungültige Referenzen sind Fehler.
- build schreibt in output/round-001/. Vorhandene Ausgabe wird nicht überschrieben. Für erneuten Build nach einer Korrektur eine neue Runde erzeugen. Bereits vorhandene identische Build-Artefakte dürfen nur nach erfolgreicher Manifestprüfung als vorhanden gemeldet werden.
- build ohne allow-partial erfordert vollständigen fachlich freigegebenen Lauf.
- allow-partial erlaubt offene Claims, aber keine Schema-, Referenz- oder Hashfehler.
- Fehlerstatus: 0 für erfolgreiche explizit erlaubte Operation; 1 für technische Fehler; 2 für fachlich unvollständigen Lauf ohne allow-partial.
- Die Reviewdatei wird nicht von der Pipeline fachlich ausgefüllt; sie muss zuvor durch den dokumentierten Prüfvorgang erzeugt werden.
- Fehlt die Reviewdatei vollständig, ist ausschließlich ein Entwurfs-Build mit allow-partial zulässig. Im Manifest steht review_hash=null und review_state=not_started; keine Revieweridentität und keine bestandenen Checks erfinden. Eine vorhandene, aber ungültige Reviewdatei ist ein technischer Fehler und darf nicht wie eine fehlende Datei ignoriert werden.

- [ ] **6.6 End-to-End-Tests schreiben:** synthetischer Scope zwei Hersteller × zwei Kategorien × drei Technologien = zwölf Schlüssel. Ein Claim komplett freigegeben, mindestens einer offen, PoE/PoDL getrennt; letzterer Teilstand verhindert den finalen Build. Entwurfs-Build erfolgreich und kenntlich. Nach separatem vollständigem synthetischem Review neuer Runde finaler Build erfolgreich. Zweiter Lauf mit veränderten Snapshotbytes blockiert. Import von run_pipeline als Modul darf keinen Unterprozess starten.
- [ ] **6.7 Implementieren:** CLI in main() mit argparse-Unterbefehlen; explizite Pfade an alle Funktionen durchreichen. Keine implizite Verwendung von config/project.yaml als neue Auftragquelle. Ausgabe umfasst final.json, comparison.json, changes.json, quality_report.md, offene Coverage und market_intelligence.xlsx.
- [ ] **6.8 Exportmanifest:** Hashes von Auftrag, Snapshot, Review, Katalog, Regelversion und Ausgaben; Paketversion/Commitkennung und Erzeugungszeit. final.json enthält claimbasierte Ergebnisse. comparison.json enthält auch unchanged; changes.json filtert es aus.
- [ ] **6.9 Testlauf ausführen:** python -m unittest discover -s tests -v. Anschließend unabhängig XLSX öffnen und visuell prüfen; nicht ausgeführte Abnahmen offen benennen.
- [ ] **6.10 Commit:** feat: export reviewed research runs with honest release status.

## 4. Rückwärtskompatibilität und Rückweg

- Vor Arbeit tatsächliches Repository lesen, Änderungen isolieren und den Ausgangscommit dokumentieren.
- Bestehende Originaldaten und alte Outputs bleiben erhalten.
- Die alten Tests werden nicht nur gelöscht, um ein grünes Ergebnis zu erhalten. Fachliche Erwartungen werden angepasst und durch die hier genannten Gegenproben ergänzt.
- Alter Import darf neue JSON-Daten nicht überschreiben. Alte YAML-Konfiguration und CSV bleiben als Legacy gekennzeichnet, solange ihre Migration noch nicht vollständig nachgewiesen ist.
- Kein neuer finaler Lauf ersetzt automatisch eine registrierte Baseline. Baseline-Promotion benötigt eine dokumentierte Freigabe und eine neue baseline_id.
- Rückweg: Änderungssatz zurücknehmen und ursprünglichen Code/Originale weiter nutzen; neue Datenversionen nicht durch alte Parser lesen lassen.
- Der tatsächlich getestete Stand muss eindeutig zu Commit bzw. Patchhash und Fixture-Daten passen.

## 5. Abgrenzung zur späteren Verifikationspipeline

Die gemeinsame Vertragsebene kennt Verifikationsfelder und Kriterien-IDs. Dieser erste Pipelineausbau erzeugt noch keine produktive Verifikationsarbeitsmappe.

Späterer eigener Plan:
- Ausgangsmatrix 02 originalerhaltend importieren;
- getrennte Vorher-/Nachher-Matrix und Kriterien;
- produkt-/modusbezogene Kriterienableitung;
- Nachweis aktiver Durchführung und dokumentierten Ergebnisses;
- eigene Baseline 06.07.2026.

Ein E_ROUTE_NOT_IMPLEMENTED ist ehrlicher als ein scheinbar erfolgreicher Ethernet-Export für Verifikation.

## 6. Abnahme und Übergabe

| Ergebnis | Wann erfüllt? |
|---|---|
| Datenvertrag umgesetzt | Katalog, Typen, Referenzen und vollständiger tatsächlicher Scope validiert |
| Import belastbar | Originalhash unverändert; jede Zeile im Mappingbericht; keine erfundene Freigabe |
| Review nachvollziehbar | Snapshotbindung und konkrete Prüfentscheidungen erhalten |
| Delta konservativ | 1999, fehlende Zeile, Scopewechsel und Abrufdatum erzeugen keine falschen Marktneuheiten |
| Excel interoperabel | unabhängiger Leser öffnet die Datei; Anzeige und Formate visuell geprüft |
| Kleiner Lauf vollständig | synthetischer End-to-End-Test einschließlich Teilstand und späterem finalem Stand |
| Enterprise bereit | erst nach praktischem Test tatsächlicher Werkzeuge, Berechtigungen und Dateiladung |
| Fachliche Marktbaseline freigegeben | bleibt eigener Prozess; nicht durch diesen Softwareplan erfüllt |

Die sechs Aufgaben führen zu einem überprüfbaren technischen Arbeitsstand. Offene Marktbelege aus Schritt 3 werden nicht als Voraussetzung für technische synthetische Tests erfunden.

## 7. Selbstprüfung des Plans

Abdeckung:
- Schritt-4-Vertrag und Katalog: Aufgabe 1.
- Legacy-Herkunft, Datenverlust und Datumsunsicherheit: Aufgabe 2.
- Einfrieren und Wiederaufnahme: Aufgabe 3.
- Quellen-/Kriterienfreigabe und fehlende Unabhängigkeit: Aufgabe 4.
- Markt-/Datenänderung und Intervallgrenzen: Aufgabe 5.
- Ausgabe, Plattformunabhängigkeit der Daten und technische Endabnahme: Aufgabe 6.
- Copilot-Instructions, Routing-Master und Agentenprofil bleiben Schritt 6 der Gesamtplanung.
- Vollständiger Marktupdate-Lauf und produktive Verifikation bleiben spätere Arbeitspakete.

Alle neuen Funktionsnamen sind in den Schnittstellen definiert. Fehlende reale Quellen werden durch synthetische, deutlich gekennzeichnete Testfixtures ersetzt, nicht als Fakten gespeichert.

**Ausführungspräferenz:** direkte Bearbeitung in derselben Sitzung, aufgabenweise, ohne zusätzliche Agenten. Das entspricht der theoretischen Vorarbeit und vermeidet zusätzliche Orchestrierung. Vor produktiver Codeausführung den geschriebenen Plan durchsehen; bisher wurden nur bestehende Tests und isolierte Gegenproben ausgeführt.

**Status am Ende dieses Dokuments:** Schritt 5 ist vorbereitet, aber die Python-Umstellung ist noch nicht umgesetzt.

