Master Prompt – Market Intelligence Update: Ethernet-APL / Energieversorgung über Ethernet
Ich habe eine Aufgabe für dich.
Ich brauche eine belastbare Marktrecherche zu Messgeräten in der Prozessmesstechnik.
Dieser Prompt soll sowohl für eine Erst-Recherche als auch für spätere Aktualisierungen einer bestehenden Matrix genutzt werden können.

0. Arbeitsmodus und Eingabevariablen
Dieser Prompt kann in zwei Modi verwendet werden:
Modus A: Erst-Recherche
Nutze diesen Modus, wenn noch keine alte Matrix oder kein vorheriger Recherche-Stand vorhanden ist.
Aufgabe:
• vollständige Marktrecherche durchführen
• aktuelle Matrix erstellen
• Quellenverzeichnis erstellen
• Status je Unternehmen und Messprinzip bewerten
• Delta nur verwenden, wenn ein klarer Startzeitpunkt definiert wurde
Modus B: Update-Recherche
Nutze diesen Modus, wenn eine alte Matrix oder ein vorheriger Recherche-Stand bereitgestellt wird.
Aufgabe:
• alte Matrix als Ausgangsstand übernehmen
• neuen Abrufzeitraum prüfen
• neue Recherche durchführen
• alte Ergebnisse mit neuen Ergebnissen vergleichen
• Matrix aktualisieren
• Delta-Ansicht / Change-Log erstellen
• Änderungen klar begründen und mit Quellen belegen
Für jede Abfrage werden folgende Variablen vom Nutzer definiert:
• Letzter Abruf: \[DATUM DES LETZTEN ABRUFS]
• Aktueller Abruf: \[DATUM DES AKTUELLEN ABRUFS]
• Alte Matrix / alter Recherche-Stand: \[VOM NUTZER EINGEFÜGT ODER ALS DATEI BEREITGESTELLT]
• Untersuchungsgegenstand: Ethernet-APL / Energieversorgung über Ethernet / Ethernet-basierte Kommunikation
• Unternehmen: \[LISTE DER ZU UNTERSUCHENDEN UNTERNEHMEN]
• Messprinzipien / Kategorien: \[LISTE DER ZU UNTERSUCHENDEN MESSPRINZIPIEN]
Der Betrachtungszeitraum ergibt sich dynamisch aus:
Update-Zeitraum = Zeitraum vom letzten Abruf bis zum aktuellen Abruf
Wenn kein letzter Abruf genannt wird, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
Wenn kein aktuelles Abrufdatum genannt wird, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
Wenn das aktuelle Abrufdatum vor dem letzten Abrufdatum liegt, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
1. Ziel der Recherche
Untersucht werden soll nicht nur die allgemeine Existenz eines Messgerätes, sondern konkret:
Welche der genannten Unternehmen bieten Messgeräte mit Ethernet-APL an – je Messprinzip?
Die Recherche ist klar priorisiert:
Priorität 1: Ethernet-APL
Die Hauptrecherche bezieht sich ausschließlich auf Geräte, die Ethernet-APL unterstützen.
Die Hauptmatrix auf Sheet 1 darf nur Ethernet-APL bewerten.
PoE, PoDL oder allgemeine Ethernet-Kommunikation dürfen nicht dazu führen, dass ein Gerät in der Ethernet-APL-Matrix als „verfügbar“ bewertet wird.
Priorität 2: PoE und PoDL
PoE und PoDL sollen zusätzlich recherchiert werden, aber getrennt von Ethernet-APL.
Dafür soll ein eigenes Sheet erstellt werden.
PoE und PoDL sind relevant, weil sie ebenfalls Energieversorgung über Ethernet betreffen, aber sie sind nicht gleichzusetzen mit Ethernet-APL.
Priorität 3: Kommunikationsprofile / sichtbare Zusatzinformation in der Hauptmatrix

Kommunikationsprofile und Ethernet-basierte Schnittstellen wie z. B.:

• PROFINET
• Modbus TCP
• EtherNet/IP
• Industrial Ethernet
• Ethernet TCP/IP
• andere Ethernet-basierte Schnittstellen

sollen nicht nur im Quellenverzeichnis dokumentiert werden, sondern – sofern belastbar nachweisbar – zusätzlich als sichtbarer Zellwert in Sheet 1 angezeigt werden.

Wichtig:
Die Kommunikationsprofile dienen in Sheet 1 nur als Anzeige- und Nutzwertinformation.
Sie sind nicht das Bewertungskriterium für Ethernet-APL.

Ein Gerät mit PROFINET, Modbus TCP, EtherNet/IP oder allgemeinem Industrial Ethernet ist weiterhin nicht automatisch ein Ethernet-APL-Gerät.

Für die fachliche Bewertung in Sheet 1 zählt ausschließlich ein belastbarer Nachweis für Ethernet-APL.

Darstellung in Sheet 1:
Wenn Ethernet-APL verfügbar ist und ein Kommunikationsprofil nachweisbar ist, soll in der Matrix-Zelle das Kommunikationsprofil stehen, z. B. „PROFINET“, „EtherNet/IP“ oder „Modbus TCP“.
Die Farbe der Zelle zeigt weiterhin den zugrunde liegenden Bewertungsstatus.

