# Bedienung des strukturierten Workflows

## 1. Laufauftrag erzeugen

Beispiel für einen vollständigen originalerhaltenden Baseline-Audit. Der Code wird aus dem Repository-Stamm ausgeführt und erzeugt keine Marktfreigabe:

```python
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
from storage import read_json, write_json_atomic, sha256_file
from datetime import datetime, timezone
catalog = Path("config/catalog.json")
c = read_json(catalog)
base = read_json(Path("config/baselines.json"))["baselines"][0]
run = {
    "schema_version": "1.0", "run_id": "baseline01-audit",
    "route_id": "ethernet", "run_kind": "baseline_audit",
    "baseline_id": base["baseline_id"], "baseline_as_of": base["as_of"],
    "current_as_of": "2026-10-19", "language": "de",
    "scope": {"company_ids": list(c["companies"]),
              "principle_ids": list(c["principles"]),
              "technology_ids": ["ethernet_apl", "poe", "podl"]},
    "baseline_sha256": base["original_sha256"], "rule_version": read_json(Path("prompts/routing.json"))["rule_version"],
    "catalog_ref": {"path": str(catalog), "sha256": sha256_file(catalog)},
    "instruction_refs": [],
    "execution_context": {"surface": "local-python", "model": None},
    "review_policy": "self_allowed",
    "created_at": datetime.now(timezone.utc).isoformat()
}
write_json_atomic(Path("data/runs/baseline01-audit/run.json"), run)
```

Abrufdatum für einen tatsächlichen neuen Auftrag bewusst anpassen. Leere instruction_refs sind für diesen isolierten technischen Import zulässig; eine spätere Copilot-Recherche muss ihre tatsächlich gelesenen aktiven Anweisungen referenzieren. catalog_ref bindet die tatsächliche Katalogdatei an den Auftrag.

## 2. Initialisieren und importieren

Befehle stehen im README. Der Import erhält historische Originalzeilen in import_report.json. Eine gemeinsame PoE-/PoDL-Altzeile erzeugt ohne expliziten Einzelclaim keinen positiven Kandidaten für beide Technologien.

Die beiden Originaldateien bleiben unverändert. Importiert wird derzeit nur das bekannte Baseline-01-Layout und Legacy-CSV. Verifikation wird noch nicht produktiv importiert oder exportiert.

## 3. Recherchieren und einfrieren

research.json enthält coverage, candidates, sources, evidence, criteria und searches. Hier wird dokumentierte Recherche eingetragen. Verweise nutzen stabile IDs. Eine erledigte Suche muss dem tatsächlichen Umfang entsprechen.

Für Route `ethernet` die Suchmethodik des Masters § 3.1 anwenden: quellenoffene und gezielte Discovery, Category Search für noch unzureichend untersuchte Kombinationen, Produkt-/Planverifikation mit direkter offizieller Evidenz. Zieltechnologien getrennt verifizieren, tatsächliche Query/Filter und passende Coverage-IDs speichern, geeignete Resultate wiederverwenden. Fehlversuche erhalten, korrigierte Suche separat protokollieren. Vor Freeze Suchprotokoll gegen den tatsächlich bearbeiteten Scope prüfen; Lücken offenlassen und nicht durch zusätzliche Zuordnungen kaschieren. Keine feste Query-Quote. Für andere Routen bleibt die jeweilige Methodik maßgeblich.

`freeze --round round-001` speichert unveränderte Bytes und einen Receipt. Nach einem Freeze nichts in dieser Snapshotdatei ändern. Neue Quellen oder veränderte Aussagen benötigen eine neue Runde.

FIX-04: Fehlversuche mit outcome=failed, tatsächlichem Grund (failure_reason optional) und beidseitigen Coverage-Links erhalten. Alternative Suchwege mit neuen IDs dokumentieren und fachlich auf Eignung prüfen. Nach Freeze in der Reviewdatei search_failure_resolutions je Coverage-/Fehlversuchspaar ergänzen (Datenvertrag §5.6); nur passende nicht fehlgeschlagene Alternativen und begründete Auflösung. Falls weitere Recherche nötig ist, neue Runde mit passendem Review. Das Completion Gate meldet offene Suchfehler, ohne behobene Fehlversuche pauschal zu blockieren; die reguläre Build-Sperre und übrigen Freigaberegeln bleiben bestehen.

## 4. Fachliche Entscheidungen erfassen

reviews/round-001.json nennt run_id, snapshot_ref, snapshot_sha256, reviewer_identity, review_kind und decisions. Entscheidungen referenzieren Kandidaten, Kriterien oder – ausschließlich zum Schließen einer abgeschlossenen ergebnislosen Suche – Coverage-IDs.

