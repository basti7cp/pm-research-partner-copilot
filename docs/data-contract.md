# Schritt 04 – Zielstruktur und Datenvertrag für PM Research Partner

Version: 1.0 · Datum: 19.10.2026
Status: **ausgearbeiteter Architekturentwurf zur fachlichen Durchsicht**
Umsetzung: noch nicht in das Repository übernommen; keine Python- oder Enterprise-Erprobung behauptet.

## 1. Zweck, Entscheidungen und Grenzen

Ziel ist eine nachvollziehbare, wiederaufnehmbare Recherche-Infrastruktur für GitHub Copilot Enterprise. Fachregeln sollen bei verschiedenen verfügbaren Modellen gleich bleiben. Python übernimmt Datenprüfung, Vergleich und Ausgabe. Ein Lauf darf offene Quellen oder fehlenden Zugriff nicht als geprüfte Marktinformation ausgeben.

Vom Nutzer bereits freigegeben: zwölf Unternehmen und acht Kategorien als Standard, abweichender Scope möglich; eigene Recherchewege für Ethernet-APL/PoE/PoDL und Verifikation; getrennte fachliche und technische Prüfungen; Originalbaselines erhalten; Deutsch als Standard; Quellen- und Marktänderung unterscheiden; mehrere Rollen derselben Sitzung als Selbstprüfung benennen.

Dieser Entwurf konkretisiert diese Regeln. Die folgenden technischen Entscheidungen sind Empfehlungen für Schritt 4:
- JSON als maßgebliche strukturierte Arbeitsdaten.
- Excel und CSV als abgeleitete Ausgaben.
- Ein operativer Research-Partner-Agent als Einstieg; Recherche und Review als dokumentierte Arbeitsschritte.
- Pro Lauf festgehaltene Versionen, Dateien und Prüfstände.
- Bestehende Ordner config, scripts, tests und docs weiterverwenden.
- Zuerst den APL-/PoE-/PoDL-Durchlauf umsetzen. Verifikation ist im Vertrag berücksichtigt und folgt als eigener technischer Ausbau.

Enterprise-Zugang und tatsächliche Werkzeuge fehlen weiterhin. Die öffentliche GitHub-Dokumentation ersetzt keinen Test der Unternehmensumgebung. Second-Brain-Inhalte wurden bisher nicht vollständig gelesen; deren Übernahme bleibt ein eigener Migrationspunkt.

Eine vollständige Marktprüfung ist keine Voraussetzung, um diese Infrastruktur vorzubereiten. Offene Claims bleiben aber ungeprüft und verhindern die pauschale fachliche Freigabe der betreffenden Baseline.

## 2. Warum JSON als Arbeitsgrundlage?

| Ansatz | Vorteil | Grenze | Entscheidung |
|---|---|---|---|
| Strukturierte JSON-Dateien | mehrere Produkte, Quellen, Kriterien und Reviewentscheidungen je Zelle; mit Python-Standardbibliothek lesbar | benötigt klare Validierungsregeln; größere Dateien | empfohlen |
| Bestehende flache CSV als Hauptquelle | geringe anfängliche Umstellung | Mehrfachbelege und Produkt-Modus-Beziehungen brauchen zusätzliche Tabellen oder schlecht prüfbare Textlisten | nur Import und abgeleitete Ansichten |
| Datenbank und eigener Agentendienst | geeignet für spätere Mehrbenutzernutzung | zusätzlicher Betrieb und unnötige Komplexität für die Vorbereitung | für V1 zurückgestellt |

Es gibt genau eine maßgebliche Arbeitsfassung je Lauf. Ein Excel-Export wird nicht nebenbei zur zweiten editierbaren Datenquelle. Änderungen an exportierten Tabellen benötigen einen ausdrücklich vorgesehenen Rückimport mit Konfliktprüfung; V1 enthält diesen Rückimport nicht.

## 3. Zielstruktur im bestehenden Repository

Alle folgenden Pfade sind **vorgeschlagene Repository-Pfade**, keine Behauptung bereits vorhandener Dateien.

| Pfad | Aufgabe |
|---|---|
| README.md | kurzer Einstieg, aktueller Entwicklungsstand und Verweis auf den aktiven Lauf |
| .github/copilot-instructions.md | kurze Einstiegsregeln: welche Dateien lesen, welche Route wählen, welche Ergebnisse sichern |
| .github/agents/research-partner.agent.md | geplantes Agentenprofil; Werkzeugauswahl erst nach Prüfung der Zielumgebung |
| prompts/system.md | gemeinsame projektinterne Steuerung und Abschlussregeln |
| prompts/routing.json | maschinenlesbare Zuordnung von Bereich, Master und Baseline-Kanal |
| prompts/masters/ethernet.md | eine aktive Fachfassung für APL einschließlich separater PoE-/PoDL-Belege |
| prompts/masters/verification.md | eigenständige Verifikationslogik |
| config/catalog.json | stabile IDs und Anzeigenamen für Unternehmen, Kategorien, Technologien, Status und Übersetzungen |
| config/baselines.json | registrierte Baselines, Hashes, Stichtage und Freigabestand je Bereich |
| docs/data-contract.md | nach Freigabe die verbindliche Fassung dieses Datenvertrags |
| docs/workflow.md | Rollen, Arbeitsfolge, Wiederaufnahme und Abschluss |
| docs/decisions/ | versionierte Entscheidungen und Migrationserläuterungen |
| knowledge/index.md | Einstieg in relevante Second-Brain-Inhalte mit Herkunft und Aktualität |
| knowledge/lessons-learned.md | Erfahrungen und Gegenmaßnahmen; keine konkurrierende Fachregeldatei |
| data/baselines/original/ | unveränderte historische Originale |
| data/baselines/normalized/ | normalisierte Kandidaten-/Claimstände mit Bezug zum Originalhash |
| data/baselines/corrections/ | nachvollziehbare Korrekturregister und Freigaben |
| data/runs/<run-id>/run.json | unveränderlicher Auftrag und Versionsbezug |
| data/runs/<run-id>/research.json | editierbare Recherche bis zum Einfrieren |
| data/runs/<run-id>/snapshots/round-001.json | eingefrorener Recherche- und Kriterienstand |
| data/runs/<run-id>/snapshots/round-001.receipt.json | Hash und Zeitpunkt des eingefrorenen Stands |
| data/runs/<run-id>/reviews/round-001.json | Entscheidungen ausschließlich für diesen Snapshot |
| data/runs/<run-id>/output/ | abgeleitete JSON-/CSV-/Excel-Ausgaben, Qualitätsbericht und offene Punkte |
| scripts/ | bestehende Python-Pipeline, später gezielt angepasst |
| tests/ | Gegenproben für belegte Fehler und neue fachliche Datenregeln |
| archive/legacy/ | alte Prompts und Outputs als Referenz, außerhalb der aktiven Route |

Die bisherige Struktur INPUT/Backend, Secondbrain und OUTPUT wird damit funktional abgebildet. Originale werden erst bei einer geplanten Migration kopiert bzw. registriert; keine Verschiebung oder Löschung in diesem Schritt.

Historische XLSX-Originale müssen als Referenz erhalten bleiben. Bei Organisationsvorgaben gegen Binärdateien im Repository erhalten sie einen dauerhaften externen Speicherort samt Hash und Zugriffsreferenz. Generierte XLSX-Dateien sind Build-Artefakte; strukturierte Daten und Berichte bleiben versionierbar.

## 4. Einstieg, Routing und Agent

Die vorgesehene Lesefolge lautet:
1. Copilot-Einstieg.
2. Projekt-Systemregeln.
3. Routing und gewählter Master.
4. Laufauftrag, registrierte Baseline und relevante Wissensdateien.

Dies ist eine **projektinterne Arbeitskonvention**, keine Änderung der tatsächlichen Anweisungshierarchie von GitHub oder den Modellen. Eine Datei namens system.md wird dadurch nicht zu einem echten Plattform-Systemprompt. Links und Dateinamen garantieren nicht, dass ihr Inhalt geladen wurde. Der Agent muss die ausgewählten Dateien tatsächlich lesen und ihre Pfade und Versionen im Lauf festhalten.

GitHub dokumentiert Repository-Anweisungen in .github/copilot-instructions.md und umgebungsabhängige Unterstützung weiterer Anweisungstypen. Eigene Agentenprofile werden in .github/agents unterstützt. Ob und wie dies im konkreten Enterprise-Tenant verfügbar ist, bleibt beim späteren Test zu prüfen. Eine Zuweisung eines Agentenprofils stellt keine Quellen- oder Browserwerkzeuge bereit.

| Auftragsziel | route_id | Technologien | Historische Baseline |
|---|---|---|---|
| APL-Update mit ergänzender PoE-/PoDL-Recherche | ethernet | ethernet_apl, poe, podl | Ausgangsmatrix 01, 29.06.2026 |
| ausdrücklich nur APL | ethernet | ethernet_apl | derselbe Baseline-Kanal, Scope eingeschränkt |
| ausdrücklich PoE und/oder PoDL | ethernet | angeforderte Teilmenge | derselbe Kanal, getrennte Claims |
| Verifikation und zugehörige Diagnoseinformationen | verification | verification | Ausgangsmatrix 02, 06.07.2026 |
| explizit beide Recherchebereiche | zwei getrennte Läufe | jeweilige Technologien | eigener Stichtag je Lauf |

Ein gemischter Auftrag darf beide Läufe erzeugen, ohne Daten oder Stichtage zu vermischen. Unklare Anforderungen werden gezielt geklärt; bei eindeutiger Teilmenge wird nicht erneut nach Genehmigung gefragt.