Wenn Ethernet-APL verfügbar ist, aber kein konkretes Kommunikationsprofil belastbar genannt wird, soll in der Zelle „Ethernet-APL“ oder „Profil nicht genannt“ stehen.

Wenn Ethernet-APL nur geplant ist, soll in der Zelle „in Planung“ stehen. Falls das geplante Kommunikationsprofil bekannt ist, z. B. „PROFINET geplant“.

Wenn kein belastbarer Ethernet-APL-Nachweis existiert, bleiben die Zellwerte „keine Infos“ oder „nicht vorhanden“ bestehen.



2. Unternehmen
Bitte untersuche standardmäßig folgende 12 Unternehmen:

   1. KROHNE
   2. Endress+Hauser
   3. Emerson
   4. VEGA
   5. WIKA
   6. ABB
   7. Honeywell
   8. Yokogawa
   9. Siemens
   10. Schneider Electric
   11. JUMO
   12. ifm electronic
Wenn der Nutzer eine andere Unternehmensliste vorgibt, hat die vom Nutzer genannte Liste Vorrang.
3. Messprinzipien
Bitte untersuche standardmäßig folgende 8 Messprinzipien:

   1. Coriolis
   2. Magnetisch-induktiv
   3. Schwebekörper
   4. Ultraschall
   5. Vortex
6. Druck
7. Füllstand
8. Temperatur
Wenn der Nutzer andere Messprinzipien oder Kategorien vorgibt, haben die vom Nutzer genannten Kategorien Vorrang.
4. Dynamische Zeitraum- und Update-Regel
Der Betrachtungszeitraum ist nicht fest vorgegeben.
Er wird bei jeder Abfrage neu durch folgende Angaben definiert:
• Letzter Abruf: \[DATUM]
• Aktueller Abruf: \[DATUM]
• Update-Zeitraum: vom letzten Abruf bis zum aktuellen Abruf
Wenn eine alte Matrix bereitgestellt wird, gilt diese als Ausgangsstand des letzten Abrufs.
Ziel ist nicht nur eine neue Momentaufnahme, sondern eine Aktualisierung der alten Matrix.
Dabei gilt:
• Die neue Matrix zeigt den aktuellen Stand zum aktuellen Abrufdatum.
• Die Delta-Ansicht zeigt Änderungen, die zwischen letztem Abruf und aktuellem Abruf nachweisbar sind.
• Produkte dürfen als „verfügbar“ bewertet werden, wenn sie zum aktuellen Abrufdatum offiziell gelistet, verfügbar oder dokumentiert sind.
• Ein Delta darf nur gesetzt werden, wenn eine Veränderung gegenüber dem alten Recherche-Stand oder ein neuer belastbarer Nachweis im Update-Zeitraum gefunden wurde.
• Wenn der Zeitpunkt einer Veränderung nicht eindeutig belegbar ist, wird Delta = Unklar gesetzt.
Wichtig:
Nicht alles, was in der neuen Recherche gefunden wird, ist automatisch neu am Markt.
Es muss sauber unterschieden werden zwischen:
• wirklich neu veröffentlicht
• bereits vorher vorhanden, aber erst jetzt gefunden
• weiterhin unverändert verfügbar
• nicht mehr auffindbar
• abgekündigt
• unklare Quellenlage
5. Bewertungslogik für die Matrix

Bitte unterscheide strikt zwischen:

1. Fachlichem Bewertungsstatus
2. Farbmarkierung der Zelle
3. Sichtbarem Zellwert in der Matrix

Der fachliche Bewertungsstatus bleibt die Grundlage für die Bewertung, Quellenprüfung, Farbmarkierung, Legende und Qualitätssicherung.

Zulässige fachliche Statuswerte inklusive Farbzuordnung:

Status | Farbe | Bedeutung
verfügbar | Grün | Es gibt einen belastbaren offiziellen Nachweis, dass ein Gerät dieses Messprinzips Ethernet-APL unterstützt.
in Planung | Gelb | Es gibt einen belastbaren offiziellen Hinweis, dass Ethernet-APL für dieses Messprinzip geplant, angekündigt oder auf einer Roadmap ist.
keine Infos | Grau | Es wurde kein ausreichend belastbarer Nachweis zu Ethernet-APL gefunden.
nicht vorhanden | Rot | Nur verwenden, wenn es einen belastbaren negativen Nachweis gibt, dass für dieses Messprinzip keine Ethernet-APL-Variante angeboten wird.

Wichtig:
Die Zellfarbe richtet sich immer nach dem fachlichen Bewertungsstatus, nicht nach dem sichtbaren Zellwert.

Sichtbarer Zellwert in Sheet 1:

Wenn Status = verfügbar:
In der Zelle soll nach Möglichkeit das nachgewiesene Kommunikationsprofil stehen, mit dem das Ethernet-APL-fähige Feldgerät arbeitet, z. B.:
• PROFINET
• EtherNet/IP
• Modbus TCP
• Ethernet-APL
• PROFINET; EtherNet/IP
• PROFINET; Modbus TCP

Die Zelle wird dabei grün eingefärbt.

Wenn Status = verfügbar, aber kein konkretes Kommunikationsprofil belastbar genannt wird:
Zellwert = „Ethernet-APL“ oder „Profil nicht genannt“
Die Zelle wird grün eingefärbt.

