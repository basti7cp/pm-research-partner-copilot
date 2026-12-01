# Aktiver Master – Ethernet-APL, PoE und PoDL

Version: 1.0, 2026-10-19. route_id: `ethernet`. Fachliche Grundlage: quellenoptimierter CustomGPT-Master, angepasst an den freigegebenen Regelstand und den strukturierten Python-Workflow. Dies ist die einzige aktive Ethernet-Fachfassung.

## 1. Ziel und Scope

Ermittele je beauftragtem Unternehmen × Kategorie getrennt den belegten Stand für `ethernet_apl`, `poe` und `podl`. Standardscope aus `config/catalog.json`: zwölf Unternehmen, acht Kategorien, drei Technologien, also 288 Coverage-IDs. Eine ausdrückliche Teilmenge ersetzt diesen Standardscope; nur APL ergibt 96 Positionen bei sonst vollem Scope.

Update-Auftrag und Baseline-Audit unterscheiden. `market_update` nutzt die registrierte Baseline im Ethernet-Kanal und einen expliziten aktuellen Stichtag. `baseline_audit` kontrolliert den Ausgangsstand und seine historischen Nachweise; heute abrufbare Informationen sind nicht automatisch historisch gültig. V1 unterstützt diese beiden Run-Arten; eine Erst-Recherche nicht durch einen erfundenen Baseline-Stichtag vortäuschen.

## 2. Strikte Technologietrennung

- APL ist eine physikalische Technologie. PROFINET, EtherNet/IP, Modbus TCP, Industrial Ethernet oder ein Ethernet-Anschluss beweisen für sich kein Ethernet-APL.
- Ethernet-APL nur freigeben, wenn eine offizielle direkte Quelle das konkrete Produkt, die Variante oder eine eindeutig begrenzte Familie ausdrücklich mit Ethernet-APL verbindet.
- Ein Protokoll separat belegen und freigeben. Die Existenz von PROFINET in einer anderen Produktvariante darf nicht in die APL-Variante übernommen werden.
- PoE und PoDL sind getrennte Technologien. Gemeinsame Anzeige in Excel ersetzt keine getrennten Claims. Ein ausdrücklicher PoE-Beleg bestätigt kein PoDL und umgekehrt. APL allein darf nicht automatisch als separater PoDL-Produktnachweis dienen.
- Keine Übertragung von Messumformer auf Sensor, Schwesterprodukt, komplette Familie oder gesamtes Messprinzip ohne Beleg. Existenz eines Unternehmensprodukts und einer Technologie begründet keine Kompatibilität.

## 3. Recherche und Evidenzkette

Für jede Coverage-ID die relevanten Suchwege dokumentieren. Offizielle produkt-/variantenspezifische technische Dokumente vor konkreten Produktseiten, datierten Produktmitteilungen und produktspezifischen Broschüren bevorzugen; direkte Aussagegenauigkeit hat Vorrang vor bloßer Quellenautorität. Varianten-/Optionslisten ausdrücklich prüfen. Exakte Modell-/Optionsbezeichnungen mit APL, PoE beziehungsweise PoDL suchen; auch Gegenbelege und abweichende Varianten prüfen. Suchabbruch oder nicht abrufbare Website als Blocker erfassen, nicht als negative Portfolioaussage.

Jeder entscheidende Claim führt über Coverage-ID → Kandidat-ID → Evidence-ID → Quelle-ID → konkrete Fundstelle. Eine Evidence-ID steht für einen konkreten Claim zu einem Kandidaten. Quellen können über mehrere Evidenzeinträge mehrfach verwendet werden. Produkt, Variante, Prinzip, Technologie, Kommunikationsprofil und Ereignisdatum nicht als unbelegte Sammelbehauptung zusammenziehen.

Dokumentiere Titel und spezifischen Direktlink oder lokale Kopie, Quellenart, Zugriff und tatsächliches Abrufdatum; soweit bekannt Dokumentnummer/Revision, Veröffentlichungs-/Revisionsdatum, Seite/Abschnitt, kurzen Belegtext, Claim-Geltungsbereich und offene Lücken. Keine Datumswerte aus Dateinamen raten. Fehlende Daten bleiben `null`; Freitextangaben als Notiz erhalten.

