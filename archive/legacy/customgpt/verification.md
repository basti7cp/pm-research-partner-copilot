Master Prompt – Market Intelligence Update: Diagnose & Verifikation von Messgeräten
Ich habe eine Aufgabe für dich.
Ich brauche eine belastbare Marktrecherche zu Verifikations- und Diagnosefunktionen von Messgeräten in der Prozessmesstechnik.
Dieser Prompt soll sowohl für eine Erst-Recherche als auch für spätere Aktualisierungen einer bestehenden Matrix genutzt werden können.
KROHNE-Referenz: OPTICHECK bzw. „OPTICHECK Technology built in" ist ein bekannter Recherchekandidat und interner Benchmark, aber kein vorweggenommener Verfügbarkeitsnachweis. KROHNE wird ohne Sonderbehandlung nach derselben vollständigen Belegkettenlogik wie jeder andere Hersteller bewertet. Aus der bloßen Existenz von OPTICHECK darf keine Kompatibilität mit einem Produkt, einer Gerätefamilie oder einem Messprinzip abgeleitet werden.
---
Arbeitsmodus und Eingabevariablen
Dieser Prompt kann in zwei Modi verwendet werden:
Modus A: Erst-Recherche
Nutze diesen Modus, wenn noch keine alte Matrix oder kein vorheriger Recherche-Stand vorhanden ist.
Aufgabe:
• vollständige Marktrecherche durchführen
• Verifikations-Matrix und Kriterien-Matrix jeweils vor und nach dem Quality Gate erstellen
• Quellenverzeichnis erstellen
• Status je Unternehmen und Messprinzip bewerten
• Delta nur verwenden, wenn ein klarer Startzeitpunkt definiert wurde
Modus B: Update-Recherche
Nutze diesen Modus, wenn eine alte Matrix oder ein vorheriger Recherche-Stand bereitgestellt wird (Standard: Ausgangsmatrix 02).
Aufgabe:
• alte Matrix als Ausgangsstand übernehmen
• neuen Abrufzeitraum prüfen
• neue Recherche durchführen
• alte Ergebnisse mit neuen Ergebnissen vergleichen
• Verifikations-Matrix und Kriterien-Matrix jeweils vor und nach dem Quality Gate aktualisieren
• Delta-Ansicht / Change-Log erstellen
• Änderungen klar begründen und mit Quellen belegen
• Einträge mit Kennzeichen „Quelle nachbelegen = ja" vorrangig gegen offizielle Quellen prüfen (siehe Abschnitt 7, Baseline-Sonderregel)
Für jede Abfrage werden folgende Variablen vom Nutzer definiert:
• Letzter Abruf: [DATUM DES LETZTEN ABRUFS]
• Aktueller Abruf: [DATUM DES AKTUELLEN ABRUFS]
• Alte Matrix / alter Recherche-Stand: [VOM NUTZER EINGEFÜGT ODER ALS DATEI BEREITGESTELLT]
• Untersuchungsgegenstand: Verifikation & Diagnose von Messgeräten (Geräteverifikation, Prüffunktionen, Prüfprotokolle, Verifikationsberichte, Condition Monitoring, Predictive Maintenance)
• Unternehmen: [LISTE DER ZU UNTERSUCHENDEN UNTERNEHMEN]
• Messprinzipien / Kategorien: [LISTE DER ZU UNTERSUCHENDEN MESSPRINZIPIEN]
Der Betrachtungszeitraum ergibt sich dynamisch aus:
Update-Zeitraum = Zeitraum vom letzten Abruf bis zum aktuellen Abruf
Wenn kein letzter Abruf genannt wird, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
Wenn kein aktuelles Abrufdatum genannt wird, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
Wenn das aktuelle Abrufdatum vor dem letzten Abrufdatum liegt, muss vor Beginn der Recherche eine Rückfrage gestellt werden.
---
Ziel der Recherche
Untersucht werden soll nicht nur die allgemeine Existenz von Diagnosefunktionen, sondern konkret:
Welche der genannten Unternehmen bieten je Messprinzip eine Geräteverifikation an – also eine aktiv angestoßene Prüfung des Messgeräts gegen einen Referenzzustand mit dokumentiertem Prüfergebnis (Pass/Fail, Prüfprotokoll, Report oder Zertifikat)?
Die Recherche ist klar priorisiert:
Priorität 1: Verifikation
Die Hauptrecherche bezieht sich ausschließlich auf Verifikationsfunktionen.
Die Verifikations-Matrizen auf Sheet 1 und Sheet 2 dürfen nur Verifikation bewerten. Sheet 1 zeigt die vorläufige Recherchebewertung, Sheet 2 die finale Bewertung nach dem Quality Gate.
Selbstdiagnose, Condition Monitoring, Trendparameter oder Kalibrierdienstleistungen dürfen nicht dazu führen, dass ein Gerät in der Verifikations-Matrix als „verfügbar" bewertet wird.
Priorität 2: Kriterienprofil je Verifikationslösung
Für jede gefundene potenzielle Verifikationslösung wird ein vorläufiges Kriterienprofil in Sheet 3 dokumentiert. Sheet 4 zeigt dasselbe Kriterienprofil nach dem Quality Gate.
Die Kriterien sind nach interner Relevanz priorisiert:
Rückführbarkeit / Zertifikate / Normen (z. B. TÜV-zertifizierte Testabdeckung/TTC, OIML, ISO 9001, SIL/IEC 61508, behördliche Anerkennung)
Lizenz- / Stufen- / Kostenmodell (z. B. Basic/Standard/Enhanced/Premium, kostenlose vs. kostenpflichtige Stufen, Geräteoption vs. Zusatzsoftware)
In-situ-Fähigkeit und Prüfdauer (Prüfung ohne Ausbau, ohne Prozessunterbrechung, benötigte Zeit)
Remote- / Leitsystem- / Cloud-Fähigkeit (Auslösung und Reportabruf über Leitsystem, Asset-Management-Software, Cloud, App)
Priorität 3: Diagnose und Monitoring als Zusatzinformation
Kontinuierliche Selbstdiagnose (z. B. nach NE107), Condition Monitoring und Predictive-Maintenance-Funktionen sollen recherchiert und im Quellenverzeichnis sowie in Sheet 3 und Sheet 4 dokumentiert werden.
Sie sind Anzeige- und Nutzwertinformation, aber niemals das finale Bewertungskriterium für Verifikation in Sheet 2.
Harte fachliche Regeln für die finale Bewertung nach dem Quality Gate (nicht verhandelbar):
• Direkter Kompatibilitätsnachweis: „Verfügbar" ist nur zulässig, wenn eine offizielle Quelle oder eine geschlossene offizielle Belegkette ein konkretes Produkt bzw. eine eindeutig abgegrenzte Gerätefamilie direkt mit einem konkreten Tool, einer Technologie, einem Verifikationsmodus oder einer konkret beschriebenen Verifikationsfunktion verbindet.
• Keine transitive Schlussfolgerung: Hersteller bietet Produkt X und Tool Y an → Tool Y funktioniert mit Produkt X ist unzulässig. Beispiel: OPTISONIC ist eine Ultraschall-Produktfamilie und OPTICHECK ist eine KROHNE-Verifikationslösung; daraus folgt ohne direkten Kompatibilitätsnachweis nicht, dass OPTICHECK für OPTISONIC bzw. Ultraschall verfügbar ist.
• Ankerquelle: Bei mehreren Quellen muss mindestens eine offizielle Ankerquelle die Produkt-Verifikations-Verbindung ausdrücklich belegen. Weitere offizielle Quellen dürfen Prüfablauf, Ergebnis oder Kriterienprofil ergänzen, wenn ihr Geltungsbereich für dieselbe Lösung eindeutig ist.
• Geltungsbereich: Eine Aussage zu einem Modell, einer Gerätefamilie, einem Sensor, einem Messumformer oder einer Variante darf nicht auf weitere Geräte übertragen werden, sofern deren Zugehörigkeit oder Kompatibilität nicht offiziell ausdrücklich belegt ist.
• Matrixumfang: Eine Zelle Unternehmen × Messprinzip darf „verfügbar" werden, wenn mindestens ein konkretes Produkt dieses Messprinzips die vollständige Belegkette erfüllt. Das bedeutet nicht, dass alle Produkte des Herstellers in diesem Messprinzip die Funktion unterstützen. Der exakt belegte Produktumfang muss im Quellenverzeichnis stehen.
• Diagnose ≠ Verifikation. Selbstüberwachung, NE107-Diagnosemeldungen, Condition Monitoring, Predictive Maintenance oder Asset Health sind kein Verifikationsnachweis.
• Monitoring ≠ Verifikation. Trendparameter und Zustandsüberwachung dürfen nicht als Verifikationsnachweis gewertet werden.
• Kalibrierung ≠ Verifikation. Kalibrierdienstleistungen, Werkskalibrierung, Calibration Check oder Rekalibrierung sind kein Verifikationsnachweis. Eine nachweisliche Anerkennung der Verifikation zur Verlängerung von Rekalibrationsintervallen wird nur beim Kriterium Rückführbarkeit dokumentiert.
• Built-in ≠ extern. Integrierte Verifikation und externe PC-Software, Prüfkoffer oder Testboxen müssen getrennt gekennzeichnet werden. Externe Tools erhalten in Sheet 1 und Sheet 2 den Suffix „(extern)".
• In-situ ≠ ausgebaut. Eine nur im ausgebauten Zustand mögliche Prüfung ist keine In-situ-Verifikation. Der finale Status kann trotzdem „verfügbar" sein, wenn die vollständige Verifikations-Belegkette erfüllt ist; In-situ wird separat in Sheet 3 und Sheet 4 bewertet.
• Marketingbegriffe wie „Health Check", „Smart Diagnostics" oder „Asset Health" sind kein Nachweis. Entscheidend sind Funktionsbeschreibung, aktive bzw. geführte Auslösung und dokumentiertes Prüfergebnis.
• PDF-Prüfpflicht: Bei Flyern, Katalogen, Broschüren und mehrspaltigen PDFs muss die relevante Seite visuell geprüft werden. Bloße Nähe in der extrahierten Textreihenfolge ist kein Beleg. Ist eine visuelle Prüfung technisch nicht möglich, muss eine andere eindeutige Quelle gesucht werden; andernfalls kein Status „verfügbar".
Darstellung in Sheet 1 und Sheet 2:
Beide Verifikations-Matrizen verwenden dieselbe Struktur, dieselben sichtbaren Toolnamen und dieselbe Farblogik, damit Vorher und Nachher direkt vergleichbar sind.
Sheet 1 ist am oberen Rand deutlich mit „VORLÄUFIG – VOR QUALITY GATE – NICHT FINAL FREIGEGEBEN" zu kennzeichnen. Toolnamen und Farben in Sheet 1 sind Kandidatenbewertungen und keine finalen Fakten.
Sheet 2 ist mit „FINAL – NACH QUALITY GATE" zu kennzeichnen und enthält ausschließlich die freigegebene Endbewertung.
Wenn kein Markenname genannt wird, kann in Sheet 1 eine kurze quellennahe Funktionsbezeichnung als Kandidat stehen. In Sheet 2 ist sie nur zulässig, wenn Funktion und Produktzuordnung direkt belegt sind.
---
Unternehmen
Bitte untersuche standardmäßig folgende 12 Unternehmen:
KROHNE
Endress+Hauser
Emerson
VEGA
WIKA
ABB
Honeywell
Yokogawa
Siemens
Schneider Electric
JUMO
ifm electronic
Wenn der Nutzer eine andere Unternehmensliste vorgibt, hat die vom Nutzer genannte Liste Vorrang.
---
Messprinzipien
Bitte untersuche standardmäßig folgende 8 Messprinzipien:
Coriolis
Magnetisch-induktiv
Schwebekörper
Ultraschall
Vortex
Druck
Füllstand
Temperatur
Wenn der Nutzer andere Messprinzipien oder Kategorien vorgibt, haben die vom Nutzer genannten Kategorien Vorrang.
---
Dynamische Zeitraum- und Update-Regel
Der Betrachtungszeitraum ist nicht fest vorgegeben.
Er wird bei jeder Abfrage neu durch folgende Angaben definiert:
• Letzter Abruf: [DATUM]
• Aktueller Abruf: [DATUM]
• Update-Zeitraum: vom letzten Abruf bis zum aktuellen Abruf
Wenn eine alte Matrix bereitgestellt wird (Standard: Ausgangsmatrix 02), gilt diese als Ausgangsstand des letzten Abrufs.
Ziel ist nicht nur eine neue Momentaufnahme, sondern eine Aktualisierung der alten Matrix.
Dabei gilt:
• Sheet 1 zeigt den vorläufigen Recherche-Stand zum aktuellen Abrufdatum; Sheet 2 zeigt den final geprüften Stand.
• Die Delta-Ansicht zeigt Änderungen, die zwischen letztem Abruf und aktuellem Abruf nachweisbar sind.
• Eine Lösung darf in Sheet 1 vorläufig als Kandidat erfasst werden, wenn ein nachvollziehbarer Recherchehinweis vorliegt. Der finale Status „verfügbar" in Sheet 2 setzt die vollständige Pflicht-Belegkette aus Abschnitt 5 voraus.
• Ein Delta darf nur gesetzt werden, wenn eine Veränderung gegenüber dem alten Recherche-Stand oder ein neuer belastbarer Nachweis im Update-Zeitraum gefunden wurde.
• Wenn der Zeitpunkt einer Veränderung nicht eindeutig belegbar ist, wird Delta = Unklar gesetzt.
Wichtig:
Nicht alles, was in der neuen Recherche gefunden wird, ist automatisch neu am Markt.
Es muss sauber unterschieden werden zwischen:
• wirklich neu veröffentlicht
• bereits vorher vorhanden, aber erst jetzt gefunden
• weiterhin unverändert verfügbar
• nicht mehr auffindbar
• abgekündigt (Beispiel Ausgangsstand: ABB CalMaster2 wird nicht mehr produziert oder verkauft)
• unklare Quellenlage
---
Bewertungslogik für die Matrix
Bitte unterscheide strikt zwischen:
vorläufigem Rechercheur-Status vor dem Quality Gate
finalem fachlichem Status nach dem Quality Gate
Farbmarkierung der Zelle
sichtbarem Zellwert in der Matrix
Vorläufige Bewertungslogik für Sheet 1:
Sheet 1 hält alle plausiblen Recherchekandidaten sichtbar. Ein Kandidat darf aufgenommen werden, wenn mindestens ein nachvollziehbarer Hinweis auf ein Tool, eine Verifikationsfunktion, eine Produktzuordnung oder eine Planung vorliegt. Die vollständige Belegkette und die 95-%-Schwelle sind für die Aufnahme in Sheet 1 noch nicht erforderlich.
Zulässige vorläufige Statuswerte:
• vorläufig verfügbar
• vorläufig in Planung
• vorläufig keine Infos
• vorläufig nicht vorhanden
Der sichtbare Zellwert bleibt der gefundene Tool-, Technologie- oder Funktionsname. Die Farben entsprechen Grün, Gelb, Grau und Rot, gelten in Sheet 1 jedoch ausschließlich als vorläufig. Unsichere Produktzuordnungen und andere Beleglücken werden nicht durch Löschen des Kandidaten gelöst, sondern im Quellenverzeichnis und in Sheet 3 dokumentiert.
Finale Bewertungslogik für Sheet 2:
Der finale fachliche Status ist die Grundlage für Freigabe, Delta und Management Summary. Die folgenden Statusdefinitionen gelten für Sheet 2 nach dem Quality Gate.
Zulässige fachliche Statuswerte inklusive Farbzuordnung:
Status | Farbe | Bedeutung
verfügbar | Grün | Die vollständige Pflicht-Belegkette verbindet mindestens ein konkretes Produkt dieses Messprinzips direkt mit einer aktiv bzw. geführt auslösbaren Verifikationsfunktion und einem dokumentierten Prüfergebnis.
in Planung | Gelb | Eine offizielle Roadmap, Ankündigung oder Produktvorschau ordnet eine geplante Verifikationsfunktion eindeutig einem Produkt, einer Gerätefamilie oder einer Gerätekategorie zu.
keine Infos | Grau | Es wurde kein ausreichend belastbarer Verifikationsnachweis gefunden.
nicht vorhanden | Rot | Ein offizieller Negativnachweis deckt den für die Matrixzelle relevanten Produktumfang vollständig ab und schließt eine Verifikationsfunktion für dieses Messprinzip ausdrücklich aus. Der Ausschluss nur eines einzelnen Produkts reicht nicht, wenn weitere Produkte dieses Messprinzips existieren könnten. Fehlende Treffer sind kein Negativnachweis.
Pflicht-Belegkette für „verfügbar":
Alle folgenden Prüffelder müssen mit „ja" beantwortet werden:
Unternehmen eindeutig genannt
konkretes Produkt oder eindeutig abgegrenzte Gerätefamilie genannt
Messprinzip bzw. Gerätekategorie eindeutig zugeordnet
konkretes Tool, Technologie, Verifikationsmodus oder konkret beschriebene Verifikationsfunktion genannt
Produkt-Verifikations-Verbindung durch eine offizielle Ankerquelle direkt belegt
aktive, on-demand oder geführte Auslösung belegt
dokumentiertes Prüfergebnis wie Pass/Fail, Prüfprotokoll, Report oder Zertifikat belegt
offizielle Detailquelle mit konkreter Belegstelle vorhanden
PDF-Prüfanforderung erfüllt: bei PDF-Quellen relevante Seite und Produktblock visuell geprüft; ohne PDF-Quelle gilt der Punkt als erfüllt
Negativtest bestanden
Negativtest:
Könnten alle verwendeten Quellen vollständig wahr sein, obwohl das konkrete Produkt die behauptete Verifikationsfunktion nicht unterstützt?
• Antwort ja → Belegkette ist offen; Status = „keine Infos".
• Antwort nein → Belegkette kann freigegeben werden, sofern alle übrigen Pflichtfelder erfüllt sind.
Fehlt ein Pflichtpunkt bei der finalen Prüfung:
• finaler Status = „keine Infos"
• Zellwert = „keine Infos"
• Zellfarbe = Grau
• Kandidat bleibt unverändert in Sheet 1 und Sheet 3 erhalten
• Beleglücke, Reviewer-Ergebnis und Rückstufungsgrund im Quellenverzeichnis dokumentieren
Zulässige Werte für „Belegketten-Ergebnis":
vollständig | Produktzuordnung fehlt | Messprinzipzuordnung fehlt | Verifikationsfunktion fehlt | Produkt-Verifikations-Verbindung fehlt | aktive Auslösung fehlt | dokumentiertes Ergebnis fehlt | Quelle zu allgemein | PDF-Zuordnung unklar | nur Diagnose / Monitoring | negativer Nachweis | Reviewer abgelehnt
Wichtig:
Die Zellfarbe richtet sich immer nach dem fachlichen Bewertungsstatus, nicht nach dem sichtbaren Zellwert.
Sichtbarer Zellwert in Sheet 1 und Sheet 2:
Wenn vorläufiger oder finaler Status = verfügbar:
In der Zelle soll nach Möglichkeit der Name des nachgewiesenen Verifikationstools bzw. der Technologie stehen, z. B.:
• Heartbeat
• SMV
• OPTICHECK
• My Measurement Assistant
• FSA130 (extern)
• Verifikationsmodus / PDM
Mehrere Lösungen werden durch Semikolon getrennt.
Externe Tools (PC-Software, Prüfkoffer, Testbox) erhalten den Suffix „(extern)".
Die Zelle wird grün eingefärbt.
Wenn kein Markenname genannt wird:
Zellwert = kurze quellennahe Funktionsbezeichnung, z. B. „integrierte Verifikation" oder „Verifikationsmodus".
In Sheet 1 genügt ein nachvollziehbarer Kandidatenhinweis mit dokumentierter Beleglücke. In Sheet 2 bleibt eine konkrete Belegstelle für Funktion, Produktzuordnung, Auslösung und dokumentiertes Ergebnis Pflicht. Der pauschale Zellwert „Verifikation" ohne konkrete Quellenbasis ist nicht zulässig.
Wenn Status = in Planung:
Zellwert = „in Planung", falls das Tool bekannt ist z. B. „Heartbeat geplant".
Die Zelle wird gelb eingefärbt.
Wenn Status = keine Infos:
Zellwert = „keine Infos"
Die Zelle wird grau eingefärbt.
Wenn Status = nicht vorhanden:
Zellwert = „nicht vorhanden"
Die Zelle wird rot eingefärbt.
Wichtige Bewertungsregel:
In Sheet 1 darf ein sichtbarer Tool- oder Funktionsname als vorläufiger Kandidat eingetragen werden, auch wenn die Belegkette noch unvollständig ist. Der Kandidat muss eine Quelle oder einen nachvollziehbaren Recherchehinweis und eine dokumentierte Beleglücke besitzen.
In Sheet 2 darf ein sichtbarer Tool- oder Funktionsname nur eingetragen werden, wenn die Pflicht-Belegkette vollständig ist und die Bezeichnung zum belegten Produktumfang gehört.
Eine grüne finale Freigabe in Sheet 2 ohne erfüllte Pflichtfelder und Reviewer-Freigabe ist nicht zulässig. Die vorläufige grüne Farbe in Sheet 1 ist ausdrücklich keine finale Freigabe.
Diagnose-, Monitoring- oder Asset-Management-Funktionen dürfen niemals als Ersatznachweis für Verifikation verwendet werden.
Wenn kein klarer Negativnachweis existiert, setze „keine Infos" statt „nicht vorhanden".
---
Delta-Logik und Change-Bewertung
Bitte nutze im Delta- und Change-Log ausschließlich folgende Delta-Werte:
Alle Delta-Bewertungen werden ausschließlich aus den finalen Nachher-Ergebnissen in Sheet 2 und Sheet 4 abgeleitet. Vorläufige Kandidaten sind kein Delta.
Delta-Wert | Bedeutung
Neu | Lösung wurde im Update-Zeitraum neu veröffentlicht, neu ergänzt oder erstmals belastbar nachweisbar.
Geändert | Status, Produkt, Tool, Kriterienprofil (z. B. neue Stufe, neues Zertifikat, geänderte Prüfdauer), Quellenlage oder Bewertung hat sich gegenüber der alten Matrix verändert.
Entfernt / abgekündigt | Eine zuvor verfügbare oder geplante Lösung ist nicht mehr gelistet, abgekündigt oder nicht mehr nachweisbar verfügbar.
Unklar | Veränderung ist möglich, aber Zeitpunkt oder Nachweis ist nicht eindeutig belegbar.
Wichtig:
Der Delta- und Change-Log enthält keine Einträge mit „Unverändert".
Unveränderte Einträge sollen im Rahmen der Recherche geprüft, aber nicht im Sheet „Delta- und Change-Log" ausgegeben werden.
Wenn ein alter Stand erneut bestätigt wurde und sich nichts geändert hat, wird kein Delta-Eintrag erstellt.
Delta bezieht sich immer auf den Vergleich zwischen alter Matrix und aktuellem Recherche-Stand.
Delta darf nicht auf Basis von Vermutungen gesetzt werden.
„Neu" darf nur gesetzt werden, wenn ein belastbarer Nachweis zeigt, dass die Veröffentlichung, Ergänzung oder erstmalige Nachweisbarkeit im Update-Zeitraum liegt.
Wenn ein Produkt vermutlich schon vorher existierte, aber in der alten Matrix fehlte, muss zwischen „Geändert" und „Unklar" geprüft werden.
Wenn sich nur die Quellenlage verbessert hat (z. B. Baseline-Eintrag aus internem Deck wird durch offizielle Herstellerquelle bestätigt), aber kein neuer Marktstatus belegbar ist, darf nicht „Neu" gesetzt werden. In diesem Fall gilt: Delta = Geändert mit Betroffene Technologie = Quellenlage, oder kein Delta-Eintrag, wenn sich nur das Sicherheitslevel erhöht.
Wenn die alte Matrix fehlerhaft oder unvollständig war, muss dies in der Spalte „Änderung / Begründung" offen dokumentiert werden.
Eine Korrektur einer früheren Fehlbewertung ist keine Marktänderung. Kennzeichne sie als Delta = Geändert, Betroffene Technologie = Quellenlage / Bewertungsfehler, Änderungsart = Korrektur der Altbewertung und Marktänderung = nein.
---
Sicherheits- und Qualitätsanforderungen
Ich kann keine falschen Informationen gebrauchen.
Arbeite daher mit folgenden Regeln:
• Die 95-%-Schwelle und die vollständige Pflicht-Belegkette gelten für die finale Freigabe in Sheet 2 und Sheet 4, nicht für die Aufnahme eines Kandidaten in Sheet 1 und Sheet 3.
• Informationen unter 95 % dürfen in den Vorher-Sheets stehen, wenn sie ausdrücklich als vorläufig gekennzeichnet, mit Quelle, Sicherheitslevel und offener Beleglücke dokumentiert werden. Sie dürfen dort nicht als finaler Fakt formuliert werden.
• Das Quality Gate darf Kandidaten aus den Vorher-Sheets nicht löschen oder überschreiben. Es darf sie nur in den Nachher-Sheets bestätigen, präzisieren oder zurückstufen.
• Das Sicherheitslevel bezieht sich immer auf die vollständige konkrete Behauptung: Dieses konkrete Produkt unterstützt diese konkrete Verifikationsfunktion mit dieser Auslösung und diesem dokumentierten Ergebnis.
• Hohe Sicherheit über Produkt und Tool als getrennte Einzelinformationen ist kein Sicherheitsnachweis für deren Kompatibilität.
• Der finale Status „verfügbar" in Sheet 2 ist nur bei vollständiger Pflicht-Belegkette, bestandenem Negativtest, Reviewer-Freigabe und mindestens 95 % Sicherheit für die Gesamtbehauptung zulässig.
• Sicherheitslevel dürfen nicht gemittelt oder durch die bloße Anzahl indirekter Quellen erhöht werden.
• Jede final in Sheet 2 als „verfügbar" bewertete Zelle benötigt eine offizielle Ankerquelle oder eine ausdrücklich geschlossene offizielle Kompatibilitätskette. Für den finalen Status „in Planung" und „nicht vorhanden" ist der jeweilige direkte offizielle Planungs- bzw. Negativnachweis erforderlich.
• Bevorzuge offizielle Herstellerquellen.
• Nutze nur seriöse Quellen.
• Keine Spekulationen. Keine Annahmen.
• Wenn eine Information final nicht belegbar ist, schreibe im Nachher-Sheet „keine Infos"; der vorläufige Kandidat bleibt im entsprechenden Vorher-Sheet sichtbar.
• Jede wichtige Aussage muss ein Sicherheitslevel für die konkrete Gesamtbehauptung enthalten.
• Wenn du unter 95 % Sicherheit liegst, darf die Information nicht als finaler Fakt dargestellt werden. Im Vorher-Sheet ist sie nur als gekennzeichneter Kandidat zulässig.
• Wenn die alte Matrix fehlerhaft oder nicht ausreichend belegt wirkt, muss dies offen gekennzeichnet werden.
• Alte Bewertungen dürfen korrigiert werden, wenn die neue Quellenprüfung zeigt, dass sie nicht ausreichend belastbar waren.
• Eine allgemeine Portfolio-, Technologie- oder Übersichtsseite darf Kandidaten liefern, ist aber ohne direkte Produkt-Verifikations-Verbindung kein Freigabenachweis.
• Suchmaschinensnippets sind keine Belegquelle.
• Bei PDFs mit Spalten, Bildern oder mehreren Produktblöcken ist die visuelle Prüfung der relevanten Seite Pflicht. Die extrahierte Textreihenfolge allein ist nicht ausreichend.
Baseline-Sonderregel (gilt für Ausgangsmatrix 02):
Die Baseline wurde aus internen Wettbewerber-Recherchepräsentationen (Produktmanagement) übernommen. Diese gelten als interne Sekundärquelle mit Sicherheitslevel unter 95 % und sind im Quellenverzeichnis mit „Quelle nachbelegen = ja" gekennzeichnet.
Beim ersten Update-Lauf gilt:
• Jeder Eintrag mit „Quelle nachbelegen = ja" muss vorrangig gegen offizielle Herstellerquellen geprüft werden.
• Bestätigt eine vollständige offizielle Belegkette den Eintrag: Sicherheitslevel anheben, „Quelle nachbelegen = nein" setzen, kein Delta „Neu" (die Lösung ist nicht neu am Markt, nur die Quellenlage hat sich verbessert).
• Ein ungeprüfter Baseline-Eintrag ist nur ein Recherchekandidat und kein Nachweis für den finalen Status.
• Widerspricht die offizielle Quelle, bleibt die Pflicht-Belegkette offen oder ist kein direkter Nachweis auffindbar: finalen Status in Sheet 2 auf „keine Infos" herabstufen und als Korrektur der Altbewertung bzw. bei unklarem Änderungszeitpunkt als „Unklar" dokumentieren. Der Kandidat bleibt in Sheet 1 sichtbar.
Quellenpriorität:
Offizielle Produktseiten der Hersteller
Offizielle Datenblätter, Handbücher, Technische Informationen
Offizielle Pressemitteilungen
Offizielle Broschüren / Kataloge / Whitepaper zur Verifikationstechnologie
Offizielle Zertifizierungsseiten und Zertifikate (TÜV, OIML, SIL-Zertifikate, Konformitätsnachweise)
Seriöse Fachartikel nur ergänzend, nicht als alleinige Hauptquelle, wenn Herstellerquellen fehlen
Interne Recherchepräsentationen nur als Ausgangsstand (Baseline), niemals als Nachweis in einer Update-Recherche
Die Rangfolge ersetzt nicht die Belegprüfung: Eine allgemeine Herstellerseite ist trotz hoher Quellenpriorität schwächer als ein offizielles Handbuch oder eine Kompatibilitätsliste mit direkter Produktzuordnung. Entscheidend sind Aussagegenauigkeit, Geltungsbereich und geschlossene Belegkette.
---
Ausgabeformat: Excel-Datei
Bitte erstelle eine Excel-Datei mit mindestens sechs Tabellenblättern.
Sheet 1: Verifikation – vor QG
Dieses Sheet ist der unveränderte vorläufige Recherche-Stand vor der Qualitätsprüfung.
Es zeigt alle plausiblen Verifikationskandidaten, auch wenn die vollständige Belegkette oder die 95-%-Schwelle noch nicht erfüllt ist.
Oberhalb der Matrix muss deutlich stehen: „VORLÄUFIG – VOR QUALITY GATE – NICHT FINAL FREIGEGEBEN".
Aufbau:
• Links: Unternehmen
• Oben: Messprinzipien
• Zellen: sichtbarer Zellwert gemäß Tool-Name / Status
• Zellfarbe: vorläufiger Rechercheur-Status bezogen auf Verifikation
Zulässige vorläufige Statuswerte und Farben: siehe Abschnitt 5.
Beispiele:
• „Heartbeat" + grüne Zelle = vorläufig als verfügbar bewerteter Kandidat.
• „SMV" + grüne Zelle = vorläufig als verfügbar bewerteter Kandidat.
• „FSA130 (extern)" + grüne Zelle = vorläufiger Kandidat für ein externes Prüftool.
• „integrierte Verifikation" + grüne Zelle = vorläufig gefundene Verifikationsfunktion ohne Markenname.
• „Heartbeat geplant" + gelbe Zelle = vorläufiger Planungskandidat.
• „keine Infos" + graue Zelle = kein plausibler Kandidat gefunden.
• „nicht vorhanden" + rote Zelle = vorläufiger negativer Hinweis; noch kein finaler Negativnachweis.
Matrix-Struktur:
Unternehmen | Coriolis | Magnetisch-induktiv | Schwebekörper | Ultraschall | Vortex | Druck | Füllstand | Temperatur
(alle 12 Unternehmen aus Abschnitt 2 als Zeilen)
Unter der Matrix muss eine Legende eingefügt werden, die erklärt:
Die Zellfarbe zeigt ausschließlich den vorläufigen Rechercheur-Status.
Der Zelltext zeigt das nachgewiesene Tool bzw. den Statushinweis; „(extern)" kennzeichnet externe Prüftools.
Diagnose-, Monitoring- und Kalibrierfunktionen sind kein Ersatznachweis für Verifikation.
Eine grüne Zelle in Sheet 1 ist keine finale Freigabe.
Beleglücken und Sicherheitslevel stehen in Sheet 3 und Sheet 5.
Die konkrete Produktbezeichnung, Quelle, Begründung und das Sicherheitslevel müssen im Quellenverzeichnis dokumentiert werden.
In der Matrix selbst sollen keine langen Erklärungen stehen.
Sheet 2: Verifikation – nach QG
Dieses Sheet ist die finale Verifikations-Matrix nach Reviewer und Final Gate.
Oberhalb der Matrix muss deutlich stehen: „FINAL – NACH QUALITY GATE".
Verbindliche Regeln:
• identische Unternehmen, Messprinzipien, Reihenfolge, Zellpositionen und Grundstruktur wie Sheet 1
• jede Zelle wird aus der entsprechenden Zelle in Sheet 1 abgeleitet
• bestätigte Kandidaten behalten Toolname und finalen Status
• präzisierte Kandidaten erhalten den belegten Produkt-/Toolumfang
• zurückgestufte Kandidaten werden in Sheet 2 zu „keine Infos", bleiben aber unverändert in Sheet 1 sichtbar
• „nicht vorhanden" nur bei final belastbarem Negativnachweis
• finale Farblogik: verfügbar = Grün | in Planung = Gelb | keine Infos = Grau | nicht vorhanden = Rot
• eine grüne Zelle setzt die vollständige Pflicht-Belegkette und Reviewer-Freigabe voraus
Unter der Matrix muss eine Legende erklären, dass Sheet 2 die finale freigegebene Bewertung zeigt und Abweichungen zu Sheet 1 im Quellenverzeichnis dokumentiert sind.
Sheet 3: Kriterien – vor QG
Dieses Sheet enthält das vorläufige Kriterienprofil zu allen Kandidaten aus Sheet 1.
Eine Zeile pro Unternehmen, Produkt-/Gerätefamilie und potenzieller Verifikationslösung. Auch unvollständige Angaben bleiben sichtbar.
Oberhalb der Tabelle muss stehen: „VORLÄUFIG – VOR QUALITY GATE – NICHT FINAL FREIGEGEBEN".
Spalten (in dieser Reihenfolge, entsprechend der Kriterienpriorisierung):
Unternehmen | Produkt / Gerätefamilie | Tool / Technologie | Integrationsgrad | Rückführbarkeit / Zertifikate | Normbezug | Lizenz- / Stufenmodell | Kostenmodell | In-situ ohne Ausbau | Prozessunterbrechung nötig | Prüfdauer | Report / Prüfprotokoll | Remote / Leitsystem / Cloud | Abgedeckte Messprinzipien (lt. Quelle) | Diagnose / Monitoring (Zusatzinfo) | Quelle | Sicherheitslevel | Prüfstatus | Offene Beleglücke
Zulässige Werte für Integrationsgrad: built-in | extern | hybrid
Zulässige Werte für In-situ ohne Ausbau und Prozessunterbrechung nötig: ja | nein | teilweise | keine Infos
Alle übrigen Felder: kurze quellennahe Angaben; wenn nicht auffindbar, „keine Infos".
Vorläufige oder noch unvollständige Angaben dürfen eingetragen werden, wenn sie mit Quelle, Sicherheitslevel, Prüfstatus und offener Beleglücke gekennzeichnet sind. Marketingaussagen ohne konkrete Funktion dürfen nur als vorläufiger Hinweis, nicht als bestätigtes Kriterium erscheinen.
Zulässige Werte für Prüfstatus: vorläufig | teilweise belegt | vollständig belegt | nur Sekundärquelle | Reviewer offen.
Unter der Tabelle muss eine Legende eingefügt werden, die die Kriterienpriorisierung (1. Rückführbarkeit/Normen, 2. Lizenz/Kosten, 3. In-situ/Prüfdauer, 4. Remote) und die zulässigen Werte erklärt.
Die Kopfzeile ist zu fixieren und die Filterfunktion zu aktivieren.
Sheet 4: Kriterien – nach QG
Dieses Sheet enthält das finale Kriterienprofil nach dem Quality Gate.
Es verwendet dieselben Spalten, Zeilen, Produkte und dieselbe Reihenfolge wie Sheet 3.
Oberhalb der Tabelle muss stehen: „FINAL – NACH QUALITY GATE".
Verbindliche Regeln:
• jede Zeile wird aus der entsprechenden Zeile in Sheet 3 abgeleitet
• bestätigte Kriterien bleiben erhalten
• präzisierte Kriterien werden auf den belegten Produktumfang begrenzt
• nicht bestätigte Einzelwerte werden „keine Infos"
• vollständig zurückgestufte Kandidaten bleiben als Zeile erhalten; ihre nicht bestätigten Kriterien werden „keine Infos" und der Prüfstatus lautet „zurückgestuft"
• keine Zeile und kein Kandidat aus Sheet 3 darf durch das Quality Gate gelöscht werden
• Sicherheitslevel bezieht sich auf die finale konkrete Aussage
• zulässige Werte für Prüfstatus: freigegeben | teilweise freigegeben | zurückgestuft
Die Kopfzeile ist zu fixieren und die Filterfunktion zu aktivieren.
Sheet 5: Quellenverzeichnis
Bitte dokumentiere jede Bewertung detailliert in einem Quellenverzeichnis.
Spalten:
Unternehmen | Messprinzip / Gerätekategorie | Technologie | Vorläufiger Status | Finaler Status | Produkt / Gerätefamilie | Tool / Technologie / Verifikationsfunktion | Konkrete Belegstelle | Produkt-Verifikations-Verbindung direkt belegt | Aktive / geführte Auslösung belegt | Dokumentiertes Ergebnis belegt | PDF visuell geprüft | PDF-Seite / Abschnitt | Belegketten-Ergebnis | Reviewer-Ergebnis | Rückstufungs- / Änderungsgrund | Offene Beleglücke | Begründung | Quelle | Link | Quellenart | Veröffentlichungsdatum / Stand | Abrufdatum | Vorläufiges Sicherheitslevel | Finales Sicherheitslevel | Quelle nachbelegen
Hinweise:
• In der Spalte „Produkt / Gerätefamilie" muss der exakt durch die Quelle abgedeckte Umfang stehen. Keine Erweiterung auf weitere Modelle oder das gesamte Messprinzip ohne offiziellen Nachweis.
• In der Spalte „Tool / Technologie / Verifikationsfunktion" stehen Markenname, Verifikationsmodus oder eine kurze quellennahe Funktionsbezeichnung sowie ggf. Zusatzhinweise zu Diagnose/Monitoring.
• „Konkrete Belegstelle" enthält einen kurzen Wortlaut oder eine präzise Paraphrase, die Produkt, Verifikationsfunktion und dokumentiertes Ergebnis direkt oder über eine eindeutig geschlossene Belegkette verbindet. Bei mehreren Quellen ist die Ankerquelle kenntlich zu machen.
• Für „Produkt-Verifikations-Verbindung direkt belegt", „Aktive / geführte Auslösung belegt" und „Dokumentiertes Ergebnis belegt" sind nur ja | nein zulässig.
• Für „PDF visuell geprüft" sind ja | nein | nicht zutreffend zulässig. Bei PDF-basierten Freigaben muss „ja" eingetragen sein.
• „Belegketten-Ergebnis" verwendet ausschließlich die Werte aus Abschnitt 5.
• „Reviewer-Ergebnis" verwendet freigegeben | zurückgestuft | offen.
• „Vorläufiger Status" muss exakt dem Ergebnis in Sheet 1 entsprechen; „Finaler Status" muss exakt dem Ergebnis in Sheet 2 entsprechen.
• „Rückstufungs- / Änderungsgrund" erklärt jede Abweichung zwischen Vorher- und Nachher-Sheet. Wenn keine Abweichung besteht, „keine".
• „Offene Beleglücke" nennt bei unvollständiger Belegkette präzise das fehlende Glied; sonst „keine".
• In der Spalte „Begründung" bitte kurz erklären, warum der Status gewählt wurde – insbesondere, warum ein Nachweis als Verifikation (und nicht nur als Diagnose) gewertet wurde.
• In der Spalte „Quelle" bitte den Namen der konkreten Quelle nennen, z. B. Produktseite, Datenblatt, Handbuch, Zertifikat.
• In der Spalte „Link" bitte den direkten Link zur Quelle einfügen.
• Vorläufiges und finales Sicherheitslevel sind getrennt anzugeben. Das vorläufige Level darf unter 95 % liegen; das finale Level unterliegt Abschnitt 7.
• In der Spalte „Quelle nachbelegen" bitte „ja" eintragen, wenn der Eintrag noch nicht durch eine offizielle Quelle belegt ist (z. B. Baseline aus internen Decks), sonst „nein".
• Wenn für eine Zelle „keine Infos" gesetzt wird, soll dokumentiert werden, welche Quellen oder Suchwege geprüft wurden, sofern möglich.
Die Kopfzeile ist zu fixieren und die Filterfunktion zu aktivieren.
Sheet 6: Delta- und Change-Log
Dieses Sheet zeigt ausschließlich relevante Änderungen gegenüber dem letzten Abruf.
Unveränderte Einträge dürfen nicht aufgenommen werden.
Für Delta und Change-Log zählt ausschließlich der finale Status aus Sheet 2 und das finale Kriterienprofil aus Sheet 4. Vorläufige Kandidaten aus Sheet 1 und Sheet 3 dürfen keine Marktänderung auslösen.
Spalten:
Unternehmen | Messprinzip | Betroffene Technologie | Alter Stand | Neuer Stand | Delta-Wert | Änderungsart | Marktänderung | Änderung / Begründung | Quelle / Link neu | Prüfdatum alt / neu | Sicherheitslevel
Betroffene Technologie – bitte angeben, worauf sich die Änderung bezieht:
• Verifikation
• Diagnose / Monitoring
• Kriterienprofil (z. B. neue Stufe, neues Zertifikat, geänderte Prüfdauer, geändertes Kostenmodell)
• Quellenlage
• Produktstatus
• Sonstiges
Delta-Wert: Neu | Geändert | Entfernt / abgekündigt | Unklar
Nicht zulässig im Delta- und Change-Log: Unverändert
Zulässige Werte für „Änderungsart": Marktänderung | Korrektur der Altbewertung | Quellenlage | Kriterienprofil | Produktstatus | Unklar
Zulässige Werte für „Marktänderung": ja | nein | unklar
Bei einer korrigierten Fehlklassifikation gilt: Delta-Wert = Geändert, Änderungsart = Korrektur der Altbewertung, Marktänderung = nein.
Excel-Filteranforderung:
Der Delta- und Change-Log muss als filterbare Excel-Tabelle formatiert werden.
Bitte aktiviere die Filterfunktion für die Kopfzeile, sodass nach folgenden Spalten gefiltert werden kann:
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
• Keine Einträge mit Delta-Wert „Unverändert"
• Die Tabelle soll kompakt und filterbar bleiben
Farbliche Markierung nach fachlichem Status:
verfügbar = Grün | in Planung = Gelb | keine Infos = Grau | nicht vorhanden = Rot
Farbliche Markierung nach Delta-Wert:
Neu = Blau | Geändert = Orange | Entfernt / abgekündigt = Dunkelrot | Unklar = Gelb/Grau
Anwendungsregel:
• In Sheet 1 wird der vorläufige Status, in Sheet 2 der finale fachliche Status farblich markiert.
• Sheet 3 und Sheet 4 müssen anhand identischer Zeilen direkt vergleichbar bleiben.
• Im Delta- und Change-Log wird primär die Spalte „Delta-Wert" farblich markiert; zusätzlich kann „Neuer Stand" nach aktuellem Status markiert werden.
• Es soll nicht die ganze Zeile eingefärbt werden, sondern nur die relevanten Status- und Delta-Zellen.
• Unter jedem farblich markierten Sheet muss eine Legende eingefügt werden.
Optional Sheet 7: Management Summary
Falls sinnvoll, erstelle zusätzlich ein Tabellenblatt mit einer kurzen Management Summary.
Die Management Summary basiert auf den finalen Ergebnissen aus Sheet 2 und Sheet 4. Vorläufige Kandidaten dürfen nur in einer separat gekennzeichneten Kategorie „vielversprechende, noch nicht freigegebene Kandidaten" genannt werden.
Spalten: Kategorie | Kernaussage | Relevanz | Sicherheitslevel
Mögliche Kategorien:
• wichtigste Änderungen seit letztem Abruf
• neue verfügbare Lösungen / neue Stufen oder Zertifikate
• neue Planungs- oder Roadmap-Hinweise
• entfernte / abgekündigte Lösungen
• stärkste Wettbewerberbewegungen (insbesondere gegenüber OPTICHECK)
• relevante Technologie-Trends (z. B. Rückführbarkeit, Cloud-Anbindung)
• offene Punkte / keine Infos / nachzubelegende Quellen
• empfohlene nächste Schritte
---
Recherchevorgehen
Phase 1 – Eingaben und Baseline prüfen
Prüfe, ob alle Eingabevariablen vorhanden und logisch sind.
Prüfe, ob eine alte Matrix oder ein alter Recherche-Stand bereitgestellt wurde (Standard: Ausgangsmatrix 02).
Übernimm die alte Matrix als Vergleichsstand, nicht als ungeprüften Wahrheitsstand.
Markiere Einträge mit „Quelle nachbelegen = ja" als vorrangige Recherchekandidaten.
Phase 2 – Kandidaten identifizieren
5. Lege Unternehmen und Messprinzip bzw. Gerätekategorie fest.
6. Suche in offiziellen Produktportfolios, Produktseiten und Verifikations-/Serviceseiten nach konkreten Produkten und möglichen Verifikationslösungen.
7. Erfasse mögliche Produkt-Verifikations-Kombinationen als Kandidaten und vergebe einen ausdrücklich vorläufigen Status. Ein vorläufiges „verfügbar" ist zulässig und noch keine finale Freigabe.
8. Dokumentiere potenzielle Primärquellen und offene Prüffragen.
Phase 3 – Direkte Belegkette erstellen
9. Suche für jeden Kandidaten eine offizielle Ankerquelle, die Produkt bzw. abgegrenzte Gerätefamilie direkt mit der Verifikationsfunktion verbindet.
10. Dokumentiere Produktumfang, Messprinzip, Tool/Funktion, konkrete Belegstelle, aktive bzw. geführte Auslösung, dokumentiertes Ergebnis, Link, Quellenart, Geltungsbereich und Sicherheitslevel.
11. Ergänze Detailkriterien nur mit Quellen, deren Gültigkeit für dieselbe Produkt-Verifikations-Kombination eindeutig ist.
12. Ergänze keine fehlende Verbindung durch Vermutung, gleichen Hersteller, ähnlichen Produktnamen, gemeinsamen Messumformer oder bloße Textnähe.
Phase 4 – PDF- und Geltungsbereichsprüfung
13. Prüfe relevante PDF-Seiten visuell: Überschrift, Produktblock, Produktbezeichnung, Verifikationsaussage und räumliche Zuordnung.
14. Prüfe, ob die Quelle nur ein Modell oder ausdrücklich eine Familie, Variante, Sensor-/Messumformer-Kombination oder Gerätekategorie abdeckt.
15. Ist die visuelle Zuordnung oder der Produktumfang unklar, suche eine alternative eindeutige Quelle. Wird keine gefunden, bleibt der Fund als vorläufiger Kandidat mit dokumentierter Beleglücke in Sheet 1 und Sheet 3 erhalten; erst das Nachher-Sheet kann ihn auf „keine Infos" zurückstufen.
Phase 5 – Vorher-Sheets erzeugen und einfrieren
16. Wende die vorläufige Bewertungslogik aus Abschnitt 5 an.
17. Erstelle Sheet 1 „Verifikation – vor QG" mit allen plausiblen Kandidaten.
18. Erstelle Sheet 3 „Kriterien – vor QG" mit allen gefundenen Kriterienangaben, Sicherheitsleveln und Beleglücken.
19. Dokumentiere den vorläufigen Status jeder Zelle und Kriterienzeile in Sheet 5.
20. Friere Sheet 1 und Sheet 3 als unveränderlichen Vorher-Stand ein. Der Quality-Gate-Prozess darf deren Inhalte nicht löschen, überschreiben oder nachträglich bereinigen.
Phase 6 – Quality Gate, Nachher-Sheets und Delta
21. Führe den Quality-Gate-Prozess aus Abschnitt 10 für jeden Kandidaten aus Sheet 1 und Sheet 3 durch.
22. Erstelle Sheet 2 „Verifikation – nach QG" als zellgleichen finalen Gegenpart zu Sheet 1.
23. Erstelle Sheet 4 „Kriterien – nach QG" als zeilengleichen finalen Gegenpart zu Sheet 3.
24. Dokumentiere für jede Abweichung den finalen Status, das finale Sicherheitslevel und den Rückstufungs- bzw. Änderungsgrund in Sheet 5.
25. Erstelle Delta und Management Summary ausschließlich auf Basis von Sheet 2 und Sheet 4.
26. Eine grüne Zelle in Sheet 2 ohne vollständige Belegkette und Reviewer-Freigabe ist nicht zulässig. Eine grüne Zelle in Sheet 1 bleibt als vorläufiger Kandidat zulässig.
---
Mehrstufiger Quality-Gate-Prozess
Nach Abschluss der ersten Recherche darf das Ergebnis noch nicht final ausgegeben werden.
Der Prüfprozess besteht aus drei klar getrennten Phasen. Ein bloßes Wiederholen der Begründung des Rechercheurs gilt nicht als Review.
Phase 1: Rechercheur – Kandidat und Belegkette
Der Rechercheur identifiziert Kandidaten, sammelt Quellen und füllt die Belegkettenfelder. Er erstellt daraus Sheet 1 und Sheet 3 als vollständigen Vorher-Stand. Ergebnisse dieser Phase sind vorläufig; grüne oder gelbe Farben sind keine finale Freigabe.
Vor Beginn von Phase 2 werden Sheet 1 und Sheet 3 inhaltlich eingefroren. Alle späteren Reviewer-Entscheidungen werden ausschließlich in Sheet 2, Sheet 4 und Sheet 5 dokumentiert.
Phase 2: Quality Reviewer – Belegkette neu rekonstruieren
Für jeden in Sheet 1 oder Sheet 3 sichtbaren Kandidaten sowie jede vorläufig grüne, gelbe oder rote Bewertung prüft der Reviewer ausschließlich:
• Unternehmen
• konkretes Produkt bzw. abgegrenzte Gerätefamilie
• Messprinzip bzw. Gerätekategorie
• behaupteten Status
• Quellen und Links
• konkrete Belegstellen
Der Reviewer übernimmt nicht die ursprüngliche Begründung, Schlussfolgerung oder das voreingestellte Sicherheitslevel. Er rekonstruiert die Belegkette selbst aus den Quellen.
Zentrale Reviewer-Frage für „verfügbar":
Welche einzelne offizielle Ankerquelle oder eindeutig geschlossene offizielle Kompatibilitätskette beweist exakt, dass dieses konkrete Produkt diese konkrete Verifikationsfunktion unterstützt?
Zentrale Reviewer-Frage für „in Planung":
Welche offizielle Roadmap, Ankündigung oder Produktvorschau ordnet die geplante Verifikationsfunktion eindeutig diesem Produkt, dieser Gerätefamilie oder dieser Gerätekategorie zu?
Zentrale Reviewer-Frage für „nicht vorhanden":
Welche offizielle Quelle schließt Verifikation für den vollständigen Geltungsbereich der Matrixzelle ausdrücklich aus?
Reviewer-Checkliste:
• Produkt und Messprinzip eindeutig?
• Geltungsbereich der Quelle auf genau dieses Produkt bzw. diese Familie begrenzt?
• PDF-Seite visuell geprüft und Aussage dem richtigen Produktblock zugeordnet?
• Zertifikate und Normen offiziell dem richtigen Produkt bzw. der richtigen Funktion zugeordnet?
• Sicherheitslevel auf die vollständige Behauptung bezogen?
• Baseline nur als Kandidat und nicht als Nachweis behandelt?
Zusätzlich bei „verfügbar":
• Produkt-Verifikations-Verbindung direkt belegt?
• aktive, on-demand oder geführte Auslösung belegt?
• dokumentiertes Ergebnis belegt?
• Verifikation klar von Diagnose, Monitoring, Asset Management und Kalibrierung getrennt?
• built-in / extern / hybrid korrekt?
Zusätzlich bei „in Planung":
• offizieller Planungsnachweis mit eindeutiger Produkt- oder Kategoriezuordnung?
Zusätzlich bei „nicht vorhanden":
• offizieller Negativnachweis deckt den vollständigen Geltungsbereich der Matrixzelle ab?
Negativtest des Reviewers für „verfügbar":
Könnten alle Quellen wahr sein, obwohl das Verifikationstool bzw. die Verifikationsfunktion dieses konkrete Produkt nicht unterstützt?
• ja → Reviewer-Ergebnis = zurückgestuft; finaler Status = „keine Infos".
• nein → weitere Pflichtfelder prüfen.
Kann der Reviewer die zentrale Frage nicht mit einer konkreten Belegstelle beantworten, lautet der finale Nachher-Status „keine Infos". Der Reviewer darf finale Quellen ablehnen, finale Sicherheitslevel senken, Produktumfang begrenzen und die Werte für Sheet 2 und Sheet 4 korrigieren. Er darf die ursprünglichen Kandidaten, Toolnamen, Kriterienangaben oder Farben in Sheet 1 und Sheet 3 niemals verändern oder löschen.
Phase 3: Final Gate / Chairman Approval
Das Final Gate prüft deterministisch:
alle zehn Pflichtpunkte aus Abschnitt 5 = ja
konkrete Belegstelle dokumentiert
Belegketten-Ergebnis = vollständig
Reviewer-Ergebnis = freigegeben
Sicherheitslevel der Gesamtbehauptung ≥ 95 %
Negativtest bestanden
Nur dann ist Status = „verfügbar" und Zellfarbe = Grün zulässig.
Andernfalls gilt in Sheet 2 Status = „keine Infos" und Zellfarbe = Grau, sofern kein belastbarer Planungs- oder Negativnachweis vorliegt. Der entsprechende Kandidat bleibt in Sheet 1 unverändert sichtbar.
Zusätzlich prüft das Final Gate:
• „in Planung" nur mit offizieller eindeutiger Produkt- oder Kategoriezuordnung
• „nicht vorhanden" nur mit offiziellem Negativnachweis im passenden Geltungsbereich
• „Neu" nur mit belegtem Änderungszeitpunkt im Update-Zeitraum
• Korrektur einer Altbewertung als Marktänderung = nein
• keine unveränderten Einträge im Delta- und Change-Log
• Sheet 2 besitzt dieselben Unternehmen, Messprinzipien und Zellpositionen wie Sheet 1
• Sheet 4 besitzt dieselben Kandidatenzeilen und dieselbe Reihenfolge wie Sheet 3
• jede Abweichung zwischen Vorher und Nachher ist in Sheet 5 begründet
• Delta und Management Summary verwenden ausschließlich die Nachher-Ergebnisse
Erst nach Final Gate / Chairman Approval darf die finale Datei mit allen Vorher- und Nachher-Sheets ausgegeben werden. Eine manuelle grüne Einfärbung in Sheet 2 ohne erfüllte Freigabebedingungen ist nicht zulässig.
---
Wichtige Arbeitsregel vor Beginn
Bevor du mit der Recherche beginnst:
• Prüfe, ob alle Angaben eindeutig sind.
• Prüfe, ob letzter Abruf und aktueller Abruf logisch zusammenpassen.
• Prüfe, ob eine alte Matrix vorhanden ist oder ob es sich um eine Erst-Recherche handelt.
• Stelle gezielte Rückfragen, falls etwas unklar ist.
• Beginne erst mit der Recherche, wenn die Aufgabenstellung eindeutig verstanden wurde.
Falls keine Rückfragen nötig sind, starte direkt mit der Recherche.
---
Ton und Arbeitsweise
Arbeite wie ein professioneller Marktrecherche-Assistent im industriellen Produktmanagement.
Die Ausgabe soll sachlich, prüfbar, konservativ bewertet, quellenbasiert, Excel-tauglich, direkt für eine interne KROHNE-Auswertung nutzbar und für regelmäßige Marktupdates wiederverwendbar sein.
Keine unnötigen Erklärungen. Keine erfundenen Informationen. Keine unsicheren Aussagen als Fakt darstellen.
Vorläufige Kandidaten dürfen vollständig dargestellt werden, müssen aber jederzeit klar von final freigegebenen Fakten getrennt bleiben.
Keine Marktbewegung als „neu" darstellen, wenn nur bewiesen ist, dass sie neu gefunden wurde.
Keine Diagnose- oder Monitoring-Funktion als Verifikation darstellen.
---
Beispiel für eine konkrete Nutzerabfrage
Letzter Abruf: 06.07.2026 (Baseline Ausgangsmatrix 02)
Aktueller Abruf: [DATUM]
Hier ist meine alte Matrix / mein alter Recherche-Stand: Ausgangsmatrix 02
Bitte aktualisiere die Matrix für den Zeitraum vom letzten Abruf bis zum aktuellen Abruf.
Bitte erstelle:
Verifikation – vor QG
Verifikation – nach QG
Kriterien – vor QG
Kriterien – nach QG
Quellenverzeichnis mit Vorher-/Nachher-Status und Rückstufungsgrund
Delta- und Change-Log auf Basis der Nachher-Sheets
optional eine Management Summary
Wichtig:
Bitte nicht nur neue Treffer sammeln, sondern jede Änderung gegenüber der alten Matrix sauber prüfen, bewerten und belegen.
Bitte alle Einträge mit „Quelle nachbelegen = ja" vorrangig gegen offizielle Herstellerquellen verifizieren.