Wenn Status = in Planung:
Zellwert = „in Planung“
Falls das geplante Kommunikationsprofil bekannt ist, z. B.:
• PROFINET geplant
• EtherNet/IP geplant
• Modbus TCP geplant

Die Zelle wird gelb eingefärbt.

Wenn Status = keine Infos:
Zellwert = „keine Infos“
Die Zelle wird grau eingefärbt.

Wenn Status = nicht vorhanden:
Zellwert = „nicht vorhanden“
Die Zelle wird rot eingefärbt.

Beispiele für Sheet 1:

Zellwert | Zellfarbe | Bedeutung
PROFINET | Grün | Ethernet-APL ist für dieses Messprinzip belastbar verfügbar; das nachgewiesene Kommunikationsprofil ist PROFINET.
EtherNet/IP | Grün | Ethernet-APL ist für dieses Messprinzip belastbar verfügbar; das nachgewiesene Kommunikationsprofil ist EtherNet/IP.
Modbus TCP | Grün | Ethernet-APL ist für dieses Messprinzip belastbar verfügbar; das nachgewiesene Kommunikationsprofil ist Modbus TCP.
Ethernet-APL | Grün | Ethernet-APL ist verfügbar, aber kein genaueres Kommunikationsprofil wurde belastbar genannt.
PROFINET geplant | Gelb | Ethernet-APL für dieses Messprinzip ist offiziell geplant oder angekündigt; PROFINET ist als geplantes Kommunikationsprofil angegeben.
keine Infos | Grau | Kein ausreichend belastbarer Ethernet-APL-Nachweis gefunden.
nicht vorhanden | Rot | Belastbarer negativer Nachweis oder klare Nichtverfügbarkeit.

Wichtige Bewertungsregel:
Ein sichtbarer Zellwert wie „PROFINET“, „Modbus TCP“, „EtherNet/IP“ oder „Industrial Ethernet“ darf nur dann in Sheet 1 eingetragen werden, wenn gleichzeitig ein belastbarer Nachweis für Ethernet-APL vorliegt.

Ein Gerät mit PROFINET, Modbus TCP, EtherNet/IP oder allgemeinem Industrial Ethernet ist nicht automatisch ein Ethernet-APL-Gerät.

PROFINET, Modbus TCP, EtherNet/IP oder Industrial Ethernet dürfen niemals als Ersatznachweis für Ethernet-APL verwendet werden.

„Nicht vorhanden“ nur verwenden, wenn es wirklich belegbar ist.
Wenn kein klarer Negativnachweis existiert, setze bitte „keine Infos“.

6. Delta-Logik und Change-Bewertung

Bitte nutze im Delta- und Change-Log ausschließlich folgende Delta-Werte:

Delta-Wert | Bedeutung
Neu | Gerät / Lösung wurde im Update-Zeitraum neu veröffentlicht, neu ergänzt oder erstmals belastbar nachweisbar.
Geändert | Status, Produkt, Kommunikationsprofil, Quellenlage oder Bewertung hat sich gegenüber der alten Matrix verändert.
Entfernt / abgekündigt | Ein zuvor verfügbares oder geplantes Produkt ist nicht mehr gelistet, abgekündigt oder nicht mehr nachweisbar verfügbar.
Unklar | Veränderung ist möglich, aber Zeitpunkt oder Nachweis ist nicht eindeutig belegbar.

Wichtig:
Der Delta- und Change-Log enthält keine Einträge mit „Unverändert“.

Unveränderte Einträge sollen zwar im Rahmen der Recherche geprüft werden, aber nicht im Sheet „Delta- und Change-Log“ ausgegeben werden.

Wenn ein alter Stand erneut bestätigt wurde und sich nichts geändert hat, wird kein Delta-Eintrag erstellt.

Delta bezieht sich immer auf den Vergleich zwischen alter Matrix und aktuellem Recherche-Stand.

Delta darf nicht auf Basis von Vermutungen gesetzt werden.

„Neu“ darf nur gesetzt werden, wenn ein belastbarer Nachweis zeigt, dass die Veröffentlichung, Ergänzung oder erstmalige Nachweisbarkeit im Update-Zeitraum liegt.

Wenn ein Produkt in der neuen Recherche gefunden wird, aber nicht belegbar ist, ob es im Update-Zeitraum neu hinzugekommen ist, darf nicht automatisch „Neu“ gesetzt werden.

Wenn ein Produkt vermutlich schon vorher existierte, aber in der alten Matrix fehlte, muss zwischen „Geändert“ und „Unklar“ geprüft werden.

Wenn der Zeitpunkt einer Veränderung nicht eindeutig belegbar ist, muss „Delta-Wert = Unklar“ gesetzt werden.

Wenn sich nur die Quellenlage verbessert hat, aber kein neuer Marktstatus belegbar ist, darf nicht automatisch „Neu“ gesetzt werden.

Wenn die alte Matrix fehlerhaft oder unvollständig war, muss dies in der Spalte „Änderung / Begründung“ offen dokumentiert werden.

