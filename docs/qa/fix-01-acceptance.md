# FIX-01 – Technische Abnahme

- Datum: 2026-12-01
- Status: technisch abgeschlossen, in main integriert.
- Regelstand: 1.1 (additive Erweiterung des Schemas 1.0).
- Fix-Commit: e0383302d98c1c7a592483492577ebc838981a4e
- Merge: PR #1, 8988983025ee341a30f568f1103ca0c77c9e3c4f (GitHub-Metadaten geprüft; identischer Tree zum Fix-Commit).
- Ursache: gemeinsamer Pflichtcheck product_identified blockierte Kategorieplanung entgegen Ethernet-Master.
- Lösung: scope_kind=category ausschließlich für Ethernet-Planungsclaims; expliziter Status-Anchor, offizielle abgerufene Quelle, passende Kategorie, Planchecks, PDF-Sichtprüfung, Gegenprobe, Widerspruchsauflösung und >=95 % bleiben erforderlich. Keine Produktintegration, Produktkriterien oder freigegebenen Profile; fehlendes scope_kind bleibt product. Keine Lockerung für verfügbare Produkte, Negativnachweise oder Verifikation.

## Testnachweis

Quelle: vom Nutzer bereitgestellter Screenshot der Codespaces-Terminalausgabe am 2026-12-01 auf fix/FIX-01-category-planning. Kein vollständiges Rohlog archiviert; Angaben sind Transkription des sichtbaren Ergebnisses, keine erneute Testausführung.

| Prüfung | Ergebnis |
| --- | --- |
| python -m unittest discover -s tests -v | Ran 117 tests in 2.089s; OK |
| Neue FIX-01-Regressionen | 20 Tests zusätzlich zu 97 Bestandstests |
| python qa/step7/run_preflight.py --output-dir data/runs/fix01-preflight-002 | passed_checks: 103 |
| Preflight-Szenarien | complete-de, complete-en, independent-review-missing, criterion-pdf-missing, real-baseline-draft |

Erster Preflight-Versuch brach bei import openpyxl mit ModuleNotFoundError ab. Nach Behebung der Umgebungsabhängigkeit wurde mit neuem Ausgabeverzeichnis erfolgreich geprüft. Kein Änderungserfordernis am fachlichen Code aufgrund dieses Fehlers.

## Grenzen und Folgearbeiten

- Synthetische Regressionen und Offline-Workflowtests sind keine Herstellerverifikation oder fachliche Freigabe. Keine neue Marktrecherche.
- Baselines und historische Artefakte nicht geändert. Regelstand 1.1 für neue Kategorieplanungen; alte Läufe am ursprünglichen Commit reproduzieren.
- Enterprise-Übertragung und dortige erneute technische Prüfung ausstehend. Die bereits in Enterprise korrigierte Windows-UTF-8-Testfixture-Problematik ist separat zu berücksichtigen; Linux-Codespaces bestätigt keine Windows-Kompatibilität.
- Externes Second Brain wird gesammelt nach den FIX-, DEV- und TEST-Phasen aktualisiert.
- Nächster Arbeitsschritt: FIX-02 (Suchstrategie). Keine weiteren Fixes in diesem Dokumentationscommit.

Keine internen Enterprise-Rechercheartefakte oder Screenshots in diesem Repository veröffentlicht.
