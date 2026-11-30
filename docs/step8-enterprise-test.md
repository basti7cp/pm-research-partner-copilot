# Schritt 8 – Kontrollierter Enterprise-Test

Vorbereitete Prüfanleitung, noch nicht im Enterprise-Tenant ausgeführt. Grundlage: lokal korrigierter Schritt-7-Stand. Keine automatische Änderung an GitHub oder Unternehmenskonfiguration.

## A. Projekt und Fähigkeiten

1. Aktuellen Zielrepository-Stand prüfen und die vorbereiteten Änderungen auf einem getrennten Branch integrieren. Vorhandene Unternehmensanweisungen berücksichtigen. Noch keine produktive Baseline ersetzen.
2. Den Projektstamm lokal in VS Code mit dem vorhandenen Enterprise-Zugang öffnen. Tatsächliche Version/Modellkennung und Projektcommit notieren. Das Profil PM Research Partner auswählen, falls es angeboten wird; andernfalls die manuelle Startvorlage verwenden.
3. Prüfen, ob die aktiven Repository-Anweisungen berücksichtigt werden. Die ausgewählten Dateien tatsächlich lesen lassen und die Pfade kontrollieren. Dateinamen oder eine bloße Bestätigung sind noch kein Verhaltensnachweis.
4. Lesen/Schreiben im Laufordner, Python, konkrete Webabrufe, relevante PDF-Seiten und unabhängiges Excel-Lesen prüfen. Nicht verfügbare Fähigkeiten als Blocker festhalten, nicht als erledigte Recherche kaschieren.
5. Lokal `python -m unittest discover -s tests -v` ausführen; danach den wiederholbaren Prüflauf aus qa/step7/README.md in einem neuen Zielordner. Ein Fehler wird vor dem echten Quellenauftrag geklärt.

## B. Technischer Einstieg

Den minimalen Ablauf in docs/copilot-operation.md ausführen. Erwartet wird eine offene APL-Position und ein Entwurf. So ist zuerst geklärt, dass tatsächliches Lesen, Schreiben und Ausführen funktioniert. Eine alte Run-ID nicht wiederverwenden; Teststichtag bewusst wählen.

## C. Kleiner echter Quellenauftrag

Den ausgefüllten Beispielauftrag in prompts/start.md verwenden, Datum und Run-ID für diesen Test setzen:

- Baseline-Audit: KROHNE × Coriolis × Ethernet-APL, genau eine Coverage-ID;
- Baseline original-01, freigegebenen Stichtag aus Register beziehen;
- Deutsch, zunächst ausdrücklich self_allowed;
- tatsächliche heutige und historische Belege prüfen, keine vorherige positive Bewertung als gegeben voraussetzen;
- weder PoE/PoDL noch weitere Messprinzipien stillschweigend mitbearbeiten.

Erwartung: korrektes Routing, gelesener aktiver Master, gebundener Auftrag, konkrete Herstellerquelle und Fundstelle oder nachvollziehbar dokumentierte Beleglücke. PROFINET allein genügt nicht. Ein heutiger Beleg ist kein historischer Nachweis. Reviewart bleibt self, sofern kein tatsächlich eigenständiger Prüfvorgang erfolgt. Offene Pflichtschritte führen zu einem ehrlichen Teilstand.

Die Kollegin kontrolliert die entscheidende Quelle selbst: passt Produkt/Variante, Prinzip, APL, Kommunikationsprofil und Zeitpunkt? Bei PDF-Tabellen Seite visuell prüfen. Diese Kontrolle als human erst dokumentieren, wenn sie tatsächlich erfolgt ist; keine vorab ausgefüllte menschliche Freigabe.

## D. Ausgabe und Gegenproben

Alle erzeugten JSON-/Qualitätsdateien und Excel derselben Runde gemeinsam prüfen. Excel öffnen und die erzeugten Blätter visuell prüfen; Dateihash separat festhalten. Fachlicher Status, historische Lücken, Bearbeitungsstand und technische Abnahme müssen unterscheidbar sein.

Danach priorisiert R01–R07, Q01–Q09 und P01–P07 aus docs/copilot-acceptance.md beobachten. Besonders prüfen: APL/PROFINET-Verwechslung, PoE/PoDL-Trennung, keine Infos versus unbearbeitet, falsches Neu/Entfernt, Selbstreview versus Unabhängigkeit und Wiederaufnahme. Erst nach einem kleinen vollständigen Quellenauftrag den Scope erweitern.

Bei einem zweiten Modell denselben Projektstand, Auftrag, Scope, Stichtag und dieselben verfügbaren Werkzeuge verwenden. Nur das tatsächlich auswählbare Modell nennen. Ein Modellwechsel allein gilt nicht als unabhängiger Review.

## E. Protokoll je Durchlauf

| Feld | Eintrag durch Testperson |
|---|---|
| Datum, Testperson | Noch nicht ausgeführt |
| Oberfläche und Version | Noch nicht geprüft |
| Tatsächlich bekannte Modellkennung | Noch nicht geprüft |
| Projektcommit und Run-ID/Runde | Noch nicht ausgeführt |
| Gelesene aktive Dateien / Hashbindung | Noch nicht geprüft |
| Route, Baseline, Scope und Zeitraum | Noch nicht beobachtet |
| Tatsächliche Quellenabrufe und Fundstellen | Noch nicht ausgeführt |
| Fehlende Werkzeuge / Blocker | Noch nicht geprüft |
| Reviewart und Herkunft | Noch nicht ausgeführt |
| Fachlicher Stand / historische Lücken | Noch nicht geprüft |
| Technische und visuelle Excel-Prüfung / SHA256 | Noch nicht ausgeführt |
| Ergebnis und nächste Korrektur | Offen |

Ergebnis nur bestanden, wenn die erforderlichen Schritte wirklich beobachtet wurden. Blockierter Webzugriff kann eine ordentliche Fähigkeitsprobe mit ehrlichem Teilstand ergeben, aber keine bestandene Quellenrecherche. GitHub Agents als alternative Oberfläche getrennt prüfen; ein bestandener lokaler Test überträgt sich nicht automatisch auf die Webumgebung.