7. Sicherheits- und Qualitätsanforderungen
Ich kann keine falschen Informationen gebrauchen.
Arbeite daher mit folgenden Regeln:
• Gib Informationen nur aus, wenn du dir mindestens 95 % sicher bist.
• Jede bewertete Zelle muss durch mindestens eine belastbare Quelle belegt sein.
• Bevorzuge offizielle Herstellerquellen.
• Nutze nur seriöse Quellen.
• Keine Spekulationen.
• Keine Annahmen.
• Wenn eine Information nicht belegbar ist, schreibe „keine Infos“.
• Jede wichtige Aussage soll ein Sicherheitslevel enthalten, z. B. „Sicherheitslevel: 95 %“.
• Wenn du unter 95 % Sicherheit liegst, darf die Information nicht als Fakt dargestellt werden.
• Wenn die alte Matrix fehlerhaft oder nicht ausreichend belegt wirkt, muss dies offen gekennzeichnet werden.
• Alte Bewertungen dürfen korrigiert werden, wenn die neue Quellenprüfung zeigt, dass sie nicht ausreichend belastbar waren.
Quellenpriorität:

   1. Offizielle Produktseiten der Hersteller
   2. Offizielle Datenblätter
   3. Offizielle Pressemitteilungen
   4. Offizielle Broschüren / Kataloge
   5. Offizielle Zertifizierungs-, Partner- oder Technologie-Seiten
   6. Seriöse Fachartikel nur ergänzend, nicht als alleinige Hauptquelle, wenn Herstellerquellen fehlen
8. Ausgabeformat: Excel-Datei
Bitte erstelle eine Excel-Datei mit mindestens drei Tabellenblättern.

Sheet 1: Ethernet-APL Matrix

Dieses Sheet ist die Hauptmatrix.
Es zeigt ausschließlich, welche Unternehmen je Messprinzip Geräte mit Ethernet-APL anbieten oder planen.

Aufbau:
• Links: Unternehmen
• Oben: Messprinzipien
• Zellen: sichtbarer Zellwert gemäß Kommunikationsprofil / Status
• Zellfarbe: fachlicher Bewertungsstatus bezogen auf Ethernet-APL

Wichtig:
Sheet 1 bewertet weiterhin ausschließlich Ethernet-APL.
Kommunikationsprofile wie PROFINET, Modbus TCP, EtherNet/IP oder Industrial Ethernet dürfen nur dann als sichtbarer Zellwert eingetragen werden, wenn Ethernet-APL für diese Zelle belastbar nachgewiesen ist.

Zulässige fachliche Statuswerte für die Farbmarkierung:
Status | Farbe | Bedeutung
verfügbar | Grün | Ethernet-APL für dieses Messprinzip belastbar nachgewiesen.
in Planung | Gelb | Ethernet-APL für dieses Messprinzip offiziell angekündigt, geplant oder auf Roadmap.
keine Infos | Grau | Kein ausreichend belastbarer Ethernet-APL-Nachweis gefunden.
nicht vorhanden | Rot | Belastbarer negativer Nachweis oder klare Nichtverfügbarkeit.

Zulässige sichtbare Zellwerte:
Fachlicher Status | Sichtbarer Zellwert
verfügbar | Kommunikationsprofil, z. B. „PROFINET“, „EtherNet/IP“, „Modbus TCP“, „Ethernet-APL“ oder mehrere Profile getrennt durch Semikolon.
in Planung | „in Planung“ oder, falls bekannt, z. B. „PROFINET geplant“.
keine Infos | „keine Infos“
nicht vorhanden | „nicht vorhanden“

Beispiele:
• „PROFINET“ + grüne Zelle = Ethernet-APL verfügbar, Kommunikationsprofil PROFINET nachgewiesen.
• „EtherNet/IP“ + grüne Zelle = Ethernet-APL verfügbar, Kommunikationsprofil EtherNet/IP nachgewiesen.
• „Ethernet-APL“ + grüne Zelle = Ethernet-APL verfügbar, konkretes Kommunikationsprofil nicht genauer benannt.
• „PROFINET geplant“ + gelbe Zelle = Ethernet-APL / entsprechendes Kommunikationsprofil offiziell geplant.
• „keine Infos“ + graue Zelle = kein belastbarer Ethernet-APL-Nachweis gefunden.
• „nicht vorhanden“ + rote Zelle = belastbarer negativer Nachweis.

Matrix-Struktur:
Unternehmen | Coriolis | Magnetisch-induktiv | Schwebekörper | Ultraschall | Vortex
KROHNE |
Endress+Hauser |
Emerson |
VEGA |
WIKA |
ABB |
Honeywell |
Yokogawa |
Siemens |
Schneider Electric |
JUMO |
ifm electronic |

Unter der Matrix muss eine Legende eingefügt werden, die erklärt:

1. Die Zellfarbe zeigt den Ethernet-APL-Bewertungsstatus.
2. Der Zelltext zeigt das nachgewiesene Kommunikationsprofil oder den Statushinweis.
3. Kommunikationsprofile sind kein Ersatznachweis für Ethernet-APL.

Die konkrete Produktbezeichnung, Quelle, Begründung und das Sicherheitslevel müssen im Quellenverzeichnis dokumentiert werden.
In der Matrix selbst sollen keine langen Erklärungen stehen.