- available benötigt offizielle Anker-Evidenz und alle erforderlichen Checks sowie mindestens 95.

FIX-08 (nur Route ethernet): Jede referenzierte Evidence-ID in einer freigebenden Kandidaten-/Kriterienentscheidung einzeln in evidence_assessments bewerten: evidence_id, usage (decisive/context/conflict), approved_fields, status_supported (available/planned/not_available nur bei status-Feld, sonst null), approved_profiles (konkrete belegte Namen), scope_matches, authenticity_checked, direct_claim, reason. Nur tatsächlich geprüfte direkte und passende Aussagen mit zugänglicher offizieller Quelle, erforderlicher PDF-Sichtprüfung und allen drei bestätigten Checks als decisive. approved_fields sind Teilmenge von supports_fields. Für jeden Statusclaim außer no_info mindestens ein geeigneter offizieller decisive-Anchor mit status und exakt passendem status_supported. Roadmaps nur für ausdrückliche Planung, nicht für Verfügbarkeit, Abkündigung, Profile oder Marktereignisse. Zertifikate können konkrete technische Felder/Profile belegen, nicht allein den Status oder Marktereignisse. Handbuch, Produktseite oder offizielle Mitteilung nach konkretem Aussagezweck beurteilen; direkte Aussagegenauigkeit hat Vorrang. Dritt-/interne Quellen und Snippets ersetzen keinen entscheidenden offiziellen Beleg; als context ohne approved_fields/approved_profiles/status_supported zulässig, auch wenn nicht abrufbar, dann nur als Hinweis, keine freigegebene Aussage. Kontext nicht als historische/Event-Freigabe oder Profilbeleg verwenden. Profile nur bei expliziter Einzelzuordnung und Übereinstimmung mit dem im Review freigegebenen Profil. Widerspruch bleibt conflict, nicht context; vorhandene resolved_contradiction_ids durch contradiction_resolutions je ID, nonempty resolution_evidence_ids und reason ergänzen. Tatsächlich abrufbare, authentisch geprüfte Konfliktquelle erforderlich; Suchsnippet allein nicht auflösen. Auflösungsbelege müssen gültige decisive-Evidenzen derselben Entscheidung sein und die tatsächlich freigegebenen strittigen Felder abdecken. Bei ausgegrenzten nicht freigegebenen Feldern Scope-/Sachverhaltsunterschied explizit begründen. Kein automatischer Sieg aufgrund Quellenrang. Keine additive Punktelogik; confidence mindestens 95 bleibt dokumentiertes Reviewurteil, keine statistische Wahrscheinlichkeit. Fehlende Einzelbewertungen bleiben offen. Bestehende Reviewpolicy, Status-/Such-/Scope-/Historien-/Ereignisprüfungen bleiben verpflichtend. Verifikationsroute unverändert.

Quellenverzeichnis zeigt je Evidenz/Reviewentscheidung die beantragten und effektiv freigegebenen Felder getrennt. W_STATUS_ANCHOR_OPEN, W_EVIDENCE_OPEN und W_PROFILE_EVIDENCE_OPEN im Prüfbericht auswerten. Kein fehlender Nachweis als automatische Negativbewertung; keine erzwungene zusätzliche Recherchequote.
- planned benötigt zusätzlich explizite offizielle Planung.
- not_available als Coverage-Status benötigt offiziellen Negativbeleg für den gesamten Kategoriescope. FIX-07: Nur für Ethernet ist ein ausdrücklich produktbezogener Negativclaim mit negative_scope=product zulässig (offizieller direkter status-Anker, exakter Produktumfang, explicit_official_negative und sämtliche gemeinsamen Checks, entire_category_scope_covered darf nicht true sein). Er darf keinen negativen Coverage-Status erzeugen. Ohne dieses Feld gilt unverändert der Kategorie-Negativnachweis. Ein Einzelprodukt-Auslauf ist keine Kategorieabkündigung.
- no_info nach einer abgeschlossenen Suche und tatsächlichem Review ist keine negative Portfolioaussage. FIX-06: no_info und not_available nur bei vollständiger Coverage; geprüfte available/planned-Claims bei offenen Aufgaben erhalten und kennzeichnen. Blocker als nichtleere Textbegründung dokumentieren; tatsächlichen Review nach Freeze nicht durch veraltete in_review/not_started-Metadaten blockieren.
- Bei Ethernet die Eignung und Zuordnung der dokumentierten Suchwege nach Master § 3.1 prüfen; unzureichende Suchabdeckung nicht als abgeschlossen bestätigen, Nachrecherchebedarf für eine neue Runde dokumentieren. Python validiert weiterhin Struktur, nicht semantische Suchqualität.
- Fehlende Reviewentscheidung lässt den Endstatus offen.
- self, independent_ai und human werden nicht durch das Programm erfunden.
- Historische Beleglage wird je Kandidat getrennt dokumentiert. FIX-07: Kandidaten nach tatsächlichem Modell-/Varianten-/Funktionsumfang und unterschiedlichen Ereigniszeitpunkten trennen. Familienclaim nur bei Nachweis für den gesamten einheitlichen Umfang. Keine automatische Aufteilung anhand von Satzzeichen; ungeprüfte Legacy-Sammelzeilen erhalten, bei Aufteilung Ursprungsreferenzen beibehalten. Ethernet approved_scope muss dem abgegrenzten product_scope entsprechen; bei kleinerem Belegumfang neue Kandidaten/Snapshot-Runde. Historische Freigabe je Kandidat über historical_checks mit baseline_supported=true, historical_scope_matches=true, historical_evidence_ids und nichtleerer reason. Nur direkte, tatsächlich historische status-Evidenz für denselben Fachstatus und gesamten Scope, zum Baseline-Stichtag; keine Übertragung auf andere Varianten, keine historische Freigabe aus bloßem Dokumentalter. Event-Freigabe separat über event_checks mit event_scope_matches=true, event_evidence_ids und reason; tatsächlicher datierter availability_start oder discontinuation, supports_fields enthält event_date. Nur eigene freigegebene, technisch geeignete Anker-/Support-Evidenz referenzieren. Fehlende alte Felder bleiben historisch offen. Aktuelle Fachfreigabe bleibt davon getrennt.
- Reviewänderungen über supersedes_decision_id referenzieren. Zwei aktive Entscheidungen zum selben Ziel sind ein Fehler.

