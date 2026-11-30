# Methodik und Quality Gate

## Fachliche Leitplanken

1. Die Ethernet-APL-Hauptmatrix akzeptiert ausschließlich einen ausdrücklichen Ethernet-APL-Nachweis.
2. PoE, PoDL, PROFINET, Modbus TCP, EtherNet/IP und allgemeines Industrial Ethernet sind kein Ersatz für Ethernet-APL.
3. `nicht vorhanden` setzt einen expliziten Negativnachweis voraus; andernfalls gilt konservativ `keine Infos`.
4. Positive Fakten benötigen mindestens 95 % Sicherheitslevel, eine benannte Quelle und einen direkten Link.
5. `Neu` wird nur mit datiertem Änderungsnachweis im Update-Zeitraum vergeben. Ohne belegbaren Zeitpunkt gilt `Unklar`.

## Reproduzierbarer Ablauf

1. Bestehende Excel-Datei einmalig mit `python scripts/import_existing_matrix.py` normalisieren.
2. Aktuelle Recherche in `data/input/matrix_new.csv` pflegen und Baseline unverändert lassen.
3. `python scripts/run_pipeline.py` ausführen.
4. Nur bei bestandenem Quality Gate werden Quality-Report und Excel-Artefakt als freigabefähig betrachtet.

Der automatisierte Gate bildet die Phasen Rechercheur, Quality Reviewer, fünf Critical Advisors und Chairman Approval ab. Er prüft Struktur und Evidenzregeln; eine neue fachliche Webrecherche bleibt für jedes Abrufdatum erforderlich.

