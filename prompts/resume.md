# Wiederaufnahme

```text
Setze den vorhandenen PM-Research-Partner-Lauf data/runs/[RUN-ID] fort.
Lies .github/copilot-instructions.md, prompts/system.md und prompts/routing.json, den gewählten Master, run.json, die referenzierten Projektdateien und die letzte gültige Snapshot-Runde mit Receipt, Review und Qualitätsbericht.
Prüfe Auftrag, Regelversionen, Baseline- und Snapshothashes vor der weiteren Bearbeitung. Verwende den gespeicherten Scope und Zeitraum. Nenne kurz den tatsächlichen Stand und die nächste offene Coverage-/Kandidaten-ID.
Verändere weder run.json noch eingefrorene Snapshots oder vorhandene Outputs. Bearbeite neue Evidenz in research.json und friere für einen veränderten Stand eine neue, noch nicht belegte Runde ein. Eine alte Reviewentscheidung gilt nicht automatisch für den neuen Snapshot.
Bei geänderten Regeldateien keine gespeicherten Hashes anpassen: ursprüngliche exakte Projektversion verwenden oder neuen Lauf mit Herkunftsverweis vorbereiten. Keine fehlende Freigabe durch Rollenwechsel erfinden.
Führe vor Abschluss der aktuellen geprüften Runde das Completion Gate mit validate --require-complete aus (System Prompt FIX-03). Bei Exit 1 technische Fehler beheben, bei Exit 2 offene bearbeitbare Coverage-/Kandidaten-/Kriterien-IDs fortsetzen; dokumentierte Blocker und Alternativen prüfen. Erst bei tatsächlicher Nichtfortsetzbarkeit oder Nutzerunterbrechung einen unvollständigen Endstand mit Restaufgaben sichern. Nach veränderter Recherche eine neue Runde prüfen. Arbeite innerhalb der vorhandenen Fähigkeiten weiter. Frage nur bei echten auftragskritischen Widersprüchen. Sichere Fortschritt und offene Punkte außerhalb des Chats und berichte den neuen Stand.
```