Ein Agentenprofil genügt für V1. Die Rollen Rechercheur und Reviewer sind fachliche Schritte, keine Behauptung separater Modelle. Reviewart wird als self, independent_ai oder human gespeichert. independent_ai setzt einen tatsächlich eigenständigen Prüfvorgang mit überprüfbarer Herkunft voraus. Ein Modellwechsel allein belegt keine Unabhängigkeit.

Die Nutzung eines anderen Modells ändert keine Grenzwerte oder Statusregeln. Fehlender Web-, Datei- oder Terminalzugriff wird vor dem entsprechenden Schritt als Fähigkeitslücke dokumentiert. Ein blockierter Lauf kann andere zulässige Arbeit fortsetzen und muss seine Grenzen sichtbar halten.

## 5. Datenvertrag: Konventionen

- Format UTF-8 JSON; schema_version zunächst 1.0.
- IDs und interne Enumerationen bleiben sprachneutral; Anzeige über Übersetzungen.
- Vollständige Daten in YYYY-MM-DD, Zeitstempel mit Zeitzonenoffset bzw. Z.
- Unbekannte Werte als null; fehlende Recherche nicht als false speichern.
- Listen enthalten echte Einträge, keine durch Semikolon verketteten Quellennamen.
- Status wird aus geprüften Claims abgeleitet, niemals aus Excel-Farben.
- Baseline-ID, Claim-ID und Produkt-ID dürfen nach der Vergabe nicht stillschweigend neu verwendet werden.
- Hashes sind SHA256 über die unveränderten gespeicherten Dateibytes. Schreibformatierung nach dem Freeze ändert den Hash und macht vorhandene Snapshot-Reviews ungültig.
- Definitionen können versioniert weiterentwickelt werden. Eine neue schema_version erfordert einen benannten Konverter; kein stilles Umdeuten älterer Felder.

### 5.0 Verbindliche Katalog-IDs im Entwurf

| company_id | Anzeigename |
|---|---|
| krohne | KROHNE |
| endress_hauser | Endress+Hauser |
| emerson | Emerson |
| vega | VEGA |
| wika | WIKA |
| abb | ABB |
| honeywell | Honeywell |
| yokogawa | Yokogawa |
| siemens | Siemens |
| schneider_electric | Schneider Electric |
| jumo | JUMO |
| ifm | ifm electronic |

| principle_id | Anzeigename |
|---|---|
| coriolis | Coriolis |
| electromagnetic | Magnetisch-induktiv |
| variable_area | Schwebekörper |
| ultrasonic | Ultraschall |
| vortex | Vortex |
| pressure | Druck |
| level | Füllstand |
| temperature | Temperatur |

| technology_id | Anzeigename | route_id |
|---|---|---|
| ethernet_apl | Ethernet-APL | ethernet |
| poe | PoE | ethernet |
| podl | PoDL | ethernet |
| verification | Verifikation | verification |

| Interner Fachstatus | Deutsche Anzeige |
|---|---|
| available | verfügbar |
| planned | in Planung |
| no_info | keine Infos |
| not_available | nicht vorhanden |
| null | kein finaler Fachstatus; in Teilansichten abgeleiteter Bearbeitungshinweis |

Kategorien bezeichnen den beauftragten Gerätescope. Eine Temperatur-Betriebsgrenze macht ein Durchflussgerät nicht zu einem Temperaturtransmitter. Für Mehrgrößengeräte muss die Zuordnung zum zusätzlich beanspruchten Gerätescope fachlich begründet sein.

Katalogerweiterungen erhalten neue IDs und eine neue Katalogversion. Die registrierte Version wird über instruction_refs bzw. eine zusätzliche catalog_ref mit Pfad und Hash im Lauf fixiert. Unbekannte Importwerte führen zu einem Mappingfehler und werden nicht automatisch einer ähnlichen Kategorie zugeordnet.

### 5.0a Zuordnung der bestehenden flachen CSV

| Altes Feld | Neues Ziel / Importregel |
|---|---|
| company, measurement_principle, technology | Coverage-IDs über explizites Katalogmapping; „PoE / PoDL“ bleibt ohne Einzelbeleg ungeklärt |
| status | provisional_status; nie allein aus Altwert als final genehmigen |
| product | product_scope; Sammellisten bei Bedarf in mehrere Kandidaten aufteilen |
| communication_profile | communication_profiles; nur belegte Profile übernehmen |
| reason | Herkunftsnotiz bzw. vorläufige Begründung, keine Reviewentscheidung |
| source, link, source_type | sources plus konkrete evidence-Zuordnung; fehlende Fundstelle offen |
| publication_date | publication_date oder date_note; keine automatische Umwandlung in Ereignisdatum |
| retrieval_date | retrieved_at, sofern Datum bekannt; keine erfundene Uhrzeit ergänzen |
| confidence | vorläufiger Evidenzwert; keine Freigabe durch Übernahme |
| negative_evidence | Kandidat für separate Negativ-Evidenz; Reichweite prüfen |
| change_date_evidence | Kandidat für zeitliche Evidenz; Ereignistyp, tatsächliches Datum und Intervall prüfen |

Nicht abbildbare Altinformationen verbleiben als legacy_payload mit Originalzeile im Importbericht. Aufspalten einer Sammelzeile muss einen Bezug von jedem neuen Datensatz zur Ursprungszeile erhalten. Eine Quelle ohne auswertbaren Claim bleibt eine Quelle, keine erfundene positive Evidenz.


### 5.1 Laufauftrag: run.json

| Feld | Typ / zulässige Werte | Regel |
|---|---|---|
| schema_version | string | 1.0 |
| run_id | string | eindeutig, beispielsweise 20261019-ethernet-001 |
| route_id | ethernet oder verification | bestimmt Master und Datenprüfungen |
| run_kind | baseline_audit oder market_update | Datenkorrektur und Marktupdate unterscheiden |
| baseline_id | string | muss im Baseline-Register existieren |
| baseline_as_of | ISO-Datum | muss zum registrierten Ausgangsstand passen |
| current_as_of | ISO-Datum | nicht vor baseline_as_of |
| language | de oder en | Standard de |
| scope.company_ids | string[] | explizite tatsächliche Unternehmensliste |
| scope.principle_ids | string[] | explizite tatsächliche Kategorien |
| scope.technology_ids | string[] | route-kompatible Technologien |
| instruction_refs | Objektliste | Pfad und Hash von System, Routing, Master und verwendeten Wissensdateien |
| baseline_sha256 | string | Identität der tatsächlich verwendeten Baseline |
| rule_version | string | verwendeter Fachregelstand |
| execution_context | Objekt | Oberfläche, Modellbezeichnung soweit bekannt, tatsächliche Fähigkeiten; unbekannte Werte null |
| review_policy | self_allowed, independent_required oder human_required | vor Durchführung festlegen; Standard self_allowed |
| created_at | ISO-Zeitstempel | Herkunft des Auftrags |

Der Laufauftrag bleibt nach Initialisierung unverändert. Ein geänderter Scope, Zeitraum oder Regelstand erzeugt einen neuen Laufauftrag mit predecessor_run_id. Gleiche unveränderte Aufgabe wird mit derselben run_id fortgesetzt.

Updatefenster für Marktereignisse: **baseline_as_of < Ereignisdatum <= current_as_of**. Bereits am Baseline-Stichtag bestehende Sachverhalte zählen nicht als Neuheit. Bei ungenauem Zeitraum ist Neu nur zulässig, wenn das gesamte belegte Datumsintervall im Updatefenster liegt.

### 5.2 Baseline-Register

Jede Baseline enthält:
- baseline_id, route_id, as_of, original_path oder dauerhafte externe Referenz, original_sha256;
- normalized_path und normalized_sha256, soweit vorhanden;
- approval_state = legacy_unreviewed, partially_reviewed oder approved;
- parent_baseline_id und correction_register_ref, falls ein korrigierter Stand abgeleitet wurde;
- coverage_summary und dokumentierte Freigabe.

Originalbaseline und korrigierter Stand erhalten unterschiedliche IDs. Die Auswahl eines korrigierten Standes macht das Original nicht ungültig. Ein teilweise geprüfter Ausgangsstand ist für Entwürfe zulässig; seine Lücken müssen in den Lauf übernommen werden. Eine finale Marktneuheitsbewertung darf nicht auf einem ungesicherten alten Claim beruhen.

### 5.3 Recherchepaket: research.json

Das Paket enthält sechs Listen:
- coverage: erwartete Kategorie-/Technologiekombinationen;
- candidates: konkrete Produkt-/Funktionskandidaten oder explizite Ethernet-Kategorieplanungen ab Regelstand 1.1;
- sources: Dokumente und Webseiten;
- evidence: präzise Claim-Belegzuordnungen;
- criteria: einzeln bewertbare Kriterien;
- searches: tatsächlich ausgeführte Suchwege.

Eine Quelle kann mehrere Claims stützen. Jede Beziehung wird ausdrücklich über IDs gespeichert. Hersteller und Tool an verschiedenen Stellen derselben Website bilden noch keine direkte Produktkompatibilität.

### 5.4 Coverage: eine Zeile je erwarteter Kombination

Schlüssel: company_id + principle_id + technology_id.

| Feld | Werte / Bedeutung |
|---|---|
| coverage_id | stabile Kombination-ID |
| company_id, principle_id, technology_id | IDs aus catalog.json |
| research_state | not_started, searching, searched oder blocked |
| review_state | not_started, in_review, completed oder blocked |
| candidate_ids | alle zu dieser Kombination gehörenden Kandidaten |
| search_ids | passende tatsächliche Suchwege |
| provisional_status | available, planned, no_info, not_available oder null |
| block_reason | nichtleerer Text bei blocked; sonst null |

research_state = searched bedeutet, dass die dokumentierte Suche für den beauftragten Umfang abgeschlossen ist, nicht bloß eine allgemeine Herstellerabfrage. no_info ist nur zulässig, wenn passende Suchwege dokumentiert sind und die Beleglage nach Prüfung für keinen positiven Claim ausreicht.

