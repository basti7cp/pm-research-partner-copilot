# FIX-02 – Prüfplan Suchstrategie

Stand: 2026-12-01. Implementierung auf fix/FIX-02-search-strategy, Basis 1d4e08c7c10bd6bce0c10575c8a408dd983130a9.
Status: Prompt-/Dokumentationsänderung; technische Regression und fachliche Verhaltensprüfung noch ausstehend.
Die folgenden Fälle sind synthetische Regel-/Reviewfälle, keine ausgeführten Herstellerrecherchen und keine automatisierten Python-Tests. Erwartungswerte aus dem vereinbarten Lösungsansatz.

| ID | Fall | Sollverhalten |
| --- | --- | --- |
| FIX-02-T01 | site.abb.com, site: abb.com, site=abb.com als beabsichtigte Domainoperatoren | Als ungeeignete Syntax erkennen, korrigierte Suche separat protokollieren |
| FIX-02-T02 | site:abb.com bei unterstützter Syntax oder nativer Domainfilter | Zulässig, Filter tatsächlich dokumentieren |
| FIX-02-T03 | Suche ohne Domainfilter | Zulässig, ausdrücklich quellenoffen |
| FIX-02-T04 | Fachartikel liefert konkreten Hinweis | Kandidat zur offiziellen Verifikation, keine voreilige Freigabe |
| FIX-02-T05 | Sekundärquelle ohne offiziellen Statusnachweis | Keine positive Freigabe |
| FIX-02-T06 | APL, PoE, PoDL zugleich als erforderliche Begriffe | Nicht als gezielte Einzeltechnologiesuche werten; separat verifizieren |
| FIX-02-T07 | Allgemeine Herstellerabfrage ohne passende Kategorieprüfung | Kein pauschaler Abschluss des Portfolios |
| FIX-02-T08 | Druck und Temperatur / APL tatsächlich gemeinsam untersucht | Genau passende Coverage-IDs; keine anderen Kategorien/Technologien |
| FIX-02-T09 | Ein geeignetes Dokument belegt mehrere passende Varianten/Kategorien | Wiederverwendung zulässig; einzelne Claims und Zuordnungen erhalten |
| FIX-02-T10 | Keine ausreichenden Treffer oder fehlgeschlagener Abruf | Kein Negativnachweis, geeignete Alternativen suchen; offen bis tatsächlicher Suchabschluss und Review |
| FIX-02-T11 | Offizieller expliziter Kategorieplan ohne Modell | FIX-01 unverändert anwenden; kein erfundenes Modell |
| FIX-02-T12 | Verifikationsroute | Keine Änderung der fachlichen Suchregeln |

## Technische Regression (ausstehend)

Vom Repository-Stamm auf dem FIX-02-Branch:

    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix02-preflight

Erwartung: 117/117 Unit-Tests, 103/103 Offline-Preflight-Prüfungen. Neuen Ausgabepfad wählen, falls vorhanden; openpyxl im selben Interpreter installieren, falls fehlend.
Technische Tests belegen keine tatsächliche LLM-Befolgung der neuen Suchregeln. Regelabgleich durch statische Prüfung der geänderten Dateien; spätere kleine fachliche Testreihen in Phase 3 prüfen tatsächliche Suchanfragen, Zuordnungen und Quellenqualität. Keine reale Recherche in Phase 1. Nach Testausführung Ergebnis, Commit und Nachweis getrennt dokumentieren; keine Freigabe aus Sollwerten ableiten.

## Grenzen

Keine Python-Änderung, keine automatische Syntax-/Scope-Prüfung, keine Änderungen an Baselines oder eingefrorenen Runs. FIX-03/04 und DEV-02/03/04/05 bleiben getrennte Aufgaben. Status „unbelegt“ ist nicht Teil dieses Fixes.