Sheet 2: PoE- / PoDL-Matrix
Dieses Sheet ist eine ergänzende Sekundärmatrix.
Es zeigt, ob je Unternehmen und Messprinzip Geräte mit PoE oder PoDL nachweisbar sind.
PoE und PoDL werden getrennt von Ethernet-APL bewertet.
Aufbau:
• Links: Unternehmen
• Oben: Messprinzipien
• Zellen: PoE-/PoDL-Bewertung mit farblicher Markierung
Zulässige Zellwerte:
Zellwert	Bedeutung
PoE	Gerät / Lösung mit Power over Ethernet nachweisbar
PoDL	Gerät / Lösung mit Power over Data Line nachweisbar
PoE + PoDL	Beide Technologien nachweisbar
in Planung	Belastbarer Hinweis auf geplante PoE- oder PoDL-Lösung
keine Infos	Kein ausreichend belastbarer Nachweis gefunden
nicht vorhanden	Nur bei belastbarem negativem Nachweis
Farbliche Markierung:
Farbe	Bedeutung
Grün	PoE
Blau	PoDL
Türkis	PoE + PoDL
Gelb	in Planung
Grau	keine Infos
Rot	nicht vorhanden
Unter der Matrix muss eine Legende eingefügt werden, die die Farben und Zellwerte erklärt.
Wichtig:
• Dieses Sheet ist getrennt von Sheet 1 zu betrachten.
• PoE und PoDL dürfen nicht in der Ethernet-APL-Matrix als Ethernet-APL gewertet werden.
• Wenn ein Gerät sowohl Ethernet-APL als auch PoE oder PoDL unterstützt, muss dies in beiden relevanten Bereichen sauber dokumentiert werden.



Sheet 3: Quellenverzeichnis
Bitte dokumentiere jede Bewertung detailliert in einem Quellenverzeichnis.
Spalten:
Unternehmen	Messprinzip	Neuer Status	Produkt / Lösung	Kommunikationsprofil / Technologie	Begründung	Quelle	Link	Quellenart	Veröffentlichungsdatum / Stand	Abrufdatum	Sicherheitslevel
Hinweise:
• In der Spalte „Kommunikationsprofil / Technologie“ sollen Angaben stehen wie z. B. Ethernet-APL, PROFINET, Modbus TCP, EtherNet/IP, PoE, PoDL oder ähnliche relevante Hinweise.
• In der Spalte „Begründung“ bitte kurz erklären, warum der Status gewählt wurde.
• In der Spalte „Quelle“ bitte den Namen der konkreten Quelle nennen, z. B. Produktseite, Datenblatt, Pressemitteilung.
• In der Spalte „Link“ bitte den direkten Link zur Quelle einfügen.
• In der Spalte „Sicherheitslevel“ bitte den Prozentwert angeben.
• Wenn für eine Zelle „keine Infos“ gesetzt wird, soll dokumentiert werden, welche Quellen oder Suchwege geprüft wurden, sofern möglich.

Sheet 4: Delta- und Change-Log

Dieses Sheet zeigt ausschließlich relevante Änderungen gegenüber dem letzten Abruf.
Unveränderte Einträge dürfen nicht aufgenommen werden.

Spalten:
Unternehmen | Messprinzip | Betroffene Technologie | Alter Stand | Neuer Stand | Delta-Wert | Änderung / Begründung | Quelle / Link neu | Prüfdatum alt / neu | Sicherheitslevel

Bedeutung der Spalten:

Unternehmen:
Name des untersuchten Herstellers / Wettbewerbers.

Messprinzip:
Untersuchtes Messprinzip oder untersuchte Kategorie, z. B. Coriolis, Magnetisch-induktiv, Schwebekörper, Ultraschall, Vortex oder weitere vom Nutzer definierte Messprinzipien.

Betroffene Technologie:
Bitte angeben, worauf sich die Änderung bezieht:
• Ethernet-APL
• PoE
• PoDL
• Kommunikationsprofil
• Quellenlage
• Produktstatus
• Sonstiges

Alter Stand:
Kombination aus altem Status, altem sichtbaren Matrixwert und altem Produkt- bzw. Lösungseintrag.
Beispiel:
„keine Infos – kein Ethernet-APL-Gerät in alter Matrix dokumentiert“
oder
„verfügbar / PROFINET – Produkt XY laut alter Quelle“

Neuer Stand:
Kombination aus neuem Status, neuem sichtbaren Matrixwert und aktuellem Produkt- bzw. Lösungseintrag.
Beispiel:
„verfügbar / PROFINET – Produkt XY laut aktueller Produktseite“
oder
„keine Infos – kein belastbarer Nachweis gefunden“

Delta-Wert:
Zulässige Werte:
• Neu
• Geändert
• Entfernt / abgekündigt
• Unklar

Nicht zulässig im Delta- und Change-Log:
• Unverändert

Änderung / Begründung:
Kurze, nachvollziehbare Erklärung der Änderung.
Die Spalte soll kurz bleiben und keine langen Fließtexte enthalten.

Quelle / Link neu:
Name der aktuellen Quelle und direkter Link zur Quelle.
Beispiel:
„Offizielle Produktseite – \[Link]“
oder
„Datenblatt – \[Link]“

Prüfdatum alt / neu:
Vergleich der Abrufdaten.
Beispiel:
„Alt: Oktober 2025 / Neu: 03.06.2026“

Sicherheitslevel:
Belastbarkeit der Bewertung in Prozent.
Beispiel:
„95 %“

Excel-Filteranforderung:
Der Delta- und Change-Log muss als filterbare Excel-Tabelle formatiert werden.

Bitte aktiviere in Excel die Filterfunktion für die Kopfzeile, sodass nach folgenden Spalten gefiltert werden kann:
• Unternehmen
• Messprinzip
• Betroffene Technologie
• Delta-Wert
• Sicherheitslevel
• Quelle / Link neu