FIX-03: Completion Gate verwendet unverändert die abgeleiteten Felder complete je Zelle und coverage_complete für die geprüfte Runde (inklusive vorhandener Kriterien- und Reviewpolicy-Prüfung). Der Prüfbericht klassifiziert offene Zellen nach dokumentiertem research_state/review_state und block_reason; keine neue fachliche Statusart, keine neuen Pflichtfelder. BLOCKED ist eine Diagnose bei ausschließlich dokumentiert blockierten offenen Zellen ohne zusätzliche offene Kriterien-/Reviewpolicy-Warnungen, kein Nachweis tatsächlicher Nichtfortsetzbarkeit. INCOMPLETE bleibt bei sonstigen offenen Aufgaben; COMPLETE ist nur die bestehende Vollständigkeitsfreigabe. Technische Fehler verhindern die Auswertung. Historische Beleglücken bleiben nach bisheriger Logik separat (FIX-09). Keine Änderung der Daten- oder Routingversion; neue Instruktionshashes für neue Läufe.

Unbearbeitete Kombinationen werden als Coverage-Zeilen mit null-Status angelegt. Das Anlegen der Zeile ist keine Recherche.

Beim vollen Standardscope:
- ethernet einschließlich APL, PoE und PoDL: 12 × 8 × 3 = 288 Kombinationen;
- davon APL 96, PoE 96 und PoDL 96;
- verification: 12 × 8 = 96 Kombinationen;
- beide Bereiche zusammen: 384 Kombinationen in getrennten Läufen.

Bei Teilaufträgen wird ausschließlich gegen den tatsächlichen Scope geprüft.

### 5.5 Kandidat: ein konkreter Produkt-/Funktionsclaim

| Feld | Typ / Regel |
|---|---|
| candidate_id | stabile ID |
| coverage_id | genau eine erwartete Kombination |
| scope_kind | optional: product (Standard bei fehlendem Feld) oder category (nur Ethernet-Kategorieplanung ab Regelstand 1.1) |
| product_scope | bei product: konkrete Bezeichnung, Modell-/Familienumfang, Variante, Sensor-/Umformerkombination; bei category: genaue Hersteller-/Messkategorie-/Technologieplanung ohne erfundenes Modell |
| product_scope_id | stabile Identität dieses abgegrenzten Umfangs |
| solution_name | Tool-/Technologie-/Funktionsname; null wenn unbekannt |
| integration | built_in, external, hybrid oder unknown |
| mode | konkrete Prüfstufe/-art oder null |
| provisional_status | available, planned, no_info, not_available oder null |
| communication_profiles | Liste belegter Profile; bei fehlendem Nachweis leer |
| evidence_ids | zugeordnete Belegstellen |
| search_ids | zugrunde liegende Suche |
| open_gaps | ausdrückliche noch fehlende Glieder |
| origin | legacy_import oder research; Originalsheet/Zelle/Quellenzeile und Baseline-ID, falls Import |

Kategorieplanung (FIX-01): Ein Kandidat mit `scope_kind: "category"` gehört exakt zu einer Ethernet-Coverage (Hersteller, Kategorie, Technologie). `product_scope_id` identifiziert den Planungsumfang, nicht ein Gerät. `provisional_status` ist planned oder null, `integration` ist unknown, `mode` ist null, `communication_profiles` ist leer; keine Produktkriterien. Nur `planned` kann positiv freigegeben werden. Die bestehende Ergebnisliste `products` enthält solche freigegebenen Claims mit explizitem `scope_kind: "category"` (Kompatibilitätsname, kein Produktnachweis). Fehlendes scope_kind bedeutet unverändert product. Schema 1.0 bleibt additiv kompatibel; Kategorieplanung erfordert Regelstand 1.1, einen neuen Lauf mit neuen Instruktionshashes und ggf. predecessor_run_id. Alte Snapshots und Reviews nicht ändern; zur Reproduktion den ursprünglichen Commit verwenden.

Mehrere Produkte in derselben Matrixzelle sind mehrere Kandidaten. Unterschiedliche Modi mit abweichenden Kriterien werden getrennt gehalten und können über product_scope_id zusammengehören. FIX-07: Familienumfang nur bei einheitlich vollständig belegtem Status und Historie. Unterschiedliche Varianten, Funktions-/Zeitstände in getrennten Kandidaten; keine automatische Aufspaltung anhand von Trennzeichen. Historische Legacy-Ursprünge erhalten. product_scope_id stabil über Läufe; mode nichtleerer String oder null. Mehrdeutige Schlüssel im Vergleich bleiben offen.

Die Integration wird anhand des wirklichen Ablaufs beschrieben. Eine geräteinterne Prüfung mit externer Bedienoberfläche wird nicht allein wegen der PC-Bedienung zu einer externen Messprüfung; Bedienweg und Prüffunktion sind zu unterscheiden. Ein separater Prüfkoffer bleibt external.

### 5.6 Quelle und Evidenz

sources enthält je Quelle:
source_id, title, url oder kontrollierte interne Referenz, publisher, source_type, retrieved_at, access_state, publication_date, revision_date, local_copy_ref, content_sha256.

Zulässige source_type:
official_product, official_manual, official_release, official_certificate, official_roadmap, internal_primary, internal_secondary, third_party oder search_result.

access_state = retrieved, inaccessible oder not_retrieved. Datumsfelder können null sein; unscharfe Datumsangaben kommen zusätzlich in date_note und dürfen nicht als erfundenes Voll-Datum eingetragen werden. Die offizielle Herkunft wird fachlich geprüft und im Review referenziert; eine Domain-Zeichenfolge beweist sie nicht.

evidence enthält:
- evidence_id, source_id, candidate_id;
- claim_scope: exakt gestützte Produkt-/Funktionsaussage;
- locator: Abschnitt, gedruckte Seite und ggf. PDF-Seitenindex;
- paraphrase: knappe eigene Beschreibung;
- relationship: anchor, support oder contradicts;
- supports_fields: konkret gestützte Status-/Kriterienfelder;
- temporal_basis: current_only, dated_document oder dated_event;
- valid_from und valid_to, soweit ausdrücklich belegt; sonst null;
- event_type und event_date nur bei tatsächlichem, benanntem Marktereignis;
- pdf_visual_check = passed, failed, not_done oder not_applicable;
- checked_at und check_note.

Ein Dokumentdatum ist kein automatisch gültiges valid_from und kein automatisch belegtes Einführungsdatum. Eine heutige Produktseite kann einen heutigen Claim stützen, ohne die Historie zu schließen. Das Datum eines dokumentierten einzelnen Claims hat Vorrang vor einem pauschalen ältesten Datum der gesamten Datei.

searches enthält search_id, coverage_ids, query oder geprüften Pfad, domain_filter, executed_at, outcome und result_source_ids. outcome = relevant_found, no_sufficient_evidence oder failed. Ein fehlgeschlagener Abruf ist kein no_sufficient_evidence.

FIX-02 (nur Ethernet, Prompt-Revision 2026-12-01): query bzw. path dokumentiert den tatsächlichen Such-/Abrufvorgang, domain_filter den tatsächlich verwendeten Filter (keinen nachträglich behaupteten). coverage_ids beschränkt sich auf den tatsächlich adressierten Suchumfang; Discovery-Links sind nicht automatisch Abschlussnachweise. Mehrfachzuordnung ist bei tatsächlich passender Kategorie/Technologie zulässig. Keine neuen Pflichtfelder oder Enums: Suchstufe ergibt sich aus dem protokollierten Suchweg und der fachlichen Prüfung gemäß Ethernet-Master § 3.1. Korrigierte Suche erhält eine neue search_id; ursprünglicher Versuch bleibt erhalten. result_source_ids referenziert tatsächliche Resultate, nicht erfundene Abrufe. Automatische Syntax-/Scope-Prüfung ist nicht implementiert; vor Abschluss fachlich prüfen. Technischer Regelstand 1.1 und Schema 1.0 bleiben unverändert; für neue verbindliche Instruktionen neuen Lauf mit aktuellen Hashes initialisieren.

FIX-04 (beide Routen, additive Felder): In einem Suchdatensatz mit outcome=failed darf `failure_reason` als nichtleerer String stehen; ältere Datensätze ohne dieses Feld bleiben gültig. Fehlversuche müssen mindestens eine betroffene Coverage-ID haben und in deren search_ids erhalten bleiben; falsche oder fehlende Rückverweise sind technische Fehler. Auch Kandidaten dürfen keinen fremden Fehlversuch referenzieren. Fehlversuche niemals auf ein erfolgreiches Outcome umschreiben. Neue Suchwege erhalten eigene IDs.

Die optionale Reviewliste `search_failure_resolutions` (fehlend = leer) enthält je Paar coverage_id / failed_search_id höchstens ein Objekt mit:
- coverage_id, failed_search_id: existierende, beidseitig verknüpfte IDs; ursprüngliches outcome=failed;
- alternative_search_ids: nichtleere eindeutige Liste existierender, nicht fehlgeschlagener Suchen (relevant_found oder no_sufficient_evidence), beidseitig zur selben Coverage verknüpft;
- reason: konkrete nichtleere Begründung, weshalb der fehlende Suchumfang ausreichend aufgearbeitet wurde; reviewed_at: ISO-Datum/Zeit nach bestehendem Zeitformat.

