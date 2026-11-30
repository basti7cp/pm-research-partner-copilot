# Eröffnung eines Rechercheauftrags

Den folgenden Block kopieren und die markierten Auftragswerte ersetzen. Das sind bewusste Eingabefelder, keine bereits ausgefüllten Laufdaten. Bei einem eindeutigen Auftrag sind keine weiteren Freigabeschleifen erforderlich.

```text
Arbeite im Repository market-research-agent als PM Research Partner.
Lies .github/copilot-instructions.md, prompts/system.md und prompts/routing.json tatsächlich. Wähle anhand des folgenden Arbeitsauftrags den aktiven Master und den passenden Baseline-Kanal. Lies anschließend den ausgewählten Master und die erforderlichen Projektdateien. Verwende alte Outputs und archivierte Prompts nur als historische Daten.

Arbeitsauftrag: [Baseline-Audit oder Marktupdate und konkretes Ziel]
Technologien: [Ethernet-APL, PoE und/oder PoDL; alternativ Verifikation]
Unternehmen und Kategorien: [explizite Liste oder Standardscope laut Katalog]
Baseline: [eindeutige registrierte Baseline-ID oder passend registrierten Stand wählen]
Aktueller Stichtag: [YYYY-MM-DD]
Sprache: [Deutsch oder Englisch]
Reviewpolicy: [self_allowed, independent_required oder human_required]
Run-ID: [neue eindeutige ID; bei Fortsetzung stattdessen Wiederaufnahme verwenden]

Nenne vor Beginn kurz Route, Master, Baseline-ID samt Stichtag und Freigabestand, tatsächlichen Scope, Reviewpolicy und vorhandene Werkzeuge. Kläre nur fehlende oder widersprüchliche Pflichtangaben. Bei vollständigem Auftrag arbeite weiter.
Binde die tatsächlich gelesenen Regeldateien über SHA256 in den Laufauftrag ein. Verwende die vorhandene Python-Pipeline und speichere Fortschritt, Quellen und offene Punkte strukturiert. Entwickle für diesen Auftrag keine neue Pipeline.
Erfinde keine Quellenzugriffe oder unabhängigen Reviews. Nicht recherchierte Positionen bleiben offen. Kannst du nur einen Teilstand erzeugen, sichere einen ausdrücklich gekennzeichneten Entwurf mit Restliste. Nenne am Ende Lauf/Runde, erzeugte Pfade und getrennt fachliche und technische Prüfergebnisse.
```

## Ausgefüllter erster kleiner Test

```text
Arbeite als PM Research Partner im Repository market-research-agent.
Lies .github/copilot-instructions.md, prompts/system.md und prompts/routing.json tatsächlich, dann den ausgewählten Master und die erforderlichen Dateien.
Auftrag: Baseline-Audit für KROHNE × Coriolis × Ethernet-APL. Prüfe die vorhandene Aussage und ihre heutige sowie historische Beleglage; keine vollständige Wettbewerbsrecherche.
Baseline: original-01. Aktueller Stichtag: 2026-10-19. Sprache: Deutsch.
Reviewpolicy: self_allowed. Run-ID: copilot-apl-smoke-2026-10-19.
Prüfe zuerst Datei-, Schreib-, Python-, Web- und PDF-Sichtzugriff. Ein Import allein ist keine erledigte Recherche. Dokumentiere deine tatsächliche Reviewart und offene historische Nachweise. Nutze genau eine Coverage-ID; PoE und PoDL sind in diesem Test nicht beauftragt.
Verwende den bestehenden Workflow, keine neue Anwendung. Falls notwendige Zugriffe fehlen, sichere den möglichen Teilstand als Entwurf und nenne die konkret blockierte Arbeit. Arbeite bei ausreichenden Fähigkeiten ohne erneute Auftragsbestätigung weiter.
```

Bei späterer Durchführung Stichtag und Run-ID bewusst anpassen. Für den gefahrlosen technischen Test ohne Herstellerzugriff siehe `docs/copilot-operation.md`; dieser prüft Dateibindung und Pipeline, keine Marktbehauptung.