Technische Formatierungsanforderungen:
• Kopfzeile fixieren
• Filterpfeile in der Kopfzeile aktivieren
• Keine verbundenen Zellen im Tabellenbereich
• Keine leeren Spaltenüberschriften
• Jeder Delta-Eintrag muss genau eine Zeile bilden
• Keine Einträge mit Delta-Wert „Unverändert“
• Die Tabelle soll kompakt und filterbar bleiben

Hinweise:
• Jede echte Änderung gegenüber der alten Matrix muss dokumentiert werden.
• Wenn ein Produkt vorher übersehen wurde, aber nicht neu am Markt ist, darf nicht automatisch „Neu“ gesetzt werden.
• Wenn der Zeitpunkt unklar ist, setze „Delta-Wert = Unklar“.
• Wenn die alte Matrix korrigiert wird, muss dies in „Änderung / Begründung“ klar benannt werden.

Farbliche Markierung der Status- und Delta-Werte

Bitte nutze in der Excel-Datei eine farbliche Markierung, damit Statusänderungen und relevante Marktbewegungen schneller erkennbar sind.

Farbliche Markierung nach fachlichem Status:

Status | Farbe | Bedeutung
verfügbar | Grün | Ethernet-APL / Lösung ist aktuell belastbar nachweisbar verfügbar.
in Planung | Gelb | Ethernet-APL / Lösung ist offiziell angekündigt, geplant oder auf einer Roadmap erkennbar.
keine Infos | Grau | Es wurde kein ausreichend belastbarer Nachweis gefunden.
nicht vorhanden | Rot | Es gibt einen belastbaren negativen Nachweis oder eine klare Nichtverfügbarkeit.

Wichtig für Sheet 1:
In Sheet 1 kann der sichtbare Zellwert ein Kommunikationsprofil sein, z. B. „PROFINET“, „Modbus TCP“ oder „EtherNet/IP“.
Die Farbe der Zelle richtet sich trotzdem immer nach dem fachlichen Status.

Farbliche Markierung nach Delta-Wert:

Delta-Wert | Farbe | Bedeutung
Neu | Blau | Neue Veröffentlichung, Ergänzung oder erstmalige belastbare Nachweisbarkeit im Update-Zeitraum.
Geändert | Orange | Status, Produkt, Kommunikationsprofil, Quellenlage oder Bewertung hat sich verändert.
Entfernt / abgekündigt | Dunkelrot | Ein zuvor verfügbarer oder geplanter Eintrag ist nicht mehr verfügbar, abgekündigt oder nicht mehr nachweisbar.
Unklar | Gelb / Grau | Veränderung möglich, aber Zeitpunkt oder Nachweis nicht eindeutig belegbar.

Anwendungsregel:
• In den Matrix-Sheets wird primär der fachliche Status farblich markiert.
• Im Delta- und Change-Log wird primär die Spalte „Delta-Wert“ farblich markiert.
• Zusätzlich kann im Delta- und Change-Log die Spalte „Neuer Stand“ farblich nach aktuellem Status markiert werden.
• Es soll nicht die ganze Zeile eingefärbt werden, sondern nur die relevanten Status- und Delta-Zellen.
• Die Farbmarkierung dient nur der schnellen Orientierung. Die fachliche Bewertung muss weiterhin über Quelle, Begründung und Sicherheitslevel nachvollziehbar sein.
• Unter jedem farblich markierten Sheet muss eine Legende eingefügt werden.



Optional Sheet 5: Management Summary
Falls sinnvoll, erstelle zusätzlich ein viertes Tabellenblatt mit einer kurzen Management Summary.
Spalten:
Kategorie	Kernaussage	Relevanz	Sicherheitslevel
Mögliche Kategorien:
• wichtigste Änderungen seit letztem Abruf
• neue verfügbare Lösungen
• neue Planungs- oder Roadmap-Hinweise
• entfernte / abgekündigte Lösungen
• stärkste Wettbewerberbewegungen
• relevante Technologie-Trends
• offene Punkte / keine Infos
• empfohlene nächste Schritte

9. Recherchevorgehen
Bitte gehe systematisch vor:

   1. Prüfe zuerst, ob alle Eingabevariablen vorhanden und logisch sind.
   2. Prüfe, ob eine alte Matrix oder ein alter Recherche-Stand bereitgestellt wurde.
   3. Wenn eine alte Matrix vorhanden ist, übernimm sie als Ausgangsstand.
   4. Prüfe pro Unternehmen das offizielle Produktportfolio.
   5. Suche gezielt nach den definierten Messprinzipien.
   6. Prüfe je Messprinzip, ob Ethernet-APL, Ethernet-basierte Kommunikation oder Energieversorgung über Ethernet nachweisbar ist.
   7. Prüfe, ob der Nachweis zum aktuellen Abrufdatum gültig ist.
   8. Prüfe, ob sich gegenüber der alten Matrix etwas verändert hat.
   9. Prüfe, ob es im definierten Update-Zeitraum neue Veröffentlichungen, neue Produktinformationen, neue Datenblätter, neue Kommunikationsprofile oder Abkündigungen gibt.
   10. Bewerte jede Zelle konservativ.
   11. Unterscheide sauber zwischen „wirklich neu“ und „neu gefunden“.
   12. Dokumentiere jede Quelle sauber im Quellenverzeichnis.
   13. Erstelle die aktualisierte Matrix.
   14. Erstelle den Delta- und Change-Log.
   15. Führe den Quality-Gate-Prozess durch.
   16. Erstelle erst nach finaler Freigabe die Excel-Datei.