Nur ein gültiges, tatsächlich begonnenes, der Reviewpolicy entsprechendes und an den Snapshot gebundenes Review darf auflösen. Bei unzureichender Alternative kein Auflösungseintrag. Keine automatische Gleichwertigkeit, keine Pflicht zu späterem Zeitstempel (bereits vorliegende geeignete Suchwege dürfen fachlich begründet wiederverwendet werden). Mehrfach-Coverage-Fehlversuche benötigen eine separate Auflösung je betroffener ID. Die Suchbedingung verlangt gültige Verknüpfungen, mindestens einen nicht fehlgeschlagenen Suchweg und Auflösung jedes verknüpften Fehlversuchs. Der Status failed bleibt in der Recherche erhalten. searched, fachliche Reviews und alle übrigen Freigabekriterien bleiben erforderlich. final.json enthält additiv search_failure_summary mit eindeutigen Suchzahlen und Coverage-/Fehlversuchspaaren, einschließlich Auflösungsbegründung und Alternative-IDs; der Prüfbericht zählt vollständig aufgelöste eindeutige Fehlversuche und offene Paare separat. Technische Fehler verhindern die Freigabe. Alte konsistente Datensätze ohne neue Felder bleiben gültig, alte ungelöste Fehlversuche bleiben offen. Schema 1.0, Regelstand 1.1 bleiben erhalten; alte eingefrorene Artefakte nicht ändern, für neue verbindliche Instruktionen neuen Lauf mit aktuellen Hashes verwenden.

### 5.7 Kriterien

Jedes Kriterium erhält criterion_id, candidate_id, key, value, unit, evidence_ids und provisional_confidence.

Vorgesehene keys:
traceability, certificate_scope, norm_reference, license_model, cost_model, in_situ, process_interruption, duration, report_type, remote_access und diagnostics_monitoring.

Typregeln:
- in_situ und process_interruption: yes, no, partial oder unknown;
- duration: Zahlenwert bzw. Bereich mit Einheit und eindeutigem Modus; unbekannt null;
- sonst strukturierte quellennahe Angabe oder null.

TÜV-TTC, SIL-PTC, ISO-Normbezug und behördliche Anerkennung sind getrennte Aussagen im certificate_scope bzw. norm_reference und benötigen jeweils eigene Belegzuordnung. Diagnoseinformationen dürfen in Kriterien erscheinen, aber keine Verifikationsverfügbarkeit erzeugen.

### 5.8 Review: vom Snapshot getrennt

Jede Reviewdatei enthält schema_version, run_id, snapshot_ref, snapshot_sha256, reviewer_identity, review_kind und decisions.

Jede Entscheidung enthält:
- decision_id, target_id und target_type = candidate oder criterion;
- outcome = approved, rejected oder open;
- final_status bei Kandidaten: available, planned, no_info, not_available oder null;
- approved_scope und evidence_ids;
- checks mit true, false oder null;
- confidence: 0 bis 100 oder null;

**FIX-08: Evidenzbewertung (nur Ethernet-Route)**

FIX-08 (nur Route ethernet): Jede referenzierte Evidence-ID in einer freigebenden Kandidaten-/Kriterienentscheidung einzeln in evidence_assessments bewerten: evidence_id, usage (decisive/context/conflict), approved_fields, status_supported (available/planned/not_available nur bei status-Feld, sonst null), approved_profiles (konkrete belegte Namen), scope_matches, authenticity_checked, direct_claim, reason. Nur tatsächlich geprüfte direkte und passende Aussagen mit zugänglicher offizieller Quelle, erforderlicher PDF-Sichtprüfung und allen drei bestätigten Checks als decisive. approved_fields sind Teilmenge von supports_fields. Für jeden Statusclaim außer no_info mindestens ein geeigneter offizieller decisive-Anchor mit status und exakt passendem status_supported. Roadmaps nur für ausdrückliche Planung, nicht für Verfügbarkeit, Abkündigung, Profile oder Marktereignisse. Zertifikate können konkrete technische Felder/Profile belegen, nicht allein den Status oder Marktereignisse. Handbuch, Produktseite oder offizielle Mitteilung nach konkretem Aussagezweck beurteilen; direkte Aussagegenauigkeit hat Vorrang. Dritt-/interne Quellen und Snippets ersetzen keinen entscheidenden offiziellen Beleg; als context ohne approved_fields/approved_profiles/status_supported zulässig, auch wenn nicht abrufbar, dann nur als Hinweis, keine freigegebene Aussage. Kontext nicht als historische/Event-Freigabe oder Profilbeleg verwenden. Profile nur bei expliziter Einzelzuordnung und Übereinstimmung mit dem im Review freigegebenen Profil. Widerspruch bleibt conflict, nicht context; vorhandene resolved_contradiction_ids durch contradiction_resolutions je ID, nonempty resolution_evidence_ids und reason ergänzen. Tatsächlich abrufbare, authentisch geprüfte Konfliktquelle erforderlich; Suchsnippet allein nicht auflösen. Auflösungsbelege müssen gültige decisive-Evidenzen derselben Entscheidung sein und die tatsächlich freigegebenen strittigen Felder abdecken. Bei ausgegrenzten nicht freigegebenen Feldern Scope-/Sachverhaltsunterschied explizit begründen. Kein automatischer Sieg aufgrund Quellenrang. Keine additive Punktelogik; confidence mindestens 95 bleibt dokumentiertes Reviewurteil, keine statistische Wahrscheinlichkeit. Fehlende Einzelbewertungen bleiben offen. Bestehende Reviewpolicy, Status-/Such-/Scope-/Historien-/Ereignisprüfungen bleiben verpflichtend. Verifikationsroute unverändert.

Beispiel einer synthetischen Kandidatenentscheidung (nur Zusatzfelder):

```json
{"evidence_assessments":[{"evidence_id":"e1","usage":"decisive","approved_fields":["status","communication_profiles"],"status_supported":"available","approved_profiles":["PROFINET"],"scope_matches":true,"authenticity_checked":true,"direct_claim":true,"reason":"Synthetischer direkter Beleg für genau diese Variante"}],"resolved_contradiction_ids":[],"contradiction_resolutions":[]}
```

Beleg- und Auflösungs-IDs müssen eindeutig sein und derselben Entscheidung und demselben Kandidaten angehören. Bool-Felder true/false/null; reason nichtleerer String. Context/conflict ohne freigegebene Felder; Widersprüche behalten ihre Beziehung. Ungültige Referenzen, über supports_fields hinausgehende Freigaben, doppelte Bewertungen und widersprüchliche Rollen sind technische Fehler. Bei fehlender Einzelbewertung, ungültigem entscheidendem Beleg oder nicht aufgelöstem Konflikt keine Freigabe. Alte Reviewdateien ohne Zusatzgruppen bleiben strukturell lesbar, erfüllen bei neuer Ableitung aber nicht das Ethernet-Evidence-Gate. Alte Snapshots und freigegebene Baselines nicht nachträglich umschreiben. Keine Schema-/Regelstandänderung, neue Instruktionshashes für neue Läufe.

final.json ergänzt evidence_review mit decision_id, target_type/target_id, evidence_id, usage (inklusive unassessed), requested_fields, effective_fields/effective_profiles, Begründung und Checks, review_confidence, review_outcome, target_released, conflict_resolved und Auflösungsdetail. Mehrere Entscheidungen zur selben Evidenz sind separate Zeilen. Nur tatsächlich freigegebene Zielfelder als effective markieren. products enthält evidence_ids der gültigen entscheidenden Belege, review_evidence_ids aller referenzierten Belege, context_evidence_ids, resolved_conflict_ids, status_anchor_ids und review_confidence. Historische und Ereignisbelege benötigen zusätzlich die bisherigen expliziten FIX-07-Freigaben; Statusbelege für heutige Claims sind keine automatische historische Bestätigung. Kriterien benötigen eigene entscheidende Evidenz für ihr Feld. Profile ohne konkreten entscheidenden Einzelbeleg werden nicht freigegeben; der belegte Status bleibt möglich. W_STATUS_ANCHOR_OPEN und W_EVIDENCE_OPEN erklären offene Claims, W_PROFILE_EVIDENCE_OPEN erklärt zurückgehaltene Profile. Quellenverzeichnis enthält Quellenart, Zugriff, Reviewziel, Verwendung, beantragte/effektiv freigegebene Felder und Profile, Reviewurteil, Prüfflags, Begründung, Konfliktauflösung und bisherige Historien-/Eventfreigaben. Keine neue Matrix oder neuer Fachstatus. Quellengewichtung ist keine automatische Inhaltsverifikation.
- reason, open_gaps und reviewed_at;
- supersedes_decision_id bei begründeter Revision.

Ein späterer Review ändert nicht den eingefrorenen Kandidaten. Eine neue Quelle oder ein veränderter Claim verlangt eine neue Snapshot-Runde mit neuen Reviews. Bestehende Entscheidungen werden nicht überschrieben. Widersprüchliche aktive Entscheidungen blockieren die Ableitung.

Gemeinsame Prüfungen:
product_identified, principle_identified, source_scope_matches, source_authenticity_checked, technology_or_function_explicit, pdf_requirement_met, negative_test_passed.

Verifikation zusätzlich:
direct_product_function_link, active_or_guided_execution, documented_result.

Planung zusätzlich:
explicit_official_plan und plan_scope_matches. Ausschließlich bei Ethernet-Kategorieplanung (`scope_kind: "category"`, Regelstand 1.1) entfällt `product_identified`; als null (nicht anwendbar) oder false dokumentieren, niemals als true vortäuschen. Alle übrigen gemeinsamen und Planchecks bleiben Pflicht. `approved_scope` entspricht dem exakten `product_scope`, `approved_profiles` bleibt leer. Mindestens eine direkte, offizielle Anchor-Evidenz muss `status` stützen; PDF-Prüfung, Gegenprobe, Widerspruchsauflösung und ≥95 % bleiben erforderlich. Eine ältere Roadmap belegt nur die Planung laut Dokument, keinen heutigen Umsetzungsstand oder Einführungstermin. Produktplanung, verfügbare Produkte, Negativnachweise und Verifikation behalten ihre bisherigen Anforderungen.

