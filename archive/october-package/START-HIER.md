# Schritt 7 – Geprüfte Gesamtinfrastruktur

Das Paket enthält den vollständigen lokalen Stand aus Schritten 5–7, drei gezielte Korrekturen und nachvollziehbare Prüfergebnisse. GitHub wurde nicht geändert.

## Einstieg

1. `Pruefbericht-Schritt-07.md` lesen: Ergebnisse, behobene Fehler und Grenzen.
2. Im Projekt `market-research-agent/` die README öffnen. Der Eröffnungsprompt bleibt unter `prompts/start.md`.
3. Für die spätere Kollegin: `docs/step8-enterprise-test.md`. Diese Anleitung ist vorbereitet, der Tenant-Test wurde noch nicht durchgeführt.

## Inhalt

- `market-research-agent/`: gesamter Code, aktive Prompts, Routing, Agentenprofil, Tests, Originale und Dokumentation.
- `Schritt-07-auf-Schritt-06.patch`: ausschließlich die Änderungen seit dem gelieferten Schritt-6-Stand. Schritt 6 muss dafür bereits integriert sein.
- `Beispiele/`: unveränderte JSON-/Excel-Ausgaben der fünf Prüffälle. Die vier synthetischen Fälle sind keine Marktinformationen. Die echte Baseline bleibt ein ausdrücklich ungeprüfter Entwurf.
- `Vorschauen/`: geprüfte Ausschnitte der Excel-Dateien; Prüfumfang und Dateihashes stehen im Bericht.
- `Uebergabe-Pruefung.json`: technischer Paketnachweis.

## Was korrigiert wurde

PDF-Sichtprüfpflichten gelten nun auch konsistent für Kriterien. Widersprüchliche Evidenz ist kein positiver Profil-/Kriterienbeleg. Eine unfreigegebene oder unvollständige normalisierte Baseline wird nicht als gesicherter Altstand geladen. Original-Baselines werden nicht automatisch korrigiert oder freigegeben.

## Integration und eigene Prüfung

Im aktuellen Zielrepository einen getrennten Branch verwenden, aktuellen Stand abgleichen und zuerst `git apply --check /pfad/Schritt-07-auf-Schritt-06.patch` ausführen. Erst danach anwenden. Die vollständige Projektkopie dient zum Vergleich; aktuelle Repository-/Unternehmensdateien nicht blind ersetzen.

Vom Projektstamm:

```bash
python -m unittest discover -s tests -v
python qa/step7/run_preflight.py --output-dir data/runs/step7-preflight-001
```

Python 3.10+ und openpyxl sind erforderlich. Zielordner für den Prüflauf muss neu sein; er enthält absichtlich synthetische Assertions. Die gespeicherten Beispielausgaben sind Prüfergebnisse, keine direkt fortzusetzenden produktiven Läufe. Für einen anderen Arbeitsplatz den Generator erneut ausführen.

## Ergebnis und nächster Schritt

97 Softwaretests, 103 Workflow-Prüfschritte und zwölf kontrollierte Excel-Vorschauen. Keine Prüfung von 103 Copilot-Antworten und keine neue Herstellerrecherche. Der Code-/Dokumentenreview ist Selbstprüfung.

Der nächste operative Schritt ist der Enterprise-Test mit der zurückgekehrten Mitarbeiterin. Routingverhalten, tatsächlich verfügbare Werkzeuge und ein kleiner echter Quellenauftrag müssen dort beobachtet werden. Verifikations-Export, vollständige Second-Brain-Übernahme und fachliche Baselinefreigabe bleiben offen.
