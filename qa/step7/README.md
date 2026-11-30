# Offline-Vorprüfung – Schritt 7

Der Prüflauf erzeugt synthetische Recherche-, Review- und Baseline-Daten. Alle dabei freigegebenen Produktbehauptungen sind ausdrücklich Testdaten unter example.invalid. Es werden keine Herstellerquellen abgerufen und keine echte Baseline freigegeben.

Vom Repository-Stamm mit Python 3.10+ und installiertem openpyxl:

```bash
python -m unittest discover -s tests -v
python qa/step7/run_preflight.py --output-dir data/runs/step7-preflight-001
```

Der Zielordner darf noch nicht existieren. Wiederholungen bekommen eine neue ID. Die referenzierten aktiven Regeln werden über ihre tatsächlichen Dateibytes gebunden. Absolute lokale Pfade in den erzeugten synthetischen Registern dienen diesem Prüflauf; für einen anderen Arbeitsplatz den Generator erneut ausführen.

Der Lauf prüft vollständige deutsche und englische Ausgaben mit denselben Fakten, unabhängige Reviewpolicy ohne passenden Reviewer, fehlende PDF-Sichtprüfung eines Kriteriums, Wiederaufnahme mit neuer Runde, Schreibschutz für alte Outputs und echten Baseline-01-Import als offenen Entwurf. results.json nennt die einzelnen Prüfschritte und Workbook-Hashes.

Die zusätzliche Softwaretestsuite enthält Gegenproben für PDF-Pflichten, widersprüchliche Kriterien-/Profilbelege und freigegebene normalisierte Ausgangsstände. Die technische Prüfstruktur kann weder den Wahrheitsgehalt einer als geprüft eingetragenen Behauptung noch die tatsächliche Unabhängigkeit eines Prüfers automatisch beweisen.

Für die Excel-Sichtprüfung die erzeugten Dateien unverändert öffnen/rendern und den geprüften SHA256 separat festhalten. Das ursprüngliche Exportmanifest bleibt unverändert. Die mitgelieferten Beispielausgaben sind Prüfergebnisse, keine produktiven Recherchen. Ein Abnahmeszenario für Copilot gilt erst nach beobachteter Ausführung im Enterprise-Tenant als dort bestanden.
