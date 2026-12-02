# DEV-01 – IST-Analyse Python-LLM-Infrastruktur

Stand 2026-12-02; untersuchte produktive Basis main 7d758a6438527f431418caef31d4f9b63e7fc8ef. Statische Code- und Dokumenteninspektion nach bestandener Phase-1-Regression. Keine neue Implementierung oder reale Recherche. Beobachtungen von Empfehlungen getrennt.

## 1. Architektur und tatsächlicher Datenfluss

1. Nutzerauftrag → Copilot/LLM liest .github/copilot-instructions.md, prompts/system.md, prompts/routing.json, genau einen Master, Katalog, Baseline-Register und weitere verbindliche Dokumente; Agentenprofil optional. Natürlichsprachliche Klassifikation und Auswahl erfolgen im LLM, nicht automatisch in Python.
2. LLM legt run.json an, dokumentiert Umfang, Stichtage, Sprache, Reviewpolicy, Ausführungskontext und tatsächlich gelesene instruction_refs samt SHA256. CLI context() prüft registrierte Baseline, Originalbytes, Kataloghash und aufgelistete Anweisungshashes. init erzeugt initialen Scope und bindet run.json mit init.receipt.json. Optionaler Legacy-Import erhält Original und liefert ungeprüfte Kandidaten.
3. LLM recherchiert tatsächlich verfügbare Quellen, dokumentiert searches, candidates, sources, evidence, criteria, coverage in research.json. Python hat keinen Web-/PDF-Rechercheagenten. Verträge prüfen IDs, Beziehungen, Scope und Datums-/Enum-Struktur, nicht tatsächliche Suchqualität.
4. freeze validiert und erzeugt neue Snapshot-/Receipt-Runde. Review durch LLM oder tatsächlich unabhängigen/human Reviewer erzeugt reviews/round-XXX.json. Python bindet Review an Snapshot, prüft die strukturierten Entscheidungen, policy, Belege, Widersprüche, Zeitbezug und leitet final ab.
5. validate --require-complete: 0 aktuelle Vollständigkeit nach vorhandenen Regeln, 1 technischer Fehler, 2 unvollständig. quality_report liefert Arbeitszustände, offene IDs, Suchfehler und historische Aufgaben. LLM entscheidet über konkrete nächste Schritte, schreibt Korrektur/Recherche in research.json, neue Freeze-/Reviewrunde. Kein automatischer Schleifencontroller. Offene historische Nachweise allein blockieren aktuelle Vollständigkeit nicht zwangsläufig.
6. build prüft erneut; vollständiger Export oder explizit erlaubter Teilstand. baseline_state, compare_final, report_metrics, build_excel, excel_layout, xlsx_writer erzeugen geprüfte Ableitungen. Output unveränderlich pro Runde; Manifest mit Hashes und separaten Freigabestufen. Unabhängige/visuelle Excel-Abnahme nicht automatisch durchgeführt.

## 2. Zuständigkeiten IST

| Aufgabe | LLM / Mensch | Python |
|---|---|---|
| Auftrag verstehen, Route wählen, Parameter klären | entscheidet | prüft explizite Run-Felder/Katalog-/Route-Konsistenz |
| Regeldateien tatsächlich lesen | verantwortlich | prüft nur eingetragene Hashes; kein Nachweis des Verstehens |
| Coverage-Scope | wählt und übergibt | bildet Soll-Kombinationen und validiert |
| Suche/Quellenabruf/PDF-Sichtprüfung | führt aus und dokumentiert | prüft strukturierte Einträge, Referenzen und deklarierte Checks |
| Fachclaim, Sicherheit, Suchadäquanz | bewertet und begründet | erzwingt zulässige strukturierte Bedingungen und Anker; keine eigenständige Beleginterpretation |
| Historie und Marktereignis | recherchiert/reviewt tatsächliche Aussagen | prüft Stichtags-/Intervallregeln und Belegzuordnung |
| Freigabe und Completion | liefert Entscheidungen, reagiert auf Befunde | leitet zulässigen Fach-/Arbeitsstatus ab und sperrt unvollständigen regulären Build |
| Wiederaufnahme | liest Zustand, legt nächste Runde an | prüft Hashes, verhindert Überschreiben |
| Delta, Kennzahlen, Excel | interpretiert und berichtet | berechnet deterministisch, exportiert, prüft technische Struktur |

## 3. Code- und Dokumentbefunde

