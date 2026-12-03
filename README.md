# Market Research Agent – strukturierter Python-Workflow

Lokaler Implementierungsstand für Schritte 5 bis 7. Keine Enterprise-Erprobung und keine neue fachliche Freigabe der Marktbaselines.

## Was jetzt funktioniert

- JSON-Vertrag mit tatsächlichem Scope und getrennten Technologien.
- Originalerhaltender Legacy-Import einschließlich Mappingbericht.
- Unveränderliche Recherche-Snapshots mit Hashbindung der Reviews.
- Endstand aus dokumentierten fachlichen Entscheidungen; technische Prüfung ist separat.
- Konservativer Vergleich, keine Abkündigung aus fehlenden Zeilen.
- Excel-Ansichten aus freigegebenem Status und Coverage; Teilstände sind Entwürfe.

Produktiv unterstützt ist die Route `ethernet`. Die Verifikationsroute ist im Datenvertrag vorgesehen, ihr Export wird ausdrücklich blockiert.

## Start

Python 3.10+ genügt für die Pipeline. Für die unabhängigen Excel-Tests zusätzlich openpyxl in der Entwicklungsumgebung bereitstellen. Fehlt es, ist die Excel-Abnahme nicht bestanden; keine stille Erfolgsmeldung.

```bash
python -m unittest discover -s tests -v
python scripts/run_pipeline.py --help
```

Für neue operative Läufe den geklärten Auftrag unter `data/runs/<id>/request.json` ablegen. Anleitung und Beispielgenerator: [docs/workflow.md](docs/workflow.md).

```bash
python scripts/run_pipeline.py define --run-id baseline01-audit --run-dir data/runs/baseline01-audit
python scripts/run_pipeline.py init --run-id baseline01-audit --run-dir data/runs/baseline01-audit
python scripts/run_pipeline.py import-legacy --run-id baseline01-audit --run-dir data/runs/baseline01-audit --input data/baselines/original/ausgangsmatrix-01.xlsx --format baseline01
python scripts/run_pipeline.py freeze --run-id baseline01-audit --run-dir data/runs/baseline01-audit --round round-001
python scripts/run_pipeline.py validate --run-dir data/runs/baseline01-audit --round round-001
python scripts/run_pipeline.py build --run-id baseline01-audit --run-dir data/runs/baseline01-audit --round round-001 --allow-partial
```

Diese Befehle erzeugen nach Legacy-Import ausschließlich einen Entwurf. Die Pipeline führt keine Webrecherche durch. Ein menschlicher oder KI-Prüfer muss Quellen tatsächlich prüfen und seine Entscheidungen in der passenden Reviewdatei erfassen.

## Wichtige Dateien

- [Datenvertrag](docs/data-contract.md)
- [Workflow](docs/workflow.md)
- [Umsetzungsentscheidungen und Grenzen](docs/implementation-notes.md)
- [Freigegebener Umsetzungsplan](docs/Schritt-05-Python-Workflow-Umsetzungsplan.md)

Das Exportmanifest unterscheidet fachlichen Stand, XML-Paketprüfung und noch ausstehende unabhängige/visuelle Excel-Abnahme. Ein erfolgreicher `build` bescheinigt nicht alle drei Prüfungen.

Die alten CSV-/YAML-Dateien und Ausgaben sind historische Referenzen. Alte Einstiege erzeugen keine neuen freigegebenen Ergebnisse. Insbesondere der frühere überschreibende XLSX-zu-CSV-Import ist deaktiviert.

Es wurde nichts auf GitHub gepusht. Vor Übernahme dieses lokalen Änderungssatzes den aktuellen Repository-Stand abgleichen.


## Copilot-Einstieg (Schritt 6)

Die aktive Steuerung liegt unter `.github/copilot-instructions.md` und `prompts/`. Für den ersten Einsatz: [Bedienanleitung](docs/copilot-operation.md), [Eröffnungsprompt](prompts/start.md), [Abnahmeszenarien](docs/copilot-acceptance.md). Das optionale Agentenprofil heißt PM Research Partner. Der Start funktioniert auch ohne dieses Profil über die manuelle Vorlage.

Routing wird anhand des Registers durch den Agenten vorgenommen; ein automatischer natürlichsprachlicher Python-Router ist nicht implementiert. Die neuen Dateien sind lokal vorbereitet, nicht im Enterprise-Tenant getestet. Herkunft und bewusste Grenzen: [Migration Schritt 6](docs/step6-migration.md).

## Gesamtprüfung (Schritt 7)

Die lokale Vorprüfung einschließlich gezielter Fehlerkorrekturen ist im [Prüfbericht](docs/step7-preflight-report.md) dokumentiert. [Prüflauf](qa/step7/README.md) und Regressionstests sind wiederholbar. Diese Prüfung ersetzt weder echte Quellenrecherche noch den Copilot-Enterprise-Test.