Nichtvorhandensein zusätzlich:
explicit_official_negative und entire_category_scope_covered für Kategorie-Negativclaims. FIX-07: Nur für Ethernet ist ein ausdrücklich produktbezogener Negativclaim mit negative_scope=product zulässig (offizieller direkter status-Anker, exakter Produktumfang, explicit_official_negative und sämtliche gemeinsamen Checks, entire_category_scope_covered darf nicht true sein). Er darf keinen negativen Coverage-Status erzeugen. Ohne dieses Feld gilt unverändert der Kategorie-Negativnachweis. Ein Einzelprodukt-Auslauf ist keine Kategorieabkündigung.

Ein nicht ausgeführter Prüfschritt erhält null. Ein positives Häkchen ohne konkrete Evidenz-ID reicht nicht. ≥95 % ist eine zusätzliche Freigabeschwelle für positive Fakten, kein Ersatz für die Prüfungen. Ein Kriterium kann abgelehnt werden, während der Verifikationsclaim bestehen bleibt.

Heutige und historische Prüfung sind eigene checks-Gruppen. Ein historisch offener Claim kann heute belegt sein; seine Historienlücke bleibt sichtbar und blockiert eine ungeprüfte Neuheitskennzeichnung.

FIX-07: Kandidaten nach tatsächlichem Modell-/Varianten-/Funktionsumfang und unterschiedlichen Ereigniszeitpunkten trennen. Familienclaim nur bei Nachweis für den gesamten einheitlichen Umfang. Keine automatische Aufteilung anhand von Satzzeichen; ungeprüfte Legacy-Sammelzeilen erhalten, bei Aufteilung Ursprungsreferenzen beibehalten. Ethernet approved_scope muss dem abgegrenzten product_scope entsprechen; bei kleinerem Belegumfang neue Kandidaten/Snapshot-Runde. Historische Freigabe je Kandidat nach FIX-09 mit eigenständiger historical_candidate-Entscheidung zum Baseline-Stichtag. Keine Übertragung auf andere Varianten, keine historische Freigabe aus bloßem Dokumentalter. Event-Freigabe separat über event_checks mit event_scope_matches=true, event_evidence_ids und reason; tatsächlicher datierter availability_start oder discontinuation, supports_fields enthält event_date. Nur eigene freigegebene, technisch geeignete Anker-/Support-Evidenz referenzieren. Fehlende alte Felder bleiben historisch offen. Aktuelle Fachfreigabe bleibt davon getrennt.

Die Zusatzgruppen sind optional für alte Reviewdateien, aber erforderlich für die jeweilige historische/Ereignisfreigabe in neuen Ableitungen. Fehlende Metadaten oder nicht freigegebene Belegteilmengen ergeben offene Historie/keine Ereignisfreigabe; ungültige Datentypen, fehlende oder fremde Evidence-IDs sind technische Fehler. Python prüft Zugehörigkeit zu Kandidat und gültiger Reviewentscheidung, supports_fields, relationship, vorhandene Quellen-/PDF-Freigabe und Mindestdatierung. Historische Evidenz muss dated_document/dated_event und explizit für baseline_as_of freigegeben sein; rückblickende spätere Quellen sind mit explizitem Bezug zulässig. Ausdrücklich abgelaufene Belege nicht verwenden. Kein current_only als historischer Beleg. Die semantische Datums-/Claimprüfung verbleibt beim Reviewer und in FIX-09. Historische Checks beziehen sich auf den unabhängig belegten historischen Status zum Baseline-Stichtag (FIX-09), nicht auf bloße Existenz des Produkts.

## 6. Ableitung des Endstands

final.json ist ein reproduzierbares, nicht manuell gepflegtes Ergebnis aus eingefrorenem Snapshot, gültigen Reviews und verwendeter Regelversion.

Für jede Coverage-Kombination:
1. Mindestens ein freigegebener positiver Kandidat: available, exakt unterstützte Produkte/Varianten nennen.
2. Kein verfügbarer Kandidat, aber freigegebene offizielle Planung: planned.
3. not_available auf Coverage-Ebene nur mit einem freigegebenen Negativbeleg für die ganze Kategorie, nicht aus der Ablehnung einzelner Kandidaten oder negative_scope=product. Bei vollständiger ergebnisloser Suche mit nur produktbezogenen Negativclaims kann no_info vorliegen; die Einzelnegativclaims bleiben erhalten.
4. no_info nur nach abgeschlossener dokumentierter Recherche und Review ohne ausreichend positiven Beleg.
5. FIX-06: no_info und not_available erfordern vollständige Coverage; bei offener Bearbeitung bleibt deren Fachstatus null. Bereits fachlich freigegebene available/planned-Claims bleiben im Teilstand erhalten. Ein freigegebener Negativclaim bleibt mit Evidenz dokumentiert, auch wenn sein abschließender Kategoriestatus zurückgehalten wird. Das Feld claim_status im abgeleiteten products-Eintrag nennt den tatsächlich freigegebenen Einzelclaim, nicht den Kategoriestatus. FIX-07 ergänzt je freigegebenem Claim mode, approved_profiles, historical_state (supported/open), historical_evidence_ids, event_evidence_ids und bei not_available negative_scope. Coverage-Historie bleibt open, wenn mindestens ein freigegebener Claim historisch offen ist, sonst supported bzw. not_applicable ohne freigegebene Claims. W_HISTORICAL_CLAIM_OPEN pro betroffener Candidate-ID; historische Restaufgaben bleiben getrennt vom Completion Gate.

final.json und open_coverage.json enthalten additiv research_state, review_state, block_reason aus dem geprüften Snapshot und work_state als abgeleiteten Arbeitszustand. Priorität: complete=true => completed; andernfalls dokumentierter blocked-Zustand mit nichtleerer Textbegründung => blocked; research_state not_started => not_started; searching => searching; searched ohne gültigen Suchabschluss => search_open; searched mit gültigem Suchabschluss und ausstehender fachlicher Prüfung => review_open; fehlende Arbeitsmetadaten => unknown. Ein tatsächlich gültiges Review nach Freeze kann trotz snapshotgebundenem in_review/not_started abschließen; explizites blocked erfordert eine korrigierte neue Runde. Keine neuen Pflichtfelder für research.json oder alte freigegebene Baselines. Ein alter vollständiger Stand mit gültigem Fachstatus ist abgeschlossen; bei unvollständigen alten Ständen ohne Arbeitsdaten gilt unbekannt. Historie, Kriterien und Reviewpolicy des Gesamtauftrags bleiben separat. work_state ist kein fachlicher Status und erzeugt kein Markt-Delta.

Eine nicht belegte Hypothese kann nach abgeschlossener Recherche bewusst zurückgestuft werden: Nachher no_info, Vorher-Kandidat bleibt erhalten. Ein noch gar nicht bearbeiteter Kandidat bekommt dadurch keinen abgeschlossenen Review.

Mehrere sich tatsächlich widersprechende Belege zum selben Produkt, Modus und Zeitraum müssen aufgelöst werden. Ein anderer bestätigter Produktumfang darf daneben separat ausgewiesen werden; der Konflikt darf nicht unbemerkt verschwinden.

APL (FIX-10, Variante C): bisherige Hauptmatrix beibehalten. Zelltext aus freigegebenen Profilen bei available, sonst bei available ohne Profile Ethernet-APL; Statusfarbe separat. Profilunion über Produkte ist keine Zusicherung aller Profile je Produkt. Fachstatus und Profile niemals aus Farben oder Matrixtext in die operative JSON-Bewertung zurückführen.

PoE/PoDL: getrennte Endstände; gemeinsame Anzeige PoE, PoDL oder PoE + PoDL nur aus jeweiligen positiven Freigaben. Ein PoE-Nachweis schließt einen offenen PoDL-Claim nicht ab. Teilstände zeigen fehlende Gegenprüfung im Coverage-Bericht.

Verifikation: Toolname mit Kennzeichnung externer Prüflösung. Kriterien bleiben produkt-/modusgebunden, auch wenn die Matrix mehrere Lösungen durch Semikolon anzeigt.

In Teilständen zeigt Excel bei null-Fachstatus den abgeleiteten Arbeitszustand, bei offenen positiven Claims zusätzlich zum belegten Fachtext. Keine Infos/Nicht vorhanden nur bei vollständiger Coverage; ältere widersprüchliche Teilstände defensiv ohne abschließenden negativen Fachtext darstellen. PoE/PoDL zeigen offene Gegen-Technologien mit Namen und Arbeitszustand, ohne unbestellte Technologien zu ergänzen. Prüfstand enthält getrennte Fach-/Arbeitszustände, Snapshot-Metadaten und Blocker; Change-Log zeigt offene Bearbeitung im Alt-/Neu-Text. Fachfarben bleiben unverändert, offene Zustände neutral. Keine neuen Blätter oder Fachstatus. Entwurfskennzeichnung bleibt Pflicht. Schema 1.0/Regelstand 1.1 bleiben strukturell kompatibel; alte Artefakte nicht überschreiben, neue Instruktionshashes für neue Läufe.