- .github/copilot-instructions.md und Agentenprofil: LLM muss Dateien lesen und Fähigkeiten prüfen; Profil hat kein eigenes Tool-/Modell-Setup. prompts/start.md und resume.md verlangen Weiterarbeit, aber sind keine ausführbare Ablaufsteuerung. routing.json bezeichnet sich ausdrücklich als Register, nicht Klassifikator.
- scripts/run_pipeline.py context() Zeilen 28–51, execute() 119–201: Run bereits vor init vorhanden; nur init, import-legacy, freeze, validate, build. Keine automatische Auftragsanlage aus natürlicher Sprache, kein Tool-Dispatch, kein autonomer Research-Loop. Aufgelistete instruction_refs gehasht, aber scripts/contracts.py 67–71 verlangt Liste/Struktur und keine vollständige aktive Pflichtdateimenge; leere Liste ist nicht an dieser Stelle verboten. Technischer Testweg ohne Anweisungsrefs bewusst möglich; echte Recherche davon unterscheiden.
- scripts/contracts.py und review_state.py: vorhandene strukturelle Scope-, Referenz- und Review-Gates robust ausgebaut. review_state.py 315–352: aktuelle Coverage braucht dokumentierte nicht fehlgeschlagene Suche, aufgelöste aktuelle Fehlversuche, searched und geschlossene Entscheidungen. Semantische Qualität/ausreichende Suchbreite bleiben Revieweraufgabe (docs/workflow.md). Python kann nicht beweisen, dass eine URL wirklich geöffnet oder eine Reviewperson tatsächlich unabhängig war. source_weighting.py 103 ff. nutzt dokumentierte Checks, nicht externe Verifikation.
- validate gibt Bericht als Text aus, keine neue persistente maschinenlesbare Taskqueue. final/open_coverage/problems/report_metrics werden in build geschrieben; bei regulär blockiertem build liegt dieser Output noch nicht vor. Das LLM muss Exitcodes und Berichtsinhalt interpretieren. Bereits vorhandene IDs und historische Aufgaben sind Ausgangspunkt, keine Notwendigkeit, Gates neu zu erfinden.
- scripts/snapshots.py 13–33: Hashbindung und Überschreibschutz; keine automatische Langzeitarchivierung der Regelversionen (system.md). Geänderte Regeldatei kann Wiederaufnahme blockieren, ursprüngliche Version oder neuer Lauf erforderlich.
- scripts/run_pipeline.py 148: verification build blockiert; baseline registry beide legacy_unreviewed ohne normalized_path. Keine zugelassene Normalbaseline, keine automatische Promotion. Ethernet produktiv ausführbar, Verifikation nur strukturvalidierbar.
- README.md und docs/copilot-operation.md enthalten alte lokale Entwicklungs-/Enterprise-Aussagen; knowledge/index.md Stand 19.10.2026 beschreibt nur frühere Schritte. Historischer Kontext nicht automatisch aktuell; Konsolidierungsbedarf DEV-06. Keine Änderung dieser operativen Dateien in DEV-01.
- Phase-1-Tests: 407/193 auf main laut Screenshots; keine Aussagen über LLM-Treue, tatsächliche Web-/PDF-Tools im Enterprise-Tenant oder echte Marktbelege ableiten.

## 4. Priorisierte Entwicklungslücken (Vorschläge, nicht freigegebene Implementierung)

| ID | Befund | Zielschritt |
|---|---|---|
| G01 | LLM übersetzt Auftrag manuell in run.json, fehlende Pflichtreferenzen können strukturell zulässig sein | DEV-02 Auftragsdefinition / validierbarer Preflight, technische Testläufe ausdrücklich getrennt |
| G02 | Fähigkeiten, tatsächliches Quellenlesen, Reviewherkunft und Arbeitsbereich überwiegend durch Anweisungen gesteuert | DEV-03 technische Restriktionen wo möglich; Grenzen ehrlich protokollieren |
| G03 | Soll-Coverage vorhanden, aber Auswahl nächster offener Aufgaben, Recherchefortsetzung und Abbruch bleiben LLM-gesteuert | DEV-04 deterministische Arbeitsliste, Priorität APL, keine starre Suchquote |
| G04 | Exitcode/Textbericht statt dauerhaftem maschinenlesbarem Rückkanal bereits bei validate; LLM verarbeitet Befunde selbst | DEV-05 strukturierter Prüf-/Aufgabenrückkanal, kontrollierte Wiederholung, Fortschritt, Stopgründe |
| G05 | Wiederholte Anweisungen, ältere Doku/Index, Regelversionsbindung ohne automatisches Archiv | DEV-06 konsistente, priorisierte Promptstruktur; alte Runs nicht umschreiben |
| G06 | Tatsächliche Enterprise- und Marktqualität nicht durch lokale Tests erwiesen | Phase 3, keine neue reale Recherche in DEV |

## 5. Zielrichtung zur Diskussion

Python soll den deterministischen Teil der Orchestrierung übernehmen: Auftrag prüfen, Sollumfang erzeugen, offenen Arbeitsstand strukturiert berechnen und nächste Aufgaben bereitstellen. LLM bleibt zuständig für semantisches Verstehen, tatsächliche Recherche, Quelleninterpretation und dokumentierten fachlichen Review. Python darf nicht aus einer Modellbehauptung eine unabhängig verifizierte Quelle machen. Keine neuen Gates abschwächen, keine LLM-Rollen als unabhängige Prüfer ausgeben. Kein neuer externer Dienst/LLM-API/Framework vorausgesetzt. Genaue Schnittstellen und zulässige Schreibbereiche erst DEV-02 bis DEV-06 entscheiden.

DEV-01: initiale IST-Analyse dokumentiert, Nutzerreview offen. Nächster Schritt nach Freigabe DEV-02; keine produktive Implementierung oder Enterprise-Änderung im Rahmen dieses Auftrags.