Die strukturellen Checks können eine falsche Prüferbehauptung nicht als solche erkennen. Der Prüfer muss die Quelle tatsächlich öffnen und ihren Geltungsbereich beurteilen.

## 5. Prüfen und bauen

`validate` liefert bei technischen Fehlern Exit 1, sonst 0 (auch bei offenen Positionen). Offene Recherche wird als Teilstand ausgewiesen. FIX-03: Vor regulärem Abschluss `python scripts/run_pipeline.py validate --run-dir data/runs/<RUN-ID> --round <ROUND-ID> --require-complete` auf der aktuellen geprüften Runde ausführen. Exit 0 = bestehende Vollständigkeitsprüfung bestanden, Exit 1 = technische Fehler, Exit 2 = unvollständig (auch BLOCKED). Prüfbericht zeigt abgeleitete Vollständigkeit, dokumentierte Arbeitszustände, blockierte IDs, offene Kriterien und Reviewpolicy. BLOCKED bedeutet ausschließlich, dass alle offenen Coverage-IDs dokumentiert blockiert sind und keine offenen Kriterien-/Reviewpolicy-Warnungen hinzukommen; tatsächliche Fortsetzbarkeit muss das LLM prüfen. Bei Exit 2 bearbeitbare Aufgaben fortsetzen, bei verändertem Arbeitsstand neue Runde und Reviews; nur bei dokumentierter Nichtfortsetzbarkeit oder ausdrücklicher Unterbrechung unvollständig beenden. Entwürfe als Zwischenstände bleiben erlaubt. `build` ohne `--allow-partial` endet bei unvollständigem Stand mit Exit 2. Der erlaubte Entwurfs-Build endet bei gültigen Daten mit 0. Ungültige Hashes und Referenzen werden auch beim Entwurf blockiert.

Output je Runde:
- final.json: abgeleiteter heutiger Stand und offene Historie;
- comparison.json: Vergleich einschließlich unveränderter Einträge;
- changes.json: ausschließlich unverändert herausgefiltert; unklare Vergleiche bleiben erhalten (FIX-05);
- open_coverage.json mit abgeleitetem work_state, Snapshotzuständen und Blocker je offener Coverage; problems.json und quality_report.md mit konsistenter Arbeitsdiagnose (FIX-06);
- market_intelligence.xlsx mit Matrixansichten und Prüfstand;
- manifest.json mit Input-/Outputhashes und noch offenen Exportprüfungen.

Vorhandene Outputs werden nicht überschrieben. Vorhandene identische Artefakte können gelesen werden; ein neuer Stand benötigt eine neue Runde.

## 6. Excel separat abnehmen

Der Writer prüft gültige XML-Zeichen und Blattnamen; die Pipeline parst die XML-Dateien. Dies ist noch keine unabhängige Excel-Kompatibilitätsprüfung.

```python
from pathlib import Path
import openpyxl
p = Path("data/runs/baseline01-audit/output/round-001/market_intelligence.xlsx")
w = openpyxl.load_workbook(p)
print(w.sheetnames)
```