FIX-10: Prüfstand bleibt eine filterbare Tabelle mit exakt einer Zeile pro Coverage-ID (voller Ethernet-Scope 288). 17 Spalten: Coverage-ID, Unternehmen, Messprinzip, Technologie, Fachstatus, Freigegebene Kommunikationsprofile, Freigegebene Produkte / Lösungen, Produktbezogene Profilzuordnung, Evidenz-IDs, Bearbeitung vollständig, Bearbeitungsstand, Recherchezustand (Snapshot), Reviewzustand (Snapshot), Blocker, Historie, Historisch offene Kandidaten, Historisch belegte Kandidaten. Fachstatus lokalisiert; null leer. Technologie und Messprinzip als Kataloganzeigen; Coverage-ID bleibt stabil. Profilübersicht nur freigegebene Profile aus available, Mehrfachprofile durch " / " getrennt. Produktzuordnung JSON-Liste mit candidate_id, product_scope, product_scope_id, scope_kind, mode, claim_status, approved_profiles, evidence_ids, profile_evidence_ids (Profil -> Liste tatsächlich effektiver, entscheidender Evidenz-IDs desselben aktuellen Kandidaten). Kandidatenreferenz ohne Produktdetail als ID erhalten, fehlende Details nicht erfinden. Aggregierte Evidenz-IDs sind allgemeine entscheidende Belege, nicht pauschal Profilbelege. Leere Profilbelegliste bei fehlender Zuordnung ist kein erfundener Beleg. Historische und Arbeitsinformationen unverändert. Keine zusätzlichen Coverage-Zeilen oder Blätter. Matrixlegenden je Technologie, bei Teilauftrag nur bestellte positive Technologien; kombinierte PoE/PoDL-Ansicht bleibt kompakt, Einzelstatus im Prüfstand. DE/EN-Übersetzung nur Anzeige, nicht strukturierte Detaildaten. Tests prüfen Excel gegen JSON; keine Rückführung der Excel-Zelltexte oder Formatierung. Regelstand 1.1, Schema 1.0 unverändert.

## 7. Einfrieren, Wiederaufnahme und Ausgaben

Ablauf:
- Auftrag initialisieren und alle erwarteten Coverage-Zeilen anlegen.
- Recherche inkrementell sichern; technische Schreibvorgänge atomar über temporäre Datei und Ersetzen.
- Recherche und Kriterien als round-001.json einfrieren; Hash in Receipt speichern.
- Review nur für genau diesen Snapshot erfassen.
- Technische Prüfungen ausführen.
- final.json, delta.json, Excel und Qualitätsbericht in einem zur Snapshot-Runde gehörenden Output-Verzeichnis erzeugen.
- Exportmanifest speichert Input-, Review-, Regel- und Outputhashes sowie Erzeugungszeit und Exporterversion.

Wiederaufnahme:
Der Agent liest run.json, letzten gültigen Snapshot bzw. Arbeitsstand, Reviews und offenen Qualitätsbericht. Er fährt mit offenen Coverage-/Claim-IDs fort. Er schreibt keine neue Recherche über freigegebene Dateien und ersetzt keinen vollständigen Stand durch einen unvollständigen Lauf.

Verifikation behält Vorher-/Nachher-Matrix und Vorher-/Nachher-Kriterien. Nachher-Zeilen referenzieren dieselben Kandidaten-IDs; kein Kandidat verschwindet durch das Quality Gate.

Status der Ausgabe wird aus drei getrennten Prüfungen abgeleitet:
- coverage_complete;
- technical_validation = passed, failed oder not_run;
- content_release = approved, partial oder blocked.

Eine finale Ausgabe erfordert vollständige Coverage, bestandene technische Prüfung, abgeschlossene notwendige Reviews und die im Auftrag geforderte Reviewart. Eine vollständige Matrix darf fachlich no_info enthalten, wenn die Suche dazu abgeschlossen ist.

## 8. Delta: Marktänderung und Datenänderung

Zwei getrennte Vergleiche:
1. Originalbaseline gegen korrigierten Arbeitsstand: Korrekturregister.
2. Verwendeter Arbeitsstand gegen neuen Endstand: Update-Delta.

Jeder Datensatz enthält coverage_id, betroffene candidate_ids, old_value, new_value, delta_type, change_cause, market_change, evidence_ids und event_date bzw. offene Datierung.

delta_type intern:
new, changed, removed, unclear, unchanged.

change_cause:
market_event, baseline_correction, source_change, criteria_change, product_status, scope_change oder unresolved.

market_change:
yes, no oder unknown.

Regeln:
- new nur bei belegtem passenden Marktereignis im Updatefenster und belastbarer Vergleichsbasis.
- Erstentdeckung eines älteren Produkts ist eine Daten-/Quellenänderung, keine Marktneuheit.
- removed als Marktänderung benötigt ausdrückliche Abkündigung bzw. Auslaufnachweis; nicht allein fehlende Suche oder Zeile.
- „nicht mehr auffindbar“ ist source_change oder unresolved und keine automatische Abkündigung.
- Unbekannter alter Status und heutiger positiver Claim ergeben keine erfundene historische Nichtverfügbarkeit.
- Scope-Verkleinerung ist scope_change; ausgeschlossene Kombinationen sind nicht entfernt.
- Vergleich innerhalb freigegebener, fachlicher Felder; Abrufdatum, Reihenfolge oder Sprache erzeugen kein Markt-Delta.
- FIX-05: Innerhalb desselben Scopes zuerst beide Fachstatus und die abgeleiteten Zellfelder complete prüfen. Ist mindestens ein final_status null oder mindestens ein complete nicht ausdrücklich true (auch bei fehlendem Feld), gilt delta_type=unclear, change_cause=unresolved, market_change=unknown. Zwei unbekannte oder unvollständige Stände sind nicht unchanged. Geprüfte Einzelclaims bleiben in old_value/new_value erhalten; keine Änderung ihrer fachlichen Freigabe.
- Zwei vollständig geprüfte no_info-Stände sind unveränderter dokumentierter Kenntnisstand: unchanged/unresolved/unknown, keine bewiesene Marktstabilität. Ein zuvor positiv oder negativ belegter Stand, der aktuell nur no_info ist, bleibt unclear/unresolved/unknown, auch wenn die neue Suche vollständig abgeschlossen ist. Ein früheres no_info und heute ein belegter Status erfordern die bestehende Zeit-/Evidenzprüfung; keine automatische Marktneuheit.
- Erst nach dieser Vorprüfung Produkte, Profile, Kriterien, Quellen und vorhandene Ereignisnachweise vergleichen. Datumsgrenze, Scope-Änderungslogik und Baseline-Freigabe bleiben unverändert. Unveränderte bekannte Fachstände bezeichnen den dokumentierten Vergleich, keine lückenlose Beobachtung aller Marktereignisse.
- FIX-07: Produktvergleich innerhalb derselben Coverage über product_scope_id, scope_kind und mode, nicht über laufabhängige candidate_id. Mehrdeutige Identitäten, unklare alte Claims oder geänderter Scope unter gleicher Identität nicht automatisch als Ereignis werten. product_changes enthält konkrete Änderungen und je Claim sämtliche geprüften Ereignisbelege; nur belegte exakte Ereignisse oder vollständig im Updatefenster liegende belegte Ereignisintervalle verwenden. Zusätzliche Einführung/Abkündigung bei weiter verfügbarer Kategorie ergibt Coverage changed, bestätigtes Einzelereignis mit market_change=yes; Neu/Entfernt auf Coverage-Ebene nur bei tatsächlich belegtem Kategorieübergang und tragfähiger Vergleichsbasis, nicht aus no_info. Einzelne offene Produktänderungen bleiben sichtbar. Fehlendes Produkt allein ist keine Abkündigung.
- product_changes ist eine additive Liste in jedem Vergleichsdatensatz: product_scope_id, scope_kind, mode, product_scope, alte/neue Candidate-ID, alter/neuer Claimstatus, delta_type, change_cause, market_change, events (evidence_id, candidate_id, event_type, event_date) und evidence_ids. Bei verschiedenen bestätigten Ereignisdaten bleibt das einzelne Coverage-event_date null; Details bleiben je Produkt erhalten. Bei widersprüchlichen Daten für dasselbe genaue Ereignis keine Freigabe. Alte einzelne Claimstatus können aus einem eindeutigen Einzelclaim-Coverage-Status abgeleitet werden, nicht aber alte historische Evidenz. Legacy-Mehrdeutigkeiten bleiben unclear. FIX-05 gilt vor allen Produktvergleichen; bei bekanntem Status zu no_info bleibt Coverage-Delta unclear, ein separat bestätigter Produkt-Auslauf darf im product_changes-Detail erhalten bleiben. Bei zwei vollständigen no_info-Ständen sind neu dokumentierte Einzelnegativclaims gesondert vergleichbar. W_PRODUCT_IDENTITY_OPEN und W_PRODUCT_DELTA_OPEN sind Warnungen, keine zusätzliche Completion-Sperre.
- Quellenverzeichnis markiert historische/Ereignisfreigaben, Prüfstand zeigt historisch offene/belegte Candidate-IDs, Delta-Log enthält Produktänderungen. Historie- und Produktfelder ändern nicht die fachlichen Matrixstatus oder Baseline-Freigabe. Quellen-/Kriterienidentität für Ethernet wird in FIX-11 stabilisiert; Zeitprüfung gemäß FIX-09.
- unchanged bleibt intern und erscheint nicht im veröffentlichten Change-Log. unclear bleibt in comparison.json, changes.json und im Excel-Change-Log sichtbar und erhält W_DELTA_UNCLEAR im Build-Prüfbericht; Warnung ist kein technischer Fehler und ändert das Completion Gate nicht. Eine ungeprüfte Legacy-Baseline mit 288 offenen Vergleichszellen erzeugt 288 unklare Deltas und keine behaupteten Marktveränderungen.
- Keine neuen Statuswerte, Pflichtfelder oder Enums. Alte Artefakte nicht überschreiben; ursprünglichen Commit zur Reproduktion verwenden. Neue Instruktionshashes für neue Läufe. Offene Kriterien-/Historienprüfungen bleiben separat; Vergleichsidentität von Quellen/Kriterien und die Darstellung der umfangreichen Restliste später gesondert prüfen.

Ein Wechsel der Baseline-Datei wird protokolliert. Ändert er die Vergleichsbasis, muss der Bericht dies benennen; keine stillschweigende Fortsetzung derselben Marktzeitreihe.

## 9. Beispiele für kritische Fälle