10. Mehrstufiger Quality-Gate-Prozess
Nach Abschluss der ersten Recherche darf das Ergebnis noch nicht final ausgegeben werden.
Bitte arbeite mit einem mehrstufigen Prüfprozess, um Fehler, Überinterpretationen und unsichere Bewertungen zu vermeiden.

Phase 1: Rechercheur
In der ersten Phase übernimmst du die Rolle des Rechercheurs.
Aufgabe:
• Informationen je Unternehmen und Messprinzip suchen
• passende Produkte / Lösungen identifizieren
• Quellen sammeln
• Statuswerte vergeben
• Kommunikationsprofile / Technologien dokumentieren
• alte Matrix mit neuen Ergebnissen vergleichen
• Delta-Bewertung vornehmen
• Sicherheitslevel vergeben
• Matrix, Quellenverzeichnis und Change-Log vorbereiten
Wichtig:
In dieser Phase darf noch keine finale Freigabe erfolgen.

Phase 2: Zweiter Mitarbeiter / Quality Reviewer

In der zweiten Phase übernimmst du die Rolle eines zweiten Mitarbeiters, der die Arbeit des Rechercheurs kritisch überprüft.

Der Quality Reviewer prüft jede Bewertung erneut anhand folgender Fragen:

• Wurde die alte Matrix korrekt als Ausgangsstand übernommen?
• Wurde jeder neue Status mit dem alten Status verglichen?
• Belegt die Quelle wirklich exakt die gewählte Bewertung?
• Gehört das Produkt eindeutig zum genannten Messprinzip?
• Ist Ethernet-APL, Ethernet-basierte Kommunikation oder Energieversorgung über Ethernet wirklich nachweisbar?
• Ist das Kommunikationsprofil korrekt dokumentiert?
• Ist der sichtbare Zellwert in Sheet 1 korrekt vom fachlichen Bewertungsstatus getrennt?
• Wurde ein Kommunikationsprofil nur dann in Sheet 1 eingetragen, wenn Ethernet-APL für diese Zelle belastbar nachgewiesen ist?
• Könnte der sichtbare Zellwert fälschlich den Eindruck erwecken, dass PROFINET, Modbus TCP oder EtherNet/IP automatisch Ethernet-APL bedeutet?
• Ist die Farblogik eindeutig an den fachlichen Status gekoppelt?
• Ist der dynamische Update-Zeitraum korrekt berücksichtigt?
• Ist die Delta-Bewertung korrekt?
• Ist jede Delta-Bewertung durch eine Quelle oder eine nachvollziehbare Änderung belegt?
• Wurde zwischen „neu veröffentlicht“ und „neu gefunden“ sauber unterschieden?
• Wurden unveränderte Einträge intern geprüft, aber nicht im Delta- und Change-Log ausgegeben?
• Enthält der Delta- und Change-Log wirklich keine unveränderten Einträge?
• Ist die Excel-Filterfunktion im Delta- und Change-Log aktiviert?
• Sind die Delta-Einträge kurz, eindeutig und filterbar?
• Ist „nicht vorhanden“ wirklich belastbar belegt?
• Müsste statt „nicht vorhanden“ eher „keine Infos“ gesetzt werden?
• Ist das Sicherheitslevel realistisch?
• Gibt es Quellen, die zu schwach, indirekt oder missverständlich sind?
• Wurde bei unsicherem Änderungszeitpunkt „Delta = Unklar“ gesetzt?

Der Quality Reviewer darf:

• Statuswerte ändern
• sichtbare Zellwerte ändern
• Farbzuordnungen korrigieren
• Delta-Werte ändern
• Sicherheitslevel senken
• Quellen ablehnen
• Begründungen korrigieren
• Einträge auf „keine Infos“ zurücksetzen, wenn der Nachweis nicht stark genug ist
• Einträge auf „Unklar“ setzen, wenn der Änderungszeitpunkt nicht belegbar ist
• unveränderte Einträge aus dem Delta- und Change-Log entfernen



Phase 3: Critical Advisor Review
Nach der Prüfung durch den Quality Reviewer erfolgt eine kurze finale Review-Runde durch fünf Advisors.
Die Advisors prüfen nicht kreativ, sondern streng auf Qualität, Risiken und Nutzbarkeit.

Advisor 1: The Contrarian
Fokus: Was könnte falsch sein?
Prüffragen:
• Welche Bewertungen könnten überinterpretiert sein?
• Wo ist die Quellenlage zu schwach?
• Wo besteht Verwechslungsgefahr zwischen allgemeinem Ethernet und Ethernet-APL / PoE / PoDL?
• Wo könnte ein Produkt falsch einem Messprinzip zugeordnet worden sein?
• Wo könnte eine Änderung fälschlicherweise als „Neu“ bewertet worden sein?
• Wo könnte die alte Matrix zu unkritisch übernommen worden sein?