Danach alle erzeugten Blätter visuell auf Titel, Zeilenhöhen, Spalten, Legenden und Quellenbezug prüfen. Die Prüfung muss dieselben Dateibytes betreffen; Hash in einem separaten Abnahmebericht festhalten. Nicht nachträglich das ursprüngliche Manifest als angeblich automatisch geprüften Stand überschreiben.

## 7. Bestehende Baselines und Vergleich

Fehlt eine freigegebene normalisierte Baseline, nutzt der Vergleich ausdrücklich unbekannte alte Fachwerte. Daraus kann keine Marktneuheit entstehen. FIX-05: Innerhalb des gemeinsamen Scopes ergeben null oder nicht ausdrücklich vollständige Zellen auf einer oder beiden Seiten unclear/unresolved/unknown. Zwei vollständige no_info-Zellen können nur denselben dokumentierten Kenntnisstand bestätigen (unchanged/unresolved/unknown); bekannter Status → no_info bleibt unclear. Unklare Vergleiche in beiden JSON-Exporten und Excel erhalten, W_DELTA_UNCLEAR im Build-Prüfbericht auswerten. Keine zusätzliche Completion-Sperre; FIX-07: Produktvergleich innerhalb derselben Coverage über product_scope_id, scope_kind und mode, nicht über laufabhängige candidate_id. Mehrdeutige Identitäten, unklare alte Claims oder geänderter Scope unter gleicher Identität nicht automatisch als Ereignis werten. product_changes enthält konkrete Änderungen und je Claim sämtliche geprüften Ereignisbelege; nur eindeutig datierte Ereignisse im Updatefenster verwenden. Zusätzliche Einführung/Abkündigung bei weiter verfügbarer Kategorie ergibt Coverage changed, bestätigtes Einzelereignis mit market_change=yes; Neu/Entfernt auf Coverage-Ebene nur bei tatsächlich belegtem Kategorieübergang und tragfähiger Vergleichsbasis, nicht aus no_info. Einzelne offene Produktänderungen bleiben sichtbar. Fehlendes Produkt allein ist keine Abkündigung. Scope-Änderungen bleiben separat. Alte Artefakte unverändert lassen.

Eine normalisierte Baseline im Register muss einen tatsächlichen Endstand mit cells enthalten und über normalized_sha256 gebunden sein. Recherche-Rohdaten sind kein solcher Endstand. Baseline-Promotion bleibt eine separate fachliche Entscheidung.

## 8. Wiederaufnahme

run.json, gültige Snapshot-Runde, deren Reviews und offenen Qualitätsbericht lesen. An offenen IDs weiterarbeiten. Geänderter Scope oder Zeitraum erhält eine neue run_id. Eine wiederholte Initialisierung verändert keine vorhandene Recherche.

## 9. Abnahmetests

`python -m unittest discover -s tests -v` bzw. `make test`.
Synthetic-Testquellen unter example.invalid sind ausschließlich Testdaten. Ihr Bestehen bestätigt Softwareverhalten, keine reale Herstellerbehauptung.


## 10. Copilot-Aufträge

Für Recherche mit Copilot gilt jetzt zusätzlich [docs/copilot-operation.md](copilot-operation.md). Aktive Dateien in prompts/ lesen und deren tatsächliche Hashes vor init in instruction_refs festhalten. Der isolierte technische Importgenerator oben darf weiter ohne diese Recherche-Anweisungen genutzt werden, ist aber kein Copilot-Quellenauftrag. Modellrouting und Fachreview sind keine Funktionen der Python-Pipeline.

## 11. Normalisierte Vergleichsbaseline und Offline-Vorprüfung

Eine normalisierte Datei wird nur mit approval_state=approved im Register sowie content_release=approved, coverage_complete=true, technical_validation=passed, passender Route und vollständigen gültigen Zellen als freigegebener Altstand geladen. Teilweise geprüfte normalisierte Stände werden noch nicht als gemischter Altstand unterstützt. E_BASELINE_APPROVAL nicht durch nachträgliches Setzen von Freigabefeldern umgehen: tatsächliche Prüfung und dokumentierte Registrierung sind Voraussetzung. Für weitere Originalprüfungen den passenden Originalkanal ohne normalisierte Freigabe nutzen; alte Werte bleiben dann unbekannt.

Der wiederholbare lokale Prüflauf ist unter [qa/step7/README.md](../qa/step7/README.md) beschrieben. Er erzeugt synthetische Beispiele sowie einen echten, ausdrücklich ungeprüften Legacy-Import. Die vorhandenen Originaldateien bleiben unverändert.
