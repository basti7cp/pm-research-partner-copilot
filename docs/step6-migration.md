# Schritt 6 – Änderungen und Migrationsentscheidungen

Stand: 2026-10-19. Umsetzung des in Schritt 4 freigegebenen Aufbaus; keine Änderung des Python-Datenvertrags oder der Reviewgrenzwerte.

| Bisher | Aktiver Zielpfad | Entscheidung |
|---|---|---|
| CustomGPT System Prompt | prompts/system.md | Projektsteuerung; keine behauptete Plattformpriorität |
| 00_Routing-Index.md | prompts/routing.json | eindeutige Route/Master/Technologien/Baseline-Kanal; kein neuer Klassifikator |
| zwei Ethernet-Master | prompts/masters/ethernet.md | einzige aktive Fachfassung auf Grundlage der quellenoptimierten Version |
| Verifikationsmaster | prompts/masters/verification.md | eigene Fachlogik; operative Import-/Exportgrenze ausdrücklich benannt; Strukturvalidierung ist vorhanden |
| CustomGPT-Einstieg | .github/copilot-instructions.md | kurzer, tatsächlich dateibezogener Einstieg |
| Agentenidee | .github/agents/research-partner.agent.md | ein Profil; Modell und vorhandene Werkzeuge erben, kein automatischer Mehragentenbetrieb |
| Secondbrain | knowledge/index.md | Übernahmestatus sichtbar; bisher nur lokale Lessons Learned registriert |
| alter Sprachplan | archiviert | freigegebene Regel Deutsch, Englisch explizit; keine automatische Spracherkennung eingeführt |
| alte Prompt-/Reviewrollen | strukturierte fachliche Prüfschritte | tatsächliche self/independent_ai/human-Herkunft; keine erfundenen Advisor-/Chairman-Freigaben |

## Fachliche Erhaltung und bewusste Grenzen

APL-Produktnachweis, unabhängiger Profilnachweis, PoE-/PoDL-Trennung, Claim-Fundstellen, Negativscope, 95-Schwelle, PDF-Sichtprüfung, historische Beleglage und konservative Deltas sind ausdrücklich erhalten. Verifikation behält direkte Kompatibilität, aktive/geführte Prüfung, dokumentiertes Ergebnis und eigene Kriterienprofile. Die gekürzten aktiven Fassungen streichen wiederholte Arbeitsanweisungen und fiktive Rollenspielabläufe; ihre fachlichen Prüfpunkte bleiben erhalten.

Die tatsächliche Excel-V1 erzeugt einen reduzierten Quellenauszug. Das vollständige JSON ist maßgeblich. Der ausführliche alte Evidence-Register- und Zellkommentarentwurf wird nicht als implementiert behauptet. Ebenso ist das Verifikations-Blattschema ein Ziel, kein vorhandener Exporter. Diese Grenzen wurden in den aktiven Mastern benannt, statt zusätzliche Excel-Funktionen in einem Promptschritt zu implementieren.

`archive/legacy/customgpt/provenance.json` enthält Herkunft und SHA256 der sechs unveränderten hochgeladenen Textdateien. Original-XLSX-Dateien und ihr Register bleiben unverändert. `Master Prompt.docx` und alte YAML-/CSV-Dateien sind historische Referenzen, keine aktive Route.

## Methodenentscheidungen

- Fortsetzung der bereits freigegebenen Zielstruktur aus Schritt 4; keine neue Architektur oder zusätzlichen Laufzeitmodule. Direkte Bearbeitung ohne zusätzliche Agenten wie für diesen Arbeitsstrang vereinbart.
- Referenzen auf Dateien sind explizite Leseaufträge, keine Garantie für Kontextaufnahme. Routing-Register wird durch den Agenten ausgewertet; der Python-Einstieg routet keine natürlichsprachlichen Aufträge.
- Keine zusätzliche AGENTS.md/CLAUDE.md-Fachkopie und keine oberflächenspezifischen Slash-Kommandos. Gemeinsamer Einstieg plus manuelle Startvorlagen genügen für V1.
- Agentenprofil ohne hardcodiertes Modell oder erfundene Werkzeugnamen. Ohne tools-Feld werden vorhandene Werkzeuge geerbt; Unternehmensrichtlinien und tatsächliche Berechtigungen gelten weiter.
- Die CLI prüft referenzierte Hashes, aber erzwingt keine vollständige Liste aller zu lesenden Regeln. Diese Vollständigkeit ist Teil des Start-/Enterprise-Tests, keine neue Softwaregarantie.
- Auftragsgebundene Regeln sind nach init unveränderlich. Die neue Anleitung benennt die derzeitige Grenze bei später veränderten Regeldateien ausdrücklich.
- Keine Remote-Änderung, kein Push/Merge und kein behaupteter Tenant-Test. Abnahme des Modellverhaltens bleibt Schritt 8; die Offline-Prüfung wird separat dokumentiert.

## Übergang zur nächsten Phase

Schritt 7 prüft die vorbereitete Gesamtinfrastruktur anhand von Beispielen und Gegenproben. Schritt 8 prüft nach Rückkehr der Mitarbeiterin die Enterprise-Oberfläche, tatsächlich verfügbare Werkzeuge und einen kleinen echten Quellenauftrag. Ein vollständiges Marktupdate folgt erst mit geeignetem Quellenzugriff und klarer fachlicher Baselinebehandlung. Die Verifikationspipeline ist ein späterer eigener Implementierungsschritt.

## Durchgeführte lokale Prüfung

81 bestehende Python-Tests bestanden. Zusätzlich 58 gezielte Offline-Prüfschritte: aktive Pfade/Links, eindeutige Master-/Baseline-Zuordnung, unveränderte Originalbytes, dokumentierten Minimalgenerator und CLI ausführen, offene APL-Position als Entwurf exportieren, Excel unabhängig lesen, Überschreiben und geänderte Instruktionsbytes blockieren sowie tatsächliche Verifikations-CLI-Unterstützung prüfen. Nachweise liegen in `docs/qa/`.

Die Gegenprobe zeigte: Verifikation unterstützt bereits `validate`; nur der Berichtsexport wird durch `E_ROUTE_NOT_IMPLEMENTED` blockiert. Die neuen Anweisungen und das Routing wurden entsprechend präzisiert. Kein Laufzeitcode wurde dafür geändert. Die Offline-Prüfungen bestätigen keine natürlichsprachliche Routentreue eines Modells; dafür bleiben die Enterprise-Szenarien offen.