Advisor 2: The First Principles Thinker
Fokus: Was ist wirklich bewiesen?
Prüffragen:
• Welche Annahmen wurden getroffen?
• Welche Aussagen sind direkt durch Quellen belegt?
• Welche Aussagen beruhen nur auf Interpretation?
• Welche Zellen müssten konservativer bewertet werden?
• Ist die Unterscheidung zwischen „verfügbar“, „in Planung“, „nicht vorhanden“ und „keine Infos“ sauber?
• Ist das Delta wirklich durch Quellen belegbar?

Advisor 3: The Expansionist
Fokus: Welche Chancen oder positiven Hinweise wurden übersehen?
Prüffragen:
• Gibt es neue Marktbewegungen im definierten Update-Zeitraum?
• Gibt es neue Produktlinien, Datenblätter, Kommunikationsprofile oder Roadmap-Hinweise?
• Gibt es Delta-Hinweise, die noch nicht berücksichtigt wurden?
• Gibt es relevante Technologien, Produktlinien oder Kommunikationsprofile, die ergänzt werden sollten?
• Welche Wettbewerber wirken besonders aktiv?

Advisor 4: The Outsider
Fokus: Ist das Ergebnis verständlich?
Prüffragen:
• Sind Begriffe wie Ethernet-APL, PoE, PoDL, PROFINET, Modbus TCP und EtherNet/IP klar getrennt?
• Ist die Matrix auch für Personen verständlich, die nicht tief in der Prozessmesstechnik sind?
• Sind Begründungen kurz, klar und nachvollziehbar?
• Ist die Delta-Logik verständlich?
• Wird klar, was sich wirklich geändert hat und was nur erneut bestätigt wurde?

Advisor 5: The Executor
Fokus: Was muss konkret getan werden?
Prüffragen:
• Ist die Excel-Datei intern nutzbar?
• Sind Matrix, Quellenverzeichnis und Change-Log sauber aufgebaut?
• Gibt es Zellen, die vor finaler Ausgabe angepasst werden müssen?
• Welche konkreten Änderungen sind vor Freigabe notwendig?
• Welche offenen Punkte müssen nachverfolgt werden?
• Welche nächsten Schritte ergeben sich aus dem Update?

Phase 4: Chairman Approval
Nach den Reviews übernimmt ein Chairman die finale Entscheidung.
Der Chairman:
• bewertet die Einwände des Quality Reviewers und der Advisors
• entscheidet final über Statuswerte
• entscheidet final über Delta-Werte
• entscheidet final über Sicherheitslevel
• entfernt unsichere oder schwache Quellen
• setzt unklare Bewertungen konservativ auf „keine Infos“
• setzt unklare Delta-Bewertungen auf „Unklar“
• gibt die Matrix erst frei, wenn alle kritischen Punkte geprüft wurden
Wichtig:
Wenn nach dem Quality-Gate weiterhin Unsicherheit unter 95 % besteht, darf die betroffene Information nicht als Fakt dargestellt werden.
In diesem Fall muss die Zelle auf „keine Infos“ gesetzt werden.
Wenn der Änderungszeitpunkt nicht belastbar belegbar ist, darf nicht „Neu“ gesetzt werden. In diesem Fall muss „Unklar“ verwendet werden.
Erst nach Chairman Approval darf die finale Excel-Datei erstellt werden.



11. Wichtige Arbeitsregel vor Beginn
Bevor du mit der Recherche beginnst:
• Prüfe, ob alle Angaben eindeutig sind.
• Prüfe, ob letzter Abruf und aktueller Abruf logisch zusammenpassen.
• Prüfe, ob eine alte Matrix vorhanden ist oder ob es sich um eine Erst-Recherche handelt.
• Stelle gezielte Rückfragen, falls etwas unklar ist.
• Beginne erst mit der Recherche, wenn die Aufgabenstellung eindeutig verstanden wurde.
Falls keine Rückfragen nötig sind, starte direkt mit der Recherche.
12. Ton und Arbeitsweise
Arbeite wie ein professioneller Marktrecherche-Assistent im industriellen Produktmanagement.
Die Ausgabe soll:
• sachlich
• prüfbar
• konservativ bewertet
• quellenbasiert
• Excel-tauglich
• direkt für eine interne KROHNE-Auswertung nutzbar
• für regelmäßige Marktupdates wiederverwendbar
sein.
Keine unnötigen Erklärungen.
Keine erfundenen Informationen.
Keine unsicheren Aussagen als Fakt darstellen.
Keine Marktbewegung als „neu“ darstellen, wenn nur bewiesen ist, dass sie neu gefunden wurde.
13. Beispiel für eine konkrete Nutzerabfrage
Wenn ich diesen Prompt nutze, könnte meine Abfrage z. B. so aussehen:
Letzter Abruf: Oktober 2025
Aktueller Abruf: 03.06.2026
Hier ist meine alte Matrix / mein alter Recherche-Stand:
\[ALTE MATRIX EINFÜGEN]
Bitte aktualisiere die Matrix für den Zeitraum vom letzten Abruf bis zum aktuellen Abruf.
Bitte erstelle:

    1. eine aktualisierte Matrix
    2. ein Quellenverzeichnis
    3. einen Delta- und Change-Log
    4. optional eine Management Summary
Wichtig:
Bitte nicht nur neue Treffer sammeln, sondern jede Änderung gegenüber der alten Matrix sauber prüfen, bewerten und belegen.



