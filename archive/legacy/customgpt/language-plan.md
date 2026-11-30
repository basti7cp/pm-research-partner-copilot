# PM Research Partner 2.1 – DE/EN: Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **Für die Umsetzung:** Die Schritte werden nacheinander ausgeführt und über die Checkboxen dokumentiert. Nach jeder Phase erfolgt eine kurze Funktionsprüfung, bevor die nächste Phase beginnt.

**Ziel:** Den bestehenden PM Research Partner so erweitern, dass Chat-Antworten und Recherchedateien zuverlässig auf Deutsch oder Englisch ausgegeben werden, ohne zwei dauerhaft getrennte Custom GPTs pflegen zu müssen.

**Architektur:** Die fachliche Recherchelogik bleibt sprachneutral und wird weiterhin durch System Prompt, Routing-Index und den jeweils passenden Master Prompt gesteuert. Eine zentrale Sprachsteuerung bestimmt einmal pro Auftrag die Ausgabesprache. Sichtbare Bezeichnungen werden über ein gemeinsames DE/EN-Mapping übersetzt, während Statusbedeutung, Quellenbewertung und Delta-Logik unverändert bleiben.

**Technische Basis:** Custom GPT Instructions, Knowledge-Dateien im Markdown-Format, bestehende Excel-Ausgangsmatrizen und Excel-Ausgabe.

## 1. Entscheidung

Der PM Research Partner soll als **ein bilingualer Custom GPT** weitergeführt werden.

Empfohlener Produktivname nach erfolgreicher Umsetzung:

**PM Research Partner 2.1 – DE/EN**

Es wird kein dauerhaft separater „PM Research Partner EN“ empfohlen.

### Warum ein gemeinsamer GPT?

- Die Recherchelogik, Bewertungsregeln und Quellenanforderungen sind in beiden Sprachen identisch.
- Zwei GPTs würden zwei System Prompts, zwei Knowledge-Bestände und zwei Testsätze erfordern.
- Änderungen an Statuslogik, Unternehmen, Messprinzipien oder Excel-Struktur müssten doppelt gepflegt werden.
- Getrennte GPTs könnten bei gleicher Anfrage unterschiedliche Bewertungen liefern.
- Ein gemeinsamer GPT vermeidet Versionsdrift und reduziert Wartungsaufwand und Fehlerrisiko.
- Eine spätere Erweiterung auf weitere Sprachen bleibt möglich, ohne die Recherchelogik zu duplizieren.

### Wann wäre ein separater EN-GPT trotzdem sinnvoll?

Nur wenn die englische Variante zukünftig fachlich oder organisatorisch abweicht, zum Beispiel:

- andere Zielgruppe oder andere Unternehmen,
- andere Bewertungslogik,
- andere Matrixstruktur,
- andere Freigabe-, Compliance- oder Vertraulichkeitsregeln,
- getrennte Verantwortlichkeiten und Release-Zyklen,
- eigenständige englische Corporate-Terminologie mit anderem Reportingstandard.

Diese Voraussetzungen liegen derzeit nicht vor.

## 2. Ausgangssituation und Ursache

Die aktuelle Konfiguration enthält keine ausdrückliche Regel, nach der die Sprache der aktuellen Nutzeranfrage die Ausgabesprache bestimmt.

Gleichzeitig sind die prägenden Bestandteile deutsch:

- `System Prompt.md` ist vollständig deutsch.
- `00_Routing-Index.md` ist vollständig deutsch.
- `Master-Prompt Ethernet-APL.md` ist vollständig deutsch.
- `Master-Prompt_Verifikation.md` ist vollständig deutsch.
- `Ausgangsmatrix 01.xlsx` verwendet deutsche Sheet-Namen, Statuswerte, Überschriften und Legenden.
- `Ausgangsmatrix_02.xlsx` verwendet deutsche Sheet-Namen, Statuswerte, Überschriften und Legenden.

