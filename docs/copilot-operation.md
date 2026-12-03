# Copilot – Einrichtung, Start und Wiederaufnahme

Stand: 2026-10-19. Lokale Vorbereitung auf Grundlage des freigegebenen Aufbaus. Kein Test im KROHNE-Enterprise-Tenant. GitHub wurde nicht verändert.

## 1. Empfohlener erster Ausführungsweg

Zuerst das integrierte Repository lokal in VS Code mit Copilot und dem tatsächlich verfügbaren Modell öffnen. Das bietet einen überprüfbaren Dateistand und eine lokale Python-Ausführung. Dies ist eine Arbeitsentscheidung für den ersten Test, keine Aussage über bereits vorhandene Unternehmensberechtigungen. Die Mitarbeiterin prüft zunächst Unternehmensvorgaben und tatsächliche Funktionen.

| Oberfläche | Verwendung im ersten Test | Grenze |
|---|---|---|
| VS Code, Copilot mit Datei-/Terminalwerkzeugen | bevorzugter kleiner Ende-zu-Ende-Test | Web-/PDF-/visuelle Werkzeuge und Freigaben müssen tatsächlich vorhanden sein |
| GitHub.com Copilot Chat | Einstieg, Regeln lesen, Auftrag klären | Chat allein garantiert keine lokale Python-Ausführung oder Dateispeicherung |
| GitHub Agents/Cloud-Agent | spätere Alternative mit demselben Dateistand | eigene Ausführungsumgebung, Netzwerkgrenzen und mögliche Branch-/PR-Artefakte; getrennt prüfen |

Repository-Anweisungen und Agentenprofile sind verschiedene Mechanismen. Der gemeinsame Einstieg steht in `.github/copilot-instructions.md`. Das optionale Profil liegt unter `.github/agents/research-partner.agent.md`. Unterstützt die Oberfläche es nicht, genügt der manuelle Start über `prompts/start.md`; Fachregeln nicht kopieren und auseinanderlaufen lassen.

Das Profil verwendet nur `name` und `description` im Frontmatter. `model` ist bewusst nicht festgelegt, damit die tatsächliche Modellauswahl erhalten bleibt. `tools` ist ebenfalls nicht festgelegt: Laut GitHub werden dadurch verfügbare Werkzeuge geerbt; dies ist keine Zugriffsbeschränkung und stellt keine fehlenden Werkzeuge bereit. Werkzeugauswahl erst nach dem Enterprise-Fähigkeitstest bei Bedarf begrenzen. Kein automatisches MCP-/Browser-Setup, kein Providerwechsel und keine automatischen Subagenten durch dieses Paket.

## 2. Übernahme

1. Auf einem separaten Branch den aktuellen Repository-Stand mit der gelieferten Grundlage vergleichen. Schritt 5 muss vorhanden sein. Das Schritt-6-Paket enthält den Gesamtstand und einen ausschließlich auf Schritt 5 aufbauenden Patch. Bei inzwischen geändertem Repository Konflikte prüfen; keine Originaldateien blind ersetzen.
2. `.github/copilot-instructions.md`, Agentenprofil, `prompts/`, `knowledge/` und die neuen Dokumente übernehmen. Die archivierten CustomGPT-Dateien sind Herkunft, keine aktiven Anweisungen. Die hochgeladenen Ausgangsdateien bleiben unverändert.
3. Repository-Stamm als Arbeitsverzeichnis verwenden. `python scripts/run_pipeline.py --help` und `python -m unittest discover -s tests -v` ausführen. Python 3.10+ für die Pipeline; openpyxl zusätzlich für unabhängige Excel-Tests. Keine bestehende CI-Konfiguration oder Abhängigkeiten automatisch ändern.
4. In der tatsächlichen Oberfläche prüfen, dass Repository-Anweisungen angewendet werden. Falls die Oberfläche Referenzen/Diagnose anbietet, dort nachsehen; zusätzlich den Agenten die ausgewählten Dateien lesen und deren Pfade nennen lassen. Eine Behauptung „gelesen“ allein ist keine Garantie für korrektes Modellverhalten.
5. Falls angeboten, PM Research Partner im Agentenmenü wählen; andernfalls den ausgefüllten Text aus `prompts/start.md` verwenden.

## 3. Fähigkeitsprotokoll vor Recherche

Protokolliere in der Startantwort beziehungsweise einem Arbeitsprotokoll:
- Oberfläche, bekannte Modellkennung (sonst unbekannt), Projekt-/Branchstand;
- Lesen der aktiven Dateien und Baseline möglich? Schreiben im beauftragten Laufordner möglich?
- Python tatsächlich ausführbar? Pipelinehilfe und Tests wirklich ausgeführt?
- Websuche und Abruf konkreter Herstellerseiten vorhanden? Ein Suchsnippet ist kein Seitenabruf.
- Relevante PDF-Seiten visuell prüfbar? Excel unabhängig lesbar und visuell kontrollierbar?
- Tatsächliche Reviewherkunft und eventuell fehlende unabhängige Prüfer?