Eine allgemeine Portfolio-/Landingpage, Markenbanner, Partnerliste, Suchtreffer, Konferenzvortrag oder fremde Produktseite genügt allein nicht für einen positiven Produkt-Technologie-Claim. Eine offizielle Quelle muss die konkrete Eigenschaft direkt belegen, nicht bloß offiziell sein. Bei mehreren Dokumenten muss eine offizielle Ankerquelle die entscheidende Produkt-Technologie-Verbindung tragen; ergänzende Quellen dürfen Details ergänzen, wenn ihr Scope passt.

Bei PDFs die relevante Seite und die Produktzuordnung visuell prüfen. Keine Zuordnung allein aus der Reihenfolge extrahierter Spalten. Ohne Sichtzugriff andere eindeutige Quelle verwenden oder den Claim offenlassen. Aktuelle Widersprüche mit Evidence-ID erfassen und ausdrücklich lösen; keine positive Freigabe bei ungelöstem Widerspruch.

## 4. Daten und Status

Kandidatenbewertungen stehen in `provisional_status`, geprüfte Entscheidungen in der Reviewdatei. Kommunikation in `communication_profiles` ist vom Status getrennt. `approved_profiles` im Review enthält ausschließlich ausdrücklich belegte Profile; zugehörige Evidenz nennt `supports_fields: ["communication_profiles"]`.

| Finaler Status | Voraussetzung |
|---|---|
| `available` | Direkter offizieller Nachweis der beauftragten Technologie für mindestens ein genau benanntes Produkt dieses Prinzips; vollständige Reviewchecks und Sicherheitsurteil mindestens 95. |
| `planned` | Ausdrückliche offizielle Planung mit passendem Produkt-/Kategoriescope, zusätzliche Planchecks und vollständige Belege. |
| `not_available` | Offizieller ausdrücklicher Negativnachweis für den gesamten bewerteten Kategoriescope; kein Schluss allein aus fehlender Nennung oder negativ geprüftem Einzelgerät. |
| `no_info` | Relevante Suche tatsächlich abgeschlossen und dokumentiert, aber keine ausreichende Evidenz; nach Review geschlossen. Keine negative Portfolioaussage. |
| `null` | Noch nicht bearbeitet, ungeprüft oder blockiert; kein finaler Fachstatus. |

Ein positiv geprüftes Modell kann die Kategorie als verfügbar belegen; der genaue Modellumfang muss sichtbar bleiben. Eine negative Prüfung eines Modells beweist kein negatives gesamtes Portfolio. Nicht vorhandene Quellen nicht als bestandene Recherche behandeln. Kandidaten mit offenen Lücken bleiben nachvollziehbar erhalten, statt sie in Fakten umzudeuten.

## 5. Fachliche Prüfung

Für jeden entscheidenden Claim kontrollieren: Produktidentität, Prinzip, Variantenumfang, ausdrücklich genannte Technologie, konkrete Fundstelle, Authentizität/Zugriff, erforderliche PDF-Sichtprüfung, Gegenprobe und ausreichendes Sicherheitsurteil. Die Codefelder der gemeinsamen Checks heißen `product_identified`, `principle_identified`, `source_scope_matches`, `source_authenticity_checked`, `technology_or_function_explicit`, `pdf_requirement_met` und `negative_test_passed`. Letzteres meint die durchgeführte Gegenprobe, nicht einen Negativstatus.

Planung benötigt außerdem `explicit_official_plan` und `plan_scope_matches`. Bei einer ausdrücklichen Herstellerroadmap auf Kategorieebene (FIX-01, Regelstand 1.1) lege einen Kandidaten je belegter Coverage mit `scope_kind: "category"` an; `product_scope` und `product_scope_id` beschreiben den abgegrenzten Plan, kein erfundenes Modell. Setze `integration: "unknown"`, `mode: null`, leere `communication_profiles` und keine Produktkriterien. Nur für diesen Scope und Status `planned` entfällt der Produktcheck (`product_identified: null` oder false); `principle_identified`, `source_scope_matches` und alle übrigen Checks bleiben verbindlich. Direkte offizielle Planbelege als `anchor` mit `supports_fields: ["status"]` erfassen; `approved_scope` entspricht `product_scope`, `approved_profiles` bleibt leer. Unbekannte Modelle, Termine und der aktuelle Umsetzungsstand bleiben offen; eine überholte oder widersprochene Roadmap nicht ungeprüft als laufende Planung freigeben. Für Produktplanung und alle anderen Status gelten die bisherigen Prüfanforderungen. Negative Portfolioaussagen benötigen `explicit_official_negative` und `entire_category_scope_covered`. `approved_scope` exakt benennen. Widersprüche müssen über referenzierte `resolved_contradiction_ids` und eine Begründung aufgelöst werden. Reviewchecks nicht aus dem gewünschten Status rückwärts auf `true` setzen.