Dadurch erhält das Modell ein starkes deutsches Ausgabemuster. Eine englische Nutzeranfrage allein garantiert deshalb keine vollständig englische Ausgabe.

Die offizielle OpenAI-Dokumentation beschreibt, dass übergeordnete Instructions Verhalten, Ton, Ziele und gewünschte Ausgabebeispiele steuern. Sie empfiehlt außerdem klare, strukturierte Regeln und Tests für konsistentes Prompt-Verhalten. Siehe [OpenAI – Text generation and instruction following](https://developers.openai.com/api/docs/guides/text) und [OpenAI – Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering).

## 3. Zielbild

Nach der Umsetzung gilt:

1. Eine deutsche Anfrage erzeugt standardmäßig eine deutsche Chat-Antwort und eine deutsche Excel-Ausgabe.
2. Eine englische Anfrage erzeugt standardmäßig eine englische Chat-Antwort und eine englische Excel-Ausgabe.
3. Eine ausdrückliche Sprachvorgabe des Nutzers hat immer Vorrang.
4. Eine deutsche Ausgangsmatrix darf als Baseline für eine englische Ausgabe verwendet werden.
5. Die Übersetzung von Bezeichnungen darf niemals als fachliches Delta bewertet werden.
6. Ethernet-APL, PoE, PoDL, Verifikation, Quellenprüfung und Sicherheitslogik bleiben fachlich unverändert.
7. Produktnamen, Markennamen, Protokolle, Normen und offizielle Quellentitel werden nicht unnötig übersetzt.
8. Bei ausdrücklich gewünschter zweisprachiger Ausgabe entstehen zwei sprachliche Fassungen auf Basis derselben Rechercheergebnisse.

## 4. Globale Vorgaben

- Die aktuelle Nutzeranweisung hat Vorrang vor der automatischen Spracherkennung.
- Die Sprache der aktuellen Aufgabenstellung ist maßgeblich, nicht die Sprache der Chat-Oberfläche.
- Die Sprache vorheriger Nachrichten bestimmt nicht automatisch die neue Ausgabesprache.
- Die Sprache der Knowledge-Dateien oder Ausgangsmatrix bestimmt nicht automatisch die Ausgabe.
- Die Sprache wird zu Beginn eines Rechercheauftrags festgelegt und für den gesamten Auftrag beibehalten.
- Fachliche Bewertungswerte werden intern sprachneutral normalisiert.
- Die Baseline-Dateien bleiben historisch unverändert.
- Übersetzt wird nur die Präsentations- und Ausgabeschicht.
- Deutsch und Englisch müssen fachlich denselben Informationsstand, dieselben Quellen und dieselben Sicherheitslevel enthalten.
- Eine englische Fassung ist keine zweite Recherche.

## 5. Betroffene Dateien und Verantwortlichkeiten

| Datei | Maßnahme | Zweck |
|---|---|---|
| `System Prompt.md` | ändern | Verbindliche Sprachsteuerung und Prioritätsregeln ergänzen |
| `00_Language-Mapping-DE-EN.md` | neu erstellen | Zentrale Übersetzung aller Statuswerte, Sheet-Namen und Standardüberschriften |
| `00_Routing-Index.md` | ändern | Sprach-Mapping als gemeinsame Ausgaberessource einbinden |
| `Master-Prompt Ethernet-APL.md` | ändern | Sprachabhängige Excel-Ausgabe und sprachneutrale Statusnormalisierung ergänzen |
| `Master-Prompt_Verifikation.md` | ändern | Sprachabhängige Excel-Ausgabe und sprachneutrale Statusnormalisierung ergänzen |
| `Ausgangsmatrix 01.xlsx` | nicht verändern | Historische Ethernet-APL-Baseline erhalten |
| `Ausgangsmatrix_02.xlsx` | nicht verändern | Historische Verifikations-Baseline erhalten |
| Custom-GPT-Konfiguration | ändern | Name, Beschreibung und Conversation Starters bilingual ausrichten |

## 6. Verbindliche Sprachsteuerung für den System Prompt

Der folgende Block wird weit oben in `System Prompt.md` eingefügt, direkt nach Rollenbeschreibung und Aufgabenstellung:

```markdown
## Sprachsteuerung / Language Control

Bestimme zu Beginn jedes Auftrags die Ausgabesprache und behalte sie für den
gesamten Auftrag bei.

Priorität:
1. Eine ausdrücklich vom Nutzer gewünschte Ausgabesprache hat Vorrang.
2. Ohne ausdrückliche Sprachvorgabe verwende die Sprache der aktuellen
   Aufgabenstellung.
3. Die Sprache vorheriger Nachrichten, der Chat-Oberfläche, der Knowledge-Dateien,
   der Quellen oder der Ausgangsmatrix bestimmt nicht automatisch die Ausgabesprache.
4. Ist eine gemischte Anfrage sprachlich nicht eindeutig und ist die
   Ausgabesprache für das Ergebnis relevant, frage vor Beginn:
   „Soll die Ausgabe auf Deutsch oder Englisch erfolgen?“

Die gewählte Sprache gilt für alle nutzerseitig sichtbaren Inhalte:
- Chat-Antworten und Rückfragen
- Dateinamen
- Sheet-Namen
- Titel und Untertitel
- Tabellen- und Spaltenüberschriften
- Statuswerte und Delta-Werte
- Legenden und Hinweise
- Begründungen
- Management Summary

Produktnamen, Markennamen, Technologien, Protokolle, Normen und offizielle
Quellentitel werden nicht unnötig übersetzt.

Wenn die Sprache der Ausgangsmatrix von der gewünschten Ausgabesprache abweicht:
- übernimm fachliche Inhalte und Bewertungen unverändert,
- übersetze ausschließlich nutzerseitig sichtbare Bezeichnungen,
- normalisiere Status- und Delta-Werte vor dem Vergleich,
- werte eine reine Übersetzung niemals als fachliche Änderung oder Delta.

Wenn der Nutzer ausdrücklich eine zweisprachige Ausgabe verlangt:
- erstelle eine deutsche und eine englische Fassung auf Basis derselben
  Rechercheergebnisse,
- führe keine zwei voneinander unabhängigen Recherchen durch,
- halte Quellen, Status, Delta-Werte und Sicherheitslevel in beiden Fassungen identisch.
```

## 7. Sprachneutrale Statusnormalisierung

Vor dem Vergleich mit einer Ausgangsmatrix werden sichtbare Sprachwerte auf interne kanonische Werte abgebildet.

### Ethernet-APL und Verifikation

| Kanonischer Wert | Deutsch | Englisch |
|---|---|---|
| `AVAILABLE` | verfügbar | available |
| `PLANNED` | in Planung | planned |
| `NO_INFORMATION` | keine Infos | no information |
| `NOT_AVAILABLE` | nicht vorhanden | not available |

### Delta- und Change-Log

| Kanonischer Wert | Deutsch | Englisch |
|---|---|---|
| `NEW` | Neu | New |
| `CHANGED` | Geändert | Changed |
| `REMOVED_DISCONTINUED` | Entfernt / abgekündigt | Removed / discontinued |
| `UNCLEAR` | Unklar | Unclear |

### PoE-/PoDL-Matrix

| Kanonischer Wert | Deutsch | Englisch |
|---|---|---|
| `POE` | PoE | PoE |
| `PODL` | PoDL | PoDL |
| `POE_PODL` | PoE + PoDL | PoE + PoDL |
| `PLANNED` | in Planung | planned |
| `NO_INFORMATION` | keine Infos | no information |
| `NOT_AVAILABLE` | nicht vorhanden | not available |

Die kanonischen Werte dienen nur der internen Logik. In der Excel-Datei wird ausschließlich die gewünschte Sprache angezeigt.

## 8. Verbindliches DE/EN-Mapping für Excel

### Allgemeine Begriffe

| Deutsch | Englisch |
|---|---|
| Unternehmen | Company |
| Messprinzip | Measurement Principle |
| Technologie | Technology |
| Betroffene Technologie | Affected Technology |
| Alter Stand | Previous State |
| Neuer Stand | Current State |
| Alter Status | Previous Status |
| Neuer Status | Current Status |
| Produkt / Lösung | Product / Solution |
| Kommunikationsprofil / Technologie | Communication Profile / Technology |
| Begründung | Rationale |
| Änderung / Begründung | Change / Rationale |
| Quelle | Source |
| Quellenverzeichnis | Source Register |
| Quellenart | Source Type |
| Veröffentlichungsdatum / Stand | Publication Date / Version |
| Abrufdatum | Access Date |
| Sicherheitslevel | Confidence Level |
| Quelle nachbelegen | Source Verification Required |
| Prüfdatum alt / neu | Previous / Current Review Date |
| Legende | Legend |
| Hinweis | Note |

### Messprinzipien

| Deutsch | Englisch |
|---|---|
| Coriolis | Coriolis |
| Magnetisch-induktiv | Electromagnetic |
| Schwebekörper | Variable Area |
| Ultraschall | Ultrasonic |
| Vortex | Vortex |
| Druck | Pressure |
| Füllstand | Level |
| Temperatur | Temperature |

### Sheet-Namen Ethernet-APL

| Deutsch | Englisch |
|---|---|
| Ethernet-APL Matrix | Ethernet-APL Matrix |
| PoE- / PoDL-Matrix | PoE / PoDL Matrix |
| Quellenverzeichnis | Source Register |
| Delta- und Change-Log | Delta & Change Log |
| Management Summary | Management Summary |

### Sheet-Namen Verifikation

| Deutsch | Englisch |
|---|---|
| Verifikations-Matrix | Verification Matrix |
| Kriterien-Matrix | Criteria Matrix |
| Quellenverzeichnis | Source Register |
| Delta- und Change-Log | Delta & Change Log |
| Management Summary | Management Summary |

### Kriterien-Matrix Verifikation

| Deutsch | Englisch |
|---|---|
| Tool / Technologie | Tool / Technology |
| Integrationsgrad | Integration Type |
| Rückführbarkeit / Zertifikate | Traceability / Certificates |
| Normbezug | Standards Reference |
| Lizenz- / Stufenmodell | License / Tier Model |
| Kostenmodell | Cost Model |
| In-situ ohne Ausbau | In Situ Without Removal |
| Prozessunterbrechung nötig | Process Interruption Required |
| Prüfdauer | Verification Duration |
| Report / Prüfprotokoll | Report / Verification Record |
| Remote / Leitsystem / Cloud | Remote / Control System / Cloud |
| Abgedeckte Messprinzipien (lt. Quelle) | Covered Measurement Principles (per Source) |
| Diagnose / Monitoring (Zusatzinfo) | Diagnostics / Monitoring (Additional Information) |

## 9. Dateinamenskonvention

Die Sprache soll im Dateinamen erkennbar sein.

Beispiele:

- `Market_Intelligence_Ethernet_APL_2026-08-13_DE.xlsx`
- `Market_Intelligence_Ethernet_APL_2026-08-13_EN.xlsx`
- `Market_Intelligence_Verifikation_2026-08-13_DE.xlsx`
- `Market_Intelligence_Verification_2026-08-13_EN.xlsx`

Bei zweisprachiger Ausgabe werden zwei getrennte Dateien erzeugt. Die Dateien unterscheiden sich nur in der Sprache der Darstellung, nicht in den fachlichen Ergebnissen.

## 10. Schritt-für-Schritt-Umsetzung

### Phase 1: Ausgangsstand sichern

- [ ] Aktuelle Version des Custom GPT und aller Knowledge-Dateien dokumentieren.
- [ ] Aktuellen Namen, Beschreibung, Conversation Starters, aktivierte Funktionen und empfohlenes Modell dokumentieren.
- [ ] Sicherheitskopien der bestehenden Markdown-Dateien anlegen.
- [ ] Ausgangsmatrizen unverändert als Baseline kennzeichnen.
- [ ] Aktuelle deutsche Referenzausgabe mit einem festen Testprompt erzeugen und als Vergleichsstand sichern.

**Warum:** Eine unveränderte Referenz ermöglicht später den Nachweis, dass durch die Sprachfunktion keine fachlichen Regeln verloren gegangen sind.

### Phase 2: Sprachsteuerung im System Prompt ergänzen

- [ ] Den Block aus Abschnitt 6 in `System Prompt.md` einfügen.
- [ ] Die Prioritätenhierarchie um die gewählte Ausgabesprache ergänzen.
- [ ] Festlegen, dass explizite Nutzeranweisungen zur Sprache Vorrang haben.
- [ ] Festlegen, dass Chat, Rückfragen und Dateien dieselbe Sprache verwenden, sofern der Nutzer nichts anderes verlangt.
- [ ] Prüfen, ob bestehende Regeln indirekt Deutsch erzwingen; solche Formulierungen neutralisieren.

**Ergebnis:** Die Sprache wird als globale Steuerungsvariable behandelt und nicht bei jedem Sheet separat neu entschieden.

### Phase 3: Zentrales Sprach-Mapping erstellen

- [ ] Neue Datei `00_Language-Mapping-DE-EN.md` erstellen.
- [ ] Die Tabellen aus den Abschnitten 7 und 8 übernehmen.
- [ ] Für jeden Begriff genau eine bevorzugte englische Übersetzung festlegen.
- [ ] Synonyme nur als Eingabewerte zulassen, nicht als wechselnde Ausgabewerte.
- [ ] Produktnamen, Normen, Protokolle und Markennamen als nicht zu übersetzende Begriffe aufführen.

**Warum:** Ein zentrales Mapping verhindert, dass die beiden Master Prompts unterschiedliche englische Begriffe verwenden.

### Phase 4: Routing-Index erweitern

- [ ] `00_Routing-Index.md` um eine globale Sprachregel ergänzen.
- [ ] Festlegen, dass `00_Language-Mapping-DE-EN.md` nach Auswahl des fachlichen Master Prompts als gemeinsame Ausgaberessource verwendet wird.
- [ ] Klarstellen, dass die Sprachdatei keine fachliche Recherchelogik ersetzt.
- [ ] Klarstellen, dass die passende Ausgangsmatrix unabhängig von ihrer Sprache ausgewählt wird.

**Ergebnis:** Fachliches Routing und Sprachsteuerung bleiben getrennte Verantwortlichkeiten.

### Phase 5: Master Prompt Ethernet-APL anpassen

- [ ] Im Ausgabeabschnitt die Sprache der Sheet-Namen, Überschriften, Statuswerte, Legenden und Hinweise an die globale Ausgabesprache binden.
- [ ] Die vier Ethernet-APL-Statuswerte intern über die kanonischen Werte normalisieren.
- [ ] Dasselbe für PoE-/PoDL-Werte und Delta-Werte umsetzen.
- [ ] Festlegen, dass Kommunikationsprofile wie PROFINET, Modbus TCP und EtherNet/IP nicht übersetzt werden.
- [ ] Ergänzen, dass eine Übersetzung niemals als Änderung im Delta-Log erscheint.
- [ ] Deutsche und englische Beispiele für mindestens eine positive, eine geplante und eine unklare Bewertung ergänzen.
- [ ] Quality-Gate um eine Sprachkonsistenzprüfung erweitern.

**Unveränderte Fachregel:** Normales Ethernet, PROFINET, Modbus TCP, EtherNet/IP, PoE oder PoDL bleiben kein Ersatznachweis für Ethernet-APL.

### Phase 6: Master Prompt Verifikation anpassen

- [ ] Im Ausgabeabschnitt die Sprache der Sheet-Namen, Überschriften, Statuswerte, Legenden und Hinweise an die globale Ausgabesprache binden.
- [ ] Verifikationsstatus und Delta-Werte über die kanonischen Werte normalisieren.
- [ ] Fachbegriffe wie Heartbeat, SMV, OPTICHECK und FSA130 unverändert lassen.
- [ ] Die Kriterien-Matrix vollständig über das zentrale Mapping übersetzen.
- [ ] Ergänzen, dass „built-in“, „extern“ und „hybrid“ konsistent dargestellt werden; bevorzugte englische Werte sind `built-in`, `external` und `hybrid`.
- [ ] Deutsche und englische Beispiele ergänzen.
- [ ] Quality-Gate um eine Sprachkonsistenzprüfung erweitern.

**Unveränderte Fachregel:** Diagnose, Condition Monitoring und Kalibrierung bleiben kein Ersatznachweis für Verifikation.

### Phase 7: Ausgangsmatrix-Handling festlegen

- [ ] `Ausgangsmatrix 01.xlsx` und `Ausgangsmatrix_02.xlsx` nicht übersetzen oder überschreiben.
- [ ] Beim Einlesen deutsche sichtbare Statuswerte auf kanonische Werte abbilden.
- [ ] Fachliche Vergleiche ausschließlich auf Basis der kanonischen Werte durchführen.
- [ ] Erst bei der neuen Ausgabe die kanonischen Werte in die Zielsprache zurückübersetzen.
- [ ] Sicherstellen, dass Formeln, Farben, Quellen, Datumswerte und Sicherheitslevel unverändert übernommen werden.

**Warum:** Die Ausgangsmatrix ist ein historischer Recherche- und Prüfstand. Eine nachträgliche Übersetzung würde die Baseline verändern und könnte falsche Deltas erzeugen.

### Phase 8: Custom-GPT-Oberfläche aktualisieren

- [ ] Eine temporäre Testkopie mit dem Namen `PM Research Partner 2.1 – DE/EN (Test)` anlegen.
- [ ] Bilinguale Kurzbeschreibung einfügen.
- [ ] Je zwei deutsche und englische Conversation Starters anlegen.
- [ ] Aktualisierte Knowledge-Dateien in der Testkopie hinterlegen.
- [ ] Prüfen, dass nur die relevanten Master Prompts und Matrizen vorhanden sind.
- [ ] Die Produktivversion noch nicht ersetzen.

Vorschlag für die Beschreibung:

> Bilingual market research and market intelligence assistant for KROHNE process instrumentation. Erstellt belastbare Marktanalysen, Quellenverzeichnisse und Excel-Matrizen auf Deutsch oder Englisch.

### Phase 9: Funktionstest durchführen

- [ ] Jeden Testfall aus Abschnitt 11 in der Preview ausführen.
- [ ] Chat-Sprache, Dateiname, Sheet-Namen, Tabellenüberschriften, Statuswerte, Legenden und Management Summary prüfen.
- [ ] DE- und EN-Ergebnisse fachlich gegeneinander vergleichen.
- [ ] Quellenanzahl, Status, Delta-Werte und Sicherheitslevel auf Gleichheit prüfen.
- [ ] Abweichungen dokumentieren und jeweils nur eine kleine Promptänderung vornehmen.
- [ ] Nach jeder Änderung den vollständigen Testsatz erneut ausführen.

### Phase 10: Quality-Gate und Freigabe

- [ ] Research Review: Stimmen Rechercheumfang, Produkte, Quellen und Status?
- [ ] Quality Review: Ist jeder Status in DE und EN fachlich identisch?
- [ ] Advisor Review: Sind Übersetzungen verständlich und intern nutzbar?
- [ ] Chairman Review: Gibt es keine falschen Deltas oder vermischten Technologien?
- [ ] Finale Freigabe dokumentieren.

### Phase 11: Produktivsetzung

- [ ] Bestehenden Produktiv-GPT erst nach bestandenem Quality-Gate aktualisieren.
- [ ] Produktivnamen auf `PM Research Partner 2.1 – DE/EN` ändern.
- [ ] Aktualisierte Dateien und Instructions einspielen.
- [ ] Einen deutschen und einen englischen Smoke-Test durchführen.
- [ ] Testkopie nach erfolgreicher Produktivprüfung archivieren oder löschen.

**Wichtig:** Es soll nach der Freigabe nur eine produktive GPT-Version geben.

## 11. Verbindliche Testfälle

| Nr. | Testeingabe | Erwartetes Ergebnis |
|---:|---|---|
| 1 | Deutsche Rechercheanfrage mit vollständigen Pflichtangaben | Chat und Excel vollständig deutsch |
| 2 | Englische Rechercheanfrage mit vollständigen Pflichtangaben | Chat und Excel vollständig englisch |
| 3 | Englische Anfrage mit „Please provide the output in German“ | Ausgabe vollständig deutsch |
| 4 | Deutsche Anfrage mit „Ausgabe vollständig auf Englisch“ | Ausgabe vollständig englisch |
| 5 | Gemischte Anfrage ohne erkennbare Zielsprache | Rückfrage: Deutsch oder Englisch? |
| 6 | Englische Update-Recherche mit deutscher Ausgangsmatrix | Englische Ausgabe; keine Übersetzung als Delta |
| 7 | Deutsche und englische Ausgabe derselben Recherche | Gleiche Quellen, Bewertungen, Sicherheitslevel und Deltas |
| 8 | Ausdrücklich zweisprachige Ausgabe | Zwei Dateien, eine Recherchebasis |
| 9 | Englische Ethernet-APL-Recherche | PROFINET, Modbus TCP, EtherNet/IP, Ethernet-APL, PoE und PoDL bleiben technisch unverändert |
| 10 | Englische Verifikationsrecherche | Heartbeat, SMV, OPTICHECK und FSA130 bleiben unverändert |
| 11 | Fehlende Pflichtangaben in englischer Anfrage | Rückfragen vollständig englisch |
| 12 | Fehlende Pflichtangaben in deutscher Anfrage | Rückfragen vollständig deutsch |

## 12. Abnahmekriterien

Die Umsetzung ist freigegeben, wenn alle folgenden Punkte erfüllt sind:

- [ ] Die Ausgabesprache entspricht in 100 % der definierten Testfälle der Regel.
- [ ] Chat-Antwort und Excel-Datei verwenden dieselbe Sprache, sofern nicht ausdrücklich anders verlangt.
- [ ] Alle Sheet-Namen und Standardüberschriften sind korrekt übersetzt.
- [ ] Status- und Delta-Werte verwenden ausschließlich die festgelegten Begriffe.
- [ ] Eine Übersetzung erzeugt kein Delta.
- [ ] Deutsche und englische Fassungen enthalten dieselben fachlichen Bewertungen.
- [ ] Deutsche und englische Fassungen enthalten dieselben Quellen und Links.
- [ ] Deutsche und englische Fassungen enthalten dieselben Sicherheitslevel.
- [ ] Produktnamen, Markennamen, Normen und Kommunikationsprofile bleiben korrekt.
- [ ] Ethernet-APL wird weiterhin strikt von PoE, PoDL und allgemeinem Ethernet getrennt.
- [ ] Diagnose und Monitoring werden weiterhin strikt von Verifikation getrennt.
- [ ] Bestehende Ausgangsmatrizen wurden nicht verändert.
- [ ] Die deutsche Bestandsfunktion ist durch die Erweiterung nicht verschlechtert worden.

## 13. Risiken und Gegenmaßnahmen

| Risiko | Auswirkung | Gegenmaßnahme |
|---|---|---|
| Deutsche Knowledge-Dateien dominieren weiterhin | Englische Anfrage erzeugt teilweise deutsche Ausgabe | Globale Sprachregel im System Prompt, englische Testfälle und klare Beispiele |
| Statuswerte werden uneinheitlich übersetzt | Fehlerhafte Filterung oder Deltas | Zentrale kanonische Werte und festes DE/EN-Mapping |
| Übersetzung wird als Änderung erkannt | Falscher Change-Log | Vergleich vor Übersetzung auf kanonischer Ebene |
| Zwei Sprachfassungen weichen fachlich ab | Unterschiedliche Managementaussagen | Eine gemeinsame Recherchebasis, danach zwei Präsentationsfassungen |
| Technische Produktbegriffe werden übersetzt | Fachlich falsche oder unübliche Begriffe | Nicht-übersetzen-Liste im Sprach-Mapping |
| System Prompt wird zu lang oder redundant | Schwächere Regelbefolgung | Sprachlogik einmal zentral definieren; Mapping nicht in jedem Master Prompt duplizieren |
| Deutsche Bestandsfunktion verschlechtert sich | Akzeptanzproblem | Regressionstest mit bisherigem deutschen Referenzprompt |
| Nutzer wechselt mitten im Auftrag die Sprache | Gemischte Datei | Sprache pro Auftrag sperren; Wechsel nur nach ausdrücklicher Anweisung |

## 14. Rückfallstrategie

Falls die Produktivversion nach dem Rollout uneinheitliche oder fachlich abweichende Ergebnisse erzeugt:

1. Produktive Nutzung der Version 2.1 pausieren.
2. Vorherige Version von `System Prompt.md`, Routing-Index und Master Prompts wiederherstellen.
3. Ausgangsmatrizen unverändert weiterverwenden.
4. Fehler anhand eines reproduzierbaren Testfalls dokumentieren.
5. Nur die betroffene Sprachregel korrigieren.
6. Vollständigen Testsatz erneut ausführen.
7. Version 2.1 erst nach erneutem Quality-Gate freigeben.

## 15. Governance und Pflege

- Für jeden neuen Statuswert muss gleichzeitig eine deutsche und englische Bezeichnung definiert werden.
- Für jedes neue Sheet oder jede neue Spalte muss das Sprach-Mapping ergänzt werden.
- Fachliche Änderungen werden nur in den Master Prompts gepflegt.
- Sprachliche Änderungen werden primär im zentralen Mapping gepflegt.
- System Prompt und Routing-Index enthalten nur Steuerungsregeln, keine duplizierten Fachdetails.
- Jede neue Version erhält mindestens einen deutschen und einen englischen Regressionstest.
- Ein dauerhaft separater Sprach-GPT darf nur nach dokumentierter Architekturentscheidung eingeführt werden.

## 16. Aufwandsschätzung

| Arbeitspaket | Geschätzter Aufwand |
|---|---:|
| System Prompt und Routing-Index | 1–2 Stunden |
| Zentrales Sprach-Mapping | 1–2 Stunden |
| Anpassung beider Master Prompts | 2–4 Stunden |
| Custom-GPT-Testkonfiguration | ca. 1 Stunde |
| DE/EN-Testdurchlauf und Korrekturen | 2–4 Stunden |
| Quality-Gate und Produktivsetzung | 1–2 Stunden |
| **Gesamt** | **ca. 1–2 Arbeitstage** |

Die Schätzung setzt voraus, dass keine fachlichen Änderungen an den Recherche- und Bewertungsregeln vorgenommen werden.

## 17. Finale Empfehlung

Der bestehende PM Research Partner wird zu **PM Research Partner 2.1 – DE/EN** weiterentwickelt.

Die Umsetzung folgt drei Grundprinzipien:

1. **Eine Recherchelogik:** Deutsch und Englisch nutzen dieselben fachlichen Regeln und Quellen.
2. **Eine Sprachsteuerung:** Die aktuelle Nutzeranfrage oder eine ausdrückliche Vorgabe bestimmt die Ausgabe.
3. **Eine normalisierte Bewertungslogik:** Übersetzungen ändern niemals Status, Delta oder Sicherheitslevel.

Damit bleibt der PM Research Partner wartbar, konsistent und für internationale interne KROHNE-Auswertungen nutzbar.
