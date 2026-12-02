# FIX-09 – Historische Recherche

Stand 2026-12-02; Basis 5064d167c5acc95d90c506d34807436ade6cf0b3. Schema 1.0, Regelstand 1.1. Ethernet-spezifische Zeitprüfung, keine Herstellerrecherche.

## Sollprüfung

40 neue synthetische Unit-Tests in tests/test_fix09_historical_research.py: alte weiterhin gültige Belege, keine Rückdatierung aus Dokumentalter, explizite historische Freigaben, spätere Revision/rückblickende Aussage, Gültigkeitsintervalle, aktueller/historischer Stichtag, unabhängige historische Status (Planung/Verfügbarkeit/Abkündigung), historisch-only Kandidaten, Ereignisgrenzen, künftige/prospektive Ereignisse, explizite Bestätigung des Eintritts, vollständig und teilweise im Fenster liegende Intervalle, fehlende Intervallgrenzen, getrennte historische Suchfehler und gemischte Suchzwecke, abgeschlossene erfolglose Historienprüfung, historische Blocker, falsch/fehlend datierte Baseline, monatliche Updates, FIX-05, Quellenkontext, zweisprachiger Export, Rekonstruktionsentwurf und Verifikationsroute.

Drei weitere Tests in test_step7_baseline_gate.py: falscher Stichtag, fehlender Stichtag ohne Nachweis, hashgebundener Legacy-Run/Manifest-Nachweis einschließlich manipulierter Verknüpfung. Bestehende synthetische Fixtures und frühere Vergleichstests an getrennte historische Reviews und passende Alt-/Neustichtage angepasst. Historischer abgelaufener Einzelbeleg kann ohne separaten aktuellen Nachweis auch heutigen Status nicht tragen. Ein vollständig freigegebener datierter Altstand benötigt nicht seine eigene frühere historische Freigabe. Alte Tests der historischen Referenzprüfung bleiben erhalten; Produktionscode erzeugt keine fehlenden Freigaben. Keine Testmethoden entfernt.

Neun zusätzliche Preflight-Prüfungen: je drei in complete-de und complete-en (gebundene Stichtage, unabhängige historische Restaufgaben, zeitliche Exportfelder) sowie drei beim Real-Baseline-Entwurf (nicht promoviert, Originalzeilen/Hash/Stichtag erhalten, keine erfundenen historischen Status). Der bisherige synthetische Altstand erhält current_as_of=baseline_as_of; Real-Baseline-Audit läuft als Same-Cutoff-Entwurf. Originaldatei bleibt unverändert. Kein Webzugriff.

Vom Repository-Stamm, im richtigen Branch:
    python -m pip install openpyxl
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix09-preflight

Für Wiederholung neuen Ausgabeordner verwenden. Soll: 313 Unit-Tests (270 + 40 + 3), 129 Offline-Preflight-Prüfungen (120 + 9). Ist laut Nutzer am 02.12.2026: 313 Unit-Tests OK, 129 Preflight-Prüfungen bestanden; Merge vom Nutzer bestätigt. Connector zeigt weiterhin den vorigen main-Stand, Merge nicht unabhängig bestätigt. Kein eigener Testlauf. Weitere Grenzen siehe unten.

## Grenzen und Entscheidungen

- Zeitprüfung in temporal_validation.py; historische Freigabe über separate historical_candidate-Entscheidung zum Baseline-Datum. FIX-08-Gates weiterhin verpflichtend. Alte historical_checks allein nicht als historischer Nachweis übernehmen. Historische und aktuelle Fachstatus getrennt. Bei späterem Abruf/Publikation/Revision am früheren Zielstichtag explizite zeitliche Prüfung erforderlich; alte weiterhin gültige Quellen bleiben als heutiger Nachweis zulässig. Keine automatische Quellenwahrheits-/Inhaltsprüfung.
- Datierte tatsächliche Ereignisse benötigen occurred=true, as_of=current_as_of, explizite Event-Evidenz, zeitlich plausible Quelle. Event-Intervalle vollständig im Updatefenster, überlappende Belege nur bei gemeinsamer Schnittmenge; kein exaktes Datum erfinden. Future/abgelaufene Statusbelege nicht freigeben. Event-Lücke nicht mit Statuslücke gleichsetzen.
- Suchzwecke und historische Arbeitszustände additiv; ausschließlich historische/Event-Suchfehler blockieren nicht aktuelle Coverage, entsprechende historische/Event-Freigaben bleiben offen. Historische Aufgaben in final.json/Prüfstand/Qualitätsbericht. Historische-only Kandidaten getrennt von aktueller Coverage; kein historisches no_info als Produktclaim.
- Stichtagsprüfung bei normalisierter Baseline. Legacy nur über hashgebundenen Run und Manifest; keine rückwirkende Änderung. Vergleich mit ungeprüfter oder zeitlich unpassender Baseline bleibt unklar. Baseline-Korrektur bei erstmals erfasstem historisch belegtem Produkt; widersprechender bekannter Altstatus ohne bestätigtes Ereignis bleibt offen. FIX-07-Aggregation unverändert. Keine automatische Umwandlung von Produkt- in Kategorieereignisse.
- Same-Cutoff-Baseline-Audit erzeugt baseline_reconstruction.json als Zeilenabstimmungsentwurf mit Original-Hash und Herkunftsreferenzen; kein automatischer Korrekturentscheid oder Baseline-Promotion. Register und Originale unverändert; echte historische Rekonstruktion/Freigabe in Phase 3. Keine neuen Excel-Sheets oder fachlichen Statuswerte. Technischer Regelstand 1.1; strukturelle Zusatzfelder. Verifikationsroute fachlich unverändert.
- Regression und Offline-Preflight laut Nutzer bestanden; tatsächliche LLM-Befolgung, Enterprise-Übertragung und reale Recherchequalität ausstehend. Quellen-/Kriterienidentität und Übersichtsgestaltung bleiben separate Aufgaben. 

## Nachtrag zur Integration – 2026-12-02

FIX-09-Implementierungscommit 972858cb ist über FIX-10 in main fe1c182bf758702742011abfb6ba61eae61b29f7 enthalten. Die frühere Unklarheit über den Integrationsstand ist damit für den Code behoben. Kein eigenständiger FIX-09-Merge-Commit belegt. Nutzerbestätigung der FIX-09-Tests bleibt unverändert.