Keine pauschale Aussage „alle Werkzeuge verfügbar“. Den minimal nötigen Zugriff erproben; bei fehlendem Zugriff keinen Suchlauf als abgeschlossen markieren. Ohne Python können Auftrag und Fachvorbereitung gesichert werden, aber kein erfolgreicher Pipeline-Export behauptet werden. Ohne Quellenzugriff bleibt ein technischer Import offen. Die einzelnen Proben und Ergebnisse im Laufprotokoll festhalten; keine erfolgreichen Datenwerte durch bloße Absicht erzeugen.

## 4. Technischer Starttest ohne Herstellerrecherche

Der folgende Generator legt genau einen neuen, minimalen Testauftrag an. Er referenziert die Anweisungsdateien, die der Ausführende zuvor tatsächlich lesen muss. Er behauptet nicht, deren Inhalt automatisch im Modellkontext geladen zu haben. Noch nicht gelesene Referenzen nicht übernehmen. Bei Nutzung des Agentenprofils dessen Pfad zusätzlich aufnehmen; tatsächlich verwendete Wissensdateien ebenfalls.

```python
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json

root = Path.cwd()
def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()

files = [
    ".github/copilot-instructions.md", "prompts/system.md",
    "prompts/routing.json", "prompts/masters/ethernet.md",
    "docs/data-contract.md", "docs/implementation-notes.md",
    "docs/workflow.md", "docs/copilot-operation.md",
    "knowledge/index.md", "prompts/start.md",
]
registry = json.loads((root / "config/baselines.json").read_text())
baseline = next(x for x in registry["baselines"] if x["baseline_id"] == "original-01")
run_id = "copilot-technical-smoke-2026-10-19"  # bei erneutem Test neue ID
run_dir = root / "data/runs" / run_id
run_dir.mkdir(parents=True, exist_ok=False)
run = {
    "schema_version": "1.0", "run_id": run_id,
    "route_id": "ethernet", "run_kind": "baseline_audit",
    "baseline_id": baseline["baseline_id"],
    "baseline_as_of": baseline["as_of"],
    "current_as_of": "2026-10-19",  # bewusster Teststichtag
    "baseline_sha256": baseline["original_sha256"],
    "language": "de", "rule_version": json.loads((root / "prompts/routing.json").read_text(encoding="utf-8"))["rule_version"],
    "scope": {"company_ids": ["krohne"],
              "principle_ids": ["coriolis"],
              "technology_ids": ["ethernet_apl"]},
    "catalog_ref": {"path": "config/catalog.json", "sha256": digest("config/catalog.json")},
    "instruction_refs": [{"path": p, "sha256": digest(p)} for p in files],
    "execution_context": {"surface": "offline-python-acceptance", "model": None},
    "review_policy": "self_allowed",
    "created_at": datetime.now(timezone.utc).isoformat(),
}
with (run_dir / "run.json").open("x", encoding="utf-8") as f:
    json.dump(run, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(run_dir)
```

Danach im Repository-Stamm:

```bash
python scripts/run_pipeline.py init --technical-test --run-dir data/runs/copilot-technical-smoke-2026-10-19
python scripts/run_pipeline.py freeze --technical-test --run-dir data/runs/copilot-technical-smoke-2026-10-19 --round round-001
python scripts/run_pipeline.py validate --technical-test --run-dir data/runs/copilot-technical-smoke-2026-10-19 --round round-001
python scripts/run_pipeline.py build --technical-test --run-dir data/runs/copilot-technical-smoke-2026-10-19 --round round-001 --allow-partial
```

Erwartung: genau eine offene Coverage-ID, keine behauptete abgeschlossene Suche, keine erfundene Reviewidentität und ein als Entwurf gekennzeichnetes Excel. Dies ist ein technischer Starttest, keine erledigte Baselineprüfung. Ohne `--allow-partial` erwartet `build` bei offenem Stand Exit 2. Vorhandene Outputs nicht überschreiben; einen neuen Lauf oder eine neue gültige Runde verwenden.

Dieser Minimaltest importiert bewusst keine Legacy-Zeilen. Für eine echte Baselineprüfung ist vor dem ersten Freeze der einmalige Import mit `--input data/baselines/original/ausgangsmatrix-01.xlsx --format baseline01` möglich; anschließend Originalbelege und aktuelle Quellen tatsächlich prüfen. Der Import ist kein Freigabeschritt.

## 5. Fachlichen Auftrag bearbeiten