| Situation aus Schritt 3 | Korrekte Datenbehandlung |
|---|---|
| ABB Druck/Temperatur schon vor dem APL-Stichtag offiziell geplant | baseline_correction; keine neue Markteinführung |
| Siemens P320/P420 heute mit APL, historischer Stand offen | heutiger Claim separat; historical check offen; keine automatische new-Klassifikation |
| Prosonic-Unterlage nennt APL und zugleich CDI-RJ45 | widersprüchliche Evidenz zuordnen und Prüfung offenhalten |
| JUMO-Claim PoDL belegt | ausschließlich podl positiv; poe und ethernet_apl separat |
| Siemens MAG 8000 und Verificator nicht kompatibel | konkrete Produktrelation ablehnen; nicht die gesamte Siemens-MID-Kategorie verneinen |
| Yokogawa FSA130 Standard vs. Enhanced | Modus getrennt; Kriterien nicht pauschal übertragen |
| Quelle nennt nur NE107 oder Monitoring | Zusatzkriterium; kein Verifikations-available |
| Breite Herstellerabfrage liefert keinen passenden Treffer | Suchweg speichern; nicht alle acht Kategorien als abgeschlossen erklären |

## 10. Prüfbare Abnahmekriterien für die spätere Umsetzung

| Gegenprobe | Erwartetes Ergebnis |
|---|---|
| Vollscope Ethernet initialisiert | genau 288 eindeutige Coverage-Schlüssel |
| Nur APL, zwei Unternehmen, fünf Kategorien | genau zehn Schlüssel |
| Ein Schlüssel fehlt oder ist doppelt | technische Prüfung schlägt fehl |
| Claim verweist auf nicht existierende Quelle | technische Prüfung schlägt fehl |
| Confidence 99 ohne erfüllte Pflichtkette | keine fachliche Freigabe |
| Wort Ethernet-APL steht in einer Verneinung | kein positiver Status allein durch Wortfund |
| Suchabruf schlägt fehl | blocked oder weiter searching; nicht automatisch no_info |
| Positive Zeile fehlt im neuen Teilstand | keine automatische Entfernung |
| Ereignisdatum liegt 1999 oder am Baseline-Stichtag | keine Neuheit im späteren Updatefenster |
| Quelle ist heute abgerufen, aber undatiert | Abrufdatum ist kein Ereignisdatum |
| Snapshot nachträglich verändert | Hashprüfung schlägt fehl; Reviews ungültig |
| Kriterium abgelehnt, Funktionskette erfüllt | Kriterium zurückstufen, Funktionsclaim separat erhalten |
| Eigenes Modell spielt mehrere Rollen | review_kind bleibt self |
| Fehlende Kategorie in Verifikation | keine finale Gesamtfreigabe |
| Excel lässt sich nur im eigenen XML-Leser öffnen | keine technische Exportfreigabe |

Excel wird später mit einem unabhängigen Leser auf Blattnamen, Werte und Formatkompatibilität geprüft. Das betroffene Anzeigeverhalten wird zusätzlich visuell kontrolliert. Maximal zulässige Blattnamen und stabile ID-/Quellenzuordnungen gehören zu den Prüfungen.

Diese Gegenproben sind Abnahmeanforderungen. Sie wurden in Schritt 4 noch nicht als Softwaretests implementiert oder ausgeführt.

## 11. Migration und nächste Arbeitspakete

| Reihenfolge | Ergebnis | Grenze |
|---|---|---|
| Schritt 4, dieses Dokument | Zielstruktur und Datenvertrag | Entwurf, keine produktive Implementierung |
| Schritt 5a | versionierter Vertragsvalidator und kontrollierter Legacy-Import | ursprüngliche CSV nicht als bereits fachlich freigegeben behandeln |
| Schritt 5b | Snapshot/Review-Ableitung, Vergleich und Coverage-Prüfung | kein statusbasierter Automatismus ohne Belegkette |
| Schritt 5c | reproduzierbare APL-/PoE-/PoDL-Ausgaben und unabhängige Excel-Prüfung | zunächst kleiner klarer Scope |
| Schritt 6 | kurze Copilot-Instructions, aktive Master, Routing und Agentenprofil | auf die tatsächlich vorhandenen Skripte und Pfade abstimmen |
| Schritt 7 | vollständiger kleiner Testlauf mit realen und gezielten Gegenfällen | ein erfolgreicher technischer Lauf ersetzt keine Quellenfreigabe |
| Schritt 8 | Enterprise-Test nach Rückkehr der Mitarbeiterin | Werkzeuge, Dateiladen und Berechtigungen praktisch prüfen |
| später | eigenständige Verifikationspipeline und weitere Rechercheabdeckung | bestehende offene Claims bleiben nachvollziehbar |

Vor dem Legacy-Import wird ein Feldmapping mit expliziten Verlustwarnungen erstellt. Unbekannte Kommunikation, historische Stände, Sammelquellen oder fehlende Kriterien werden nicht erfunden. Eine Konvertierung muss alle Ursprungszeilen und ausgelassenen Felder im Importbericht nachvollziehbar machen.

Alte Prompts werden archiviert, nachdem die neue aktive Route konkret vorliegt. Ursprüngliche Knowledge-Dateien und Second-Brain-Inhalte werden nicht ungeprüft als verbindliche Anweisungen übernommen. Die Zielstruktur wird zuerst in einer überprüfbaren Änderung vorbereitet; keine automatischen Repository-Löschungen oder Migrationen durch diesen Entwurf.

## 12. Offene fachliche Grenzen

- Baseline 01 und 02 sind weiterhin nicht vollständig fachlich freigegeben.
- Historische Lücken und nicht abgeschlossene Einzelprüfungen aus 03A–03D bleiben Teil der Arbeitsstände.
- Eine teilweise geprüfte Baseline kann Infrastrukturtests ermöglichen; Berichte dürfen daraus keine Gesamt-Marktabdeckung ableiten.
- Unternehmensfunktionen, konkrete Modellverfügbarkeit und die vollständige Second-Brain-Übernahme bleiben zu prüfen.
- Dieser Entwurf empfiehlt JSON und konkrete Dateigrenzen. Nach Durchsicht wird diese Version als verbindliche Implementierungsgrundlage festgeschrieben oder gezielt angepasst.

## Quellenbasis

Projektgrundlage: freigegebener Regelstand Schritt 02, Bestandsaufnahme Schritt 01, Prüfberichte Schritt 03A–03D sowie bereitgestellte Originalprompts und Matrizen. Repositorybeobachtungen beruhen auf dem bereits untersuchten Snapshot von market-research-agent; es wurde kein neuer aktueller Remote-Stand behauptet.

Öffentliche Plattformreferenzen, geprüft am 19.10.2026:
- GitHub: Support for different types of custom instructions — https://docs.github.com/en/copilot/reference/custom-instructions-support
- GitHub: Using custom agents in your IDE — https://docs.github.com/en/copilot/how-tos/copilot-in-your-ide/use-copilot-agents/use-custom-agents

Die konkreten Zuständigkeiten, Dateiaufteilung und Freigaberegeln dieses Dokuments sind Architekturentscheidungen für dieses Projekt, keine von GitHub zugesicherte automatische Ausführung.



## FIX-09 – Historische Recherche und Stichtagsprüfung

FIX-09 (nur Ethernet; ersetzt die historische Same-Status-Freigabe aus FIX-07): Aktuellen Status und Historie zum jeweiligen Stichtag getrennt prüfen. Ein älterer gültiger Beleg bleibt zulässig; Updatefenster ist keine Altersgrenze für Verfügbarkeit. Veröffentlichung, Revision, Abruf, explizite Gültigkeit und tatsächliches Ereignis nicht gleichsetzen. Keine Datumsangabe aus Dokumentalter, Abrufdatum oder vager Ankündigung erfinden. Eine freigebende historische Entscheidung hat target_type=historical_candidate, target_id=Candidate-ID, as_of=baseline_as_of, eigene final_status/approved_scope/checks/confidence/evidence_ids/evidence_assessments und keine approved_profiles. Sie durchläuft dieselben fachlichen FIX-08-Gates für ihren eigenen Status (historisch planned und aktuell available sind zulässig). Jede entscheidende historische status-Evidenz benötigt temporal_check={as_of, method, claim_at_date, reason} mit exactem Baseline-Datum, claim_at_date=true und fachlich begründetem Bezug zur Fundstelle. method: contemporaneous_document (tatsächliche damalige Dokumentversion, nicht nur Datum), retrospective_statement (explizit rückblickende Aussage zum Zielstichtag), explicit_validity_interval (ausdrücklicher valid_from und ggf. valid_to), dated_market_event (tatsächlich bestätigtes Ereignis mit passendem Status und belegter Geltung am Zielstichtag). current_only ist kein historischer Nachweis. Alte historical_checks alleine sind kein neuer historischer Freigabebeleg. Quellen erst nach dem Zielstichtag abgerufen oder publiziert/revidiert brauchen auch bei der aktuellen Entscheidung eine explizite passende temporal_check zum Zielstichtag; zeitgenössischer Nachweis kann später abgerufen werden, aber nicht später datiert sein. Beginn/Ende der Gültigkeit müssen den Zielstichtag einschließen; gültige Altbelege nicht pauschal aussortieren. Historische und aktuelle Evidenzen können dasselbe Produkt unterschiedlich beschreiben; echte Widersprüche weiterhin nach FIX-08 klären, niemals als Kontext tarnen. Historisch-only Kandidaten: historical_only=true, provisional_status=null, keine aktuelle Kandidatenentscheidung; aktuelle Coverage weiterhin mit eigener dokumentierter Suche und Review schließen. Keine negative Schlussfolgerung aus fehlender Historie.