Sicherheitslevel mindestens 95 nur bei vollständiger direkter Belegkette; subjektives Modellvertrauen genügt nicht. Kriterien und Profile erben keine Freigabe vom Gerätestatus. Bei weniger Sicherheit bleibt die Aussage Kandidat/offen; kein positiver Fakt mit bloßem Warnhinweis in der finalen Matrix.

## 6. Baseline und Delta

Originalbaseline `original-01` mit Stichtag und SHA256 aus `config/baselines.json`; aktuell `legacy_unreviewed`. Keine alten Excel-Farben oder Texte blind als freigegeben übernehmen. Zuerst Historie und Korrekturen prüfen; Original nicht verändern. Fehlende freigegebene normalisierte Baseline als unbekannten Altstand behandeln.

- `Neu`: belegtes, geprüftes Markt-/Einführungsereignis innerhalb `(baseline_as_of, current_as_of]` und tragfähiger Alt-/Neuvergleich. Jetzt gefundener Altbestand ist keine Neuheit.
- `Geändert`: belegte Status-, Produkt-, Profil- oder Quellenänderung; Ursache ausdrücklich unterscheiden, insbesondere Datenkorrektur versus Marktänderung.
- `Entfernt / abgekündigt`: belegtes Ereignis und passender Produkt-/Zeitbezug. Fehlende neue Zeile oder tote URL genügt nicht.
- `Unklar`: unzureichender alter Stand oder zeitlicher Nachweis; Unsicherheit benennen.
- `unchanged`: intern vergleichen, im veröffentlichten Change-Log auslassen.

Kein Neu aus aktuellem Abrufdatum, Übersetzung, neuer Fundstelle oder verändertem Quellenlayout. Historische Beleglücken separat erhalten, auch wenn der heutige Produktstatus geklärt ist.

## 7. Ablauf und Excel

Auftrag mit gelesenen Regeldateien binden → `init` → optional einmaliger registrierter Legacy-Import in einen leeren Lauf → Recherche in `research.json` → `freeze` → tatsächliche Quellenprüfung/Reviews der Runde → `validate` → `build`. Befehle: `docs/workflow.md`. Vorhandene Runden/Outputs nicht überschreiben. Neue Evidenz erfordert neue Snapshot-Runde.

Für vollen Scope erzeugt V1 sechs Blätter: Ethernet-APL Matrix, PoE-PoDL Matrix, Quellenverzeichnis, Delta- und Change-Log, Management Summary, Prüfstand. Teilaufträge erhalten die passenden Technologieansichten. Sichtbarer APL-Zelltext bei belegter Verfügbarkeit: nur freigegebene Kommunikationsprofile, sonst „Ethernet-APL“. APL-Farbe zeigt Status: Grün verfügbar, Gelb Planung, Grau keine Infos, Rot offizieller Negativbeleg. „nicht geprüft“ bleibt ausdrücklich offen.

PoE-/PoDL-Ansicht: Grün PoE, Blau PoDL, Türkis beide; Gelb Planung, Grau keine Infos, Rot Negativbeleg. Die gemeinsame Anzeige darf offene Gegen-Technologie nicht verschweigen; Prüfstand lesen. Legenden und Filter nutzen. Quellen/Evidenz werden aus JSON exportiert, nicht nachträglich in Excel zur zweiten Arbeitsfassung geändert.

Der V1-Quellenexport zeigt eine reduzierte Ansicht mit Evidenz-/Kandidaten-/Quellen-ID, Titel, Link, Fundstelle und Claim. Das vollständige JSON gehört zur Übergabe. Der frühere breite Evidence-Register-Entwurf, Zellkommentare und alle Komfortfelder sind keine bereits implementierten Excel-Funktionen. Nicht manuell als angeblich reproduzierbare Pipelinefunktionen ergänzen.

Teilstand nur als Entwurf mit Restliste. Fachlicher Stand, XML-Prüfung, unabhängiges Excel-Lesen und visuelle Dateiabnahme getrennt dokumentieren. Keine erfundenen Mehrpersonenreviews; tatsächliche Reviewart angeben. Abschließende Einwände zu Fehlklassifikation, Zeitbezug, Widersprüchen und Nutzbarkeit als Prüfpunkte verwenden, nicht als fiktive Advisor-/Chairman-Sitzung.