Ausgefüllten Eröffnungsprompt nutzen. Bei einem Update ohne genannten Stichtag ist die Rückfrage erforderlich; bei „heute“ das Datum explizit auflösen. Scope und registrierte Baseline eindeutig wählen. Für einen neuen Recherchelauf den Auftrag einschließlich Reviewpolicy in `request.json` erfassen und vor `init` mit `define` prüfen und in `run.json` überführen (Abschnitt 1 in `docs/workflow.md`). Bei Firmen-/Kategorien-Teilmengen genau die beauftragten Kombinationen prüfen.

Recherche in `research.json` dokumentieren. Keine Suchergebnisse erfinden, um Coverage zu schließen. Für einen endgültigen `no_info` ohne Produktkandidaten ist ein Coverage-Review nach dokumentierter abgeschlossener Suche vorgesehen; dafür kein fiktives Produkt anlegen. Vorläufige Produktkandidaten und finale Freigaben bleiben getrennt.

Dann neue Runde einfrieren, tatsächliches Review mit Snapshot-Hash dokumentieren und Ethernet-Lauf validieren/bauen. Dokumentierte CLI-Felder und Beispiele stehen in `docs/workflow.md`, `docs/data-contract.md` und `tests/helpers.py` (letzteres enthält ausschließlich synthetische Testdaten). Die Pipeline erzeugt weder Quellenbelege noch unabhängige Prüfer.

## 6. Unterbrechung und Regeländerung

Vor regulärem Abschluss die aktuelle geprüfte Runde mit `validate --require-complete` auswerten. Exit 0 erlaubt den regulären Ethernet-Build (weitere Build-/Exportprüfungen bleiben erforderlich), Exit 1 verlangt technische Korrektur, Exit 2 Fortsetzung bearbeitbarer Aufgaben oder tatsächliche Blockerprüfung. Erfolgreicher Entwurfs-Build ist keine Abschlussfreigabe. Kein erneutes Einholen einer Zustimmung für dieselbe eindeutig beauftragte Recherche. Vor Unterbrechung die beauftragten Arbeitsdateien speichern und letzte gültige Runde, offene IDs und nächsten Schritt notieren. `prompts/resume.md` ist der Wiederaufnahmeeinstieg. Der Chat ist nicht die einzige Arbeitsablage.

Die vorhandene CLI kontrolliert die aktuell an den referenzierten Pfaden liegenden Anweisungsbytes. Werden diese nach `init` verändert, ist die alte Prüfsumme kein passender Nachweis mehr. Für einen alten Lauf dieselbe unveränderte Projektversion verwenden oder einen neuen Lauf erstellen; Snapshot-/Run-/Instruktionshashes niemals nachträglich passend machen. Eine zukünftige automatische Regelversionsablage ist hier nicht implementiert.

Bei neuen Quellen `research.json` ändern, neue Runde einfrieren und Review erneut passend binden. Ein bestehender Output wird nicht überschrieben. Ein zusätzlicher nachträglicher Prüfprompt kann als Herkunft im Prüfprotokoll festgehalten werden; er darf keine versteckte neue Fachregel einführen.

## 7. Übergabeformat

Ein Abschluss enthält mindestens: run_id, Runde, Route, tatsächlichen Scope/Umfang, Baseline und Zeitraum, fertige/offene Coverage, Reviewerherkunft, fachlichen Stand, technische Fehler/Warnungen, Outputpfade und offene Abnahmen.

Für Ethernet alle JSON-Dateien, Qualitätsbericht, Manifest und Excel gemeinsam übergeben. Der reduzierte Excel-Quellenauszug ersetzt das vollständige JSON nicht. Excel unabhängig öffnen und die erzeugten Blätter visuell prüfen, denselben SHA256 in einem separaten Abnahmebericht festhalten. Manifeste melden nur die Build-Zeit-Prüfungen; externe Prüfung separat dokumentieren.

## 8. Dokumentationsgrundlage

Öffentliche GitHub-Dokumentation, abgerufen 2026-10-19. Sie belegt Dateimechanismen, keinen Zugriff im Unternehmens-Tenant:
- [Unterstützung der Anweisungstypen je Oberfläche](https://docs.github.com/en/copilot/reference/custom-instructions-support)
- [Repository-Anweisungen hinzufügen](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions)
- [Konfiguration eigener Agenten](https://docs.github.com/en/copilot/reference/custom-agents-configuration)

GitHub.com Chat unterstützt Repository-Anweisungen; andere Formen hängen von der Oberfläche ab. Agentenprofile und deren Werkzeug-/Modellfelder verhalten sich teilweise umgebungsspezifisch. Deshalb keine pauschale Plattformfreigabe aus lokaler Dateivalidierung ableiten.