Historische Suchstrategie: historische Discovery (Produkt-/Variantenbezeichnungen, frühere Portfolios) → ältere Originalrevisionen, Handbücher, archivierte Herstellerseiten und Kataloge → offizielle Einführungen, Firmware-Release-Notes und Abkündigungen → konkreter Status zum Zielstichtag → historisches Review. Kein starres Suchkontingent, vorhandene passende Belege wiederverwenden. Neue Suchwege über search_purposes (nichtleere Liste aus current_status, historical_status, market_event), target_as_of=baseline_as_of bei historical_status, ggf. candidate_ids und gegenseitige Kandidaten-/Coverage-Referenzen dokumentieren. Fehlende alte Zweckmetadaten bedeuten nur current_status. FIX-04: Alternativen müssen alle ursprünglichen Zwecke und historischen Kandidaten/Bezugsstichtage abdecken; ausschließlich historische oder Ereignis-Suchfehler blockieren nicht automatisch aktuelle Coverage, bleiben separat offen und verhindern entsprechende historische/Event-Freigabe. historical_work je Kandidat optional mit research_state (not_started/searching/searched/blocked) und block_reason bei blocked. Abgeleiteter historischer work_state kann completed bei freigegebenem historischen Status oder bei ausdrücklich abgelehnter historischer Entscheidung ohne Fachstatus nach abgeschlossener dokumentierter Suche sein. Offene Fachhistorie bleibt dann offen; keine Infos ist kein historischer Produktstatus.

Marktereignisse: event_checks zusätzlich occurred=true und as_of=current_as_of, event_scope_matches, event_evidence_ids, reason; direkte passende FIX-08-Eventbelege. Nur tatsächlich eingetretene Ereignisse; frühere bloße Ankündigung ist nicht ausreichend. Exaktes event_date nur bei belegtem Tag. Bei belegtem Zeitraum event_date=null, event_date_from und event_date_to als ISO-Grenzen, beide erforderlich, inklusive. Keine Umdeutung einer Monats-/Quartalsangabe in ein exaktes Datum. Vollständiges Intervall muss baseline_as_of < from <= to <= current_as_of erfüllen; überlappende Belegintervalle nur bei gemeinsamer Schnittmenge, jedes Intervall vollständig im Fenster. Widersprüchliche Intervalle offen. Kein Ereignisdatum aus valid_from oder Dokumentdatum ableiten. Ereignisfreigabe getrennt vom aktuellen Status; event_date kann bei bestätigtem Intervall null bleiben.

Stichtagsbindung: final.json enthält baseline_id, baseline_as_of und current_as_of. Normalisierte freigegebene Baseline muss current_as_of=neuer baseline_as_of und registry.as_of=baseline_as_of erfüllen; alte fehlende Felder ausschließlich über hashgebundene normalized_run_ref und normalized_manifest_ref (path, sha256) mit Run-ID, run_hash und output_hashes.final.json nachweisen. Altstand nicht überschreiben. Frühere historische Prüfung des Altstands ersetzt nicht dessen aktuellen Stichtag. Kein Markt-Delta auf unvollständiger oder zeitlich unpassender Basis; zusätzlicher historischer Einzelclaim darf ungeprüfte Kategorie-Baseline nicht automatisch aufwerten. Bei bestätigter Einführung im Updatefenster und passendem freigegebenen Altstand gilt FIX-07-Aggregation weiter. Gleicher heutiger und historisch belegter Status bei vorher nicht erfasstem Produkt = Datenkorrektur, nicht Marktneuheit; widersprechende bereits bekannte Altstatus ohne nachgewiesenes Ereignis bleiben offen. Baseline-Audit zur Rekonstruktion mit current_as_of=baseline_as_of, heutiges Abrufdatum separat; baseline_reconstruction.json ist Entwurf zur Zeilenabstimmung, keine Freigabe. Originaldatei, IDs und Register unverändert; eine separate fachliche Freigabe und neue registrierte Baseline sind erforderlich.

### Additive Ergebnisfelder

historical_claims enthält je Kandidat candidate_id, coverage_id, product_scope_id, product_scope, scope_kind, mode, as_of, status (available/planned/not_available oder null), historical_state (supported/open), evidence_ids, work_state, gap_reason, failed_search_ids, temporal_methods. historical_tasks enthält die offenen historischen Fachclaims; auch historisch-only Kandidaten bleiben erhalten. products trägt historical_claim, current_as_of und die kompatiblen historischen Kurzfelder. Historische Entscheidungen erhalten im evidence_review das Ziel historical_candidate, as_of und temporal_check; historische Freigabe nur auf dieser Zeile. event_intervals im Vergleich und event_date_from/to in product_changes.events behalten die Belegintervalle. Excel erweitert bestehende Quellentabelle, Prüfstand und Delta-Log; keine neuen Sheets. Baseline-Rekonstruktionsentwurf enthält Originalzeilen und geprüfte zugeordnete Einzelclaims (nur explizite origin.source_row, baseline_id, input_sha256), unzugeordnete geprüfte Claims, Coverage und Freigabehinweis. Baseline-Registrierung bleibt getrennt. Keine Veränderung der Originale, keine automatische Inhaltsprüfung; Schema 1.0/Regelstand 1.1 bleiben strukturell kompatibel, fehlende neue historische Freigaben nicht erfinden. Neue Instruktionshashes für neue Läufe.

## FIX-11 – Berichtskennzahlen und Delta-Darstellung

Ethernet: stabile Quellenidentität pro product_scope_id/scope_kind/mode plus exakte URL (alternativ kontrollierte interne Referenz) und Veröffentlichungs-/Revisionsdatum. Doppelte gleiche Referenzen deduplizieren; vergleichbare vorhandene Hashes berücksichtigen; fehlender Hash allein ist keine Revision. Fehlende/mehrdeutige Identität => unclear/unresolved/unknown, W_COMPARE_IDENTITY_OPEN. Kriterien anhand stabiler Produktidentität, key, freigegebenem value und unit vergleichen; lauflokale IDs nur als Referenzen. Bei nicht freigegebenen/mehrdeutigen Kriterien keine Änderung erfinden. Sonstige bisherige Prioritäten und Gates unverändert; Verifikation unverändert.

report_metrics.json ist additiver deterministischer Export aus final, vollständigem Vergleich und Befunden, hashgebunden im Manifest; keine neue operative Datenquelle. Statuspartition je Technologie, Arbeitsfortschritt orthogonal, open positive/planned separat. Delta-Zählbasis ist Vereinigung der Vergleichspositionen; unverändert einschließlich unverändert dokumentiertem no_info bleibt intern; Produkt-Claims und Coverage-Deltas getrennt, auch bestätigte Einzelereignisse bei unklarer Coverage. Historie aus historical_tasks, eindeutige betroffene Coverage; Suchfehler aus search_failure_summary; fehlende Kennzahlendaten null. KROHNE-Vergleich nur bei APL und KROHNE im Scope, keine Marktanteile. Sechs Summary-Abschnitte, Zahlen als numerische Excel-Zellen. Change-Log 24 Spalten, eine Zeile pro nicht unveränderter Coverage, Delta-/Markt-/Ursachenlabels DE/EN, Priorität Markt/Einzelereignis, Baseline-Korrektur, Datenänderung, Scope, unklar. Innerhalb Gruppe APL/PoE/PoDL dann Coverage-ID. Alt-/Neustatus, Profile, Produkte, Arbeit getrennt; Gründe aus belegten Feldern/Befunden; Produktdetails mit alten/neuen Status und Ursache; Quellenreferenzen getrennt aus dem tatsächlich verwendeten Altstand und aktuellen final. Kein Auflösen alter IDs gegen aktuelle Quellen. Schema/Regelstand unverändert; alte Artefakte nicht überschreiben, keine Baseline-Promotion.

## FIX-12 – Excel-Druck- und Präsentationsvertrag

`excel_layout.py` ergänzt abgeleitete Sheet-Deskriptoren mit print_layout (paper_size 9=A4, 8=A3; landscape; fit oder scale; vollständiger dynamischer print_area; repeat_rows/cols; row_breaks; header/footer; horizontal_centered) und freeze_col. Keine Änderung fachlicher Datenfelder, JSON-Claims, Vergleiche, Metriken oder Blattanzahl. Matrizen: Spaltenbreiten 23+21 pro Prinzip, A4 bis 140 Breiten-Einheiten, sonst A3, fitToWidth=1/fitToHeight=0, Freeze B5, Drucktitel Zeilen 1–4 und A, Filter ab Zeile 4 bis letzte Unternehmenszeile ohne Legende. Quellen D2/A:C; Delta C2/A:D; Prüfstand C2/A:B; jeweils Drucktitel Zeile 1, A3, 100 % und bestehende Filter. Management Summary A4 fit width, Freeze A3, Drucktitel 1–2, Abschnittsgrenzen als advisory manuelle Umbrüche (Excel kann sie bei Fit-to-page ignorieren); keine feste Seitenzahl. OOXML-Druckbereich und -titel über lokale Defined Names, korrekte Maskierung von Blattnamen und Header-Steuercodes. Druckfarben: dekorative Titel/Kopfzeilen #005CA8, Rahmen #788991, dezenter Untertitel #E4E8EA (aus bereitgestellter Abbildung angenähert, keine verbindliche CI-Farbfreigabe); unveränderte semantische Füllfarben. Zeilenhöhe heuristisch, max 409 pt; W_LAYOUT_OVERFLOW mit Zelladresse, keine Kürzung. E_XLSX_CELL_LIMIT bei >32767 UTF-16-Einheiten, Export verweigern, Eingabedaten unverändert. Lange Run-ID in Footer gekürzt mit Hash; vollständige Run-ID in Bericht/Manifest. Manifest print_layout_version/layout_warning_count sind technische Metadaten, keine visuelle Abnahme. Keine zusätzlichen produktiven Python-Abhängigkeiten.
