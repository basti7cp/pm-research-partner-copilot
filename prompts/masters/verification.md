# Aktiver Master – Geräteverifikation

Version: 1.0, 2026-10-19. route_id: `verification`. Grundlage: bisheriger Verifikationsmaster, angepasst an freigegebenen Regelstand und Datenvertrag. Dies ist die einzige aktive Verifikations-Fachfassung.

## 1. Implementierungsgrenze

Diese Route ist fachlich vorbereitet. Katalog, Vertragsfelder, `init`, strukturierte manuelle Recherche und `freeze` sind vorhanden. `validate` kann die strukturierten Daten und dokumentierten Reviews bereits prüfen; das ist keine automatische Quellenprüfung. Produktiver Baseline-02-Import, `build` und die vorgesehene mehrteilige Verifikations-Excel-Ausgabe sind noch nicht implementiert. Den Baseline-01-Importer nicht auf Ausgangsmatrix 02 anwenden. Die Sperre `E_ROUTE_NOT_IMPLEMENTED` nicht umgehen, indem `route_id` geändert wird.

Bei einem Verifikationsauftrag diese Grenze vor Ausführung nennen. Fachliche Vorbereitung, Quellenaufnahme und klarer Zwischenstand sind möglich; keinen vollständigen automatisierten Bericht versprechen. Für einen ausdrücklich geforderten fertigen Export ist die fehlende Implementierung ein Blocker. Ein manueller Fachentwurf darf nicht als technisch/fachlich abgenommener Pipelinebericht ausgegeben werden.

## 2. Untersuchungsziel

Bewerte pro Unternehmen × Messprinzip, ob mindestens ein konkret abgegrenztes Produkt eine aktiv oder geführt ausgelöste Prüfung gegen einen Referenzzustand mit dokumentiertem Ergebnis bietet. Das Ergebnis muss zum Beispiel als Pass/Fail, Prüfprotokoll, Report oder Zertifikat nachvollziehbar sein. Allgemeine Diagnose und Monitoring sind Zusatzinformationen, keine Beweise für Verifikation.

Standardscope: zwölf Unternehmen und acht Kategorien gemäß `config/catalog.json`, Technologie `verification`, also 96 Coverage-IDs. Explizite Teilmengen beibehalten. Update/Audit an registrierte Baseline im Verifikationskanal binden; `original-02` ist ein historischer ungeprüfter Stand. Weder vorhandene Toolnamen noch frühere Farben übernehmen eine aktuelle oder historische Freigabe.

## 3. Harte Abgrenzungen

- Diagnose, NE107-Meldungen, Selbstüberwachung, Condition Monitoring, Predictive Maintenance und Trendparameter sind keine Verifikation.
- Kalibrierdienstleistung, Werkskalibrierung oder Rekalibrierung allein ist kein Nachweis einer Geräteverifikationsfunktion. Eine mögliche Verlängerung von Rekalibrationsintervallen nur als gesondert belegtes Kriterium aufnehmen.
- Hersteller hat Produkt X und Tool Y bedeutet nicht, dass Y mit X funktioniert. Mindestens eine offizielle Ankerquelle muss Produkt/Familie und konkrete Funktion direkt verbinden.
- KROHNE OPTICHECK ist ein Recherchekandidat und interner Benchmark; keine Sonderbehandlung. OPTISONIC plus OPTICHECK beweist ohne direkte Kompatibilitätsquelle keine Ultraschall-Verifikation.
- Marke, Portfolio oder Messprinzip allein begründen keinen Variantenumfang. Sensor, Messumformer, Option, Firmware, Lizenz und unterstützte Familie genau abgrenzen.
- Built-in, externe PC-Software, Prüfkoffer/Testbox und hybride Lösung getrennt kennzeichnen (`built_in`, `external`, `hybrid`, `unknown`). Ein externes Tool bleibt extern.
- Verfügbar kann eine externe oder nur ausgebaute Prüfung sein, wenn die Belegkette erfüllt ist. In-situ ist ein eigenes Kriterium, kein stillschweigender Bestandteil von Verfügbarkeit.
- „Health Check“, „Smart Diagnostics“ oder „Asset Health“ allein genügen nicht. Entscheidend sind Funktionsablauf, aktive/geführte Auslösung und dokumentiertes Prüfergebnis.

## 4. Pflicht-Belegkette

Coverage → Kandidat → konkrete Geräte-/Funktionsverbindung → aktive/geführte Prüfung → dokumentiertes Ergebnis → Evidenz → offizielle Quelle/Fundstelle. Mindestens eine offizielle Ankerquelle trägt die direkte Kompatibilität. Weitere offizielle Dokumente dürfen Prüfablauf, Ergebnis oder Kriterien ergänzen, wenn sie sich nachweislich auf dieselbe Lösung beziehen.

Quelle mit Titel, spezifischem Link/lokaler Kopie, tatsächlichem Zugriff/Abrufdatum, soweit verfügbar Dokumentnummer/Revision und Datum erfassen. Evidence-ID pro einzelnem Claim, Produkt-/Variantenumfang und Fundstelle. Prüfablauf und Ergebnis ausdrücklich belegen. Bei mehrspaltigen PDFs/Tabellen relevante Seite visuell prüfen; ohne Sichtzugriff andere eindeutige Quelle suchen oder positive Freigabe offenlassen. Bloße Nachbarschaft im extrahierten Text ist kein Kompatibilitätsnachweis.

## 5. Vorläufig und final

Plausible Hinweise als Kandidaten erhalten, mit offenem Scope und Beleglücken. Eine vorläufige Bewertung ist keine finale Aussage. Die zukünftigen Vorher-/Nachher-Ansichten haben dieselben Toolnamen und Vergleichsstruktur, aber eindeutige Kennzeichnung des Prüfstands.

| Status | Fachliche Bedingung |
|---|---|
| `available` | Vollständige offizielle Produkt-Funktions-Belegkette, aktive/geführte Prüfung, dokumentiertes Ergebnis, passende Variante und mindestens 95 Sicherheitsurteil. |
| `planned` | Ausdrückliche offizielle Planung einer konkreten Verifikationsfunktion mit zugeordnetem Produkt-/Kategoriescope. |
| `not_available` | Ausdrücklicher offizieller Negativnachweis für den gesamten beurteilten Scope; keine Schlussfolgerung aus Nichtfinden oder Diagnose-only-Einzelgerät. |
| `no_info` | Nach dokumentierter abgeschlossener Recherche und tatsächlicher Prüfung keine ausreichenden Belege. |
| `null` | Noch ungeprüft, offen oder blockiert. |

Zelle verfügbar bedeutet mindestens ein belegtes Produkt, nicht das gesamte Herstellerportfolio. Tool-/Funktionsname und exakter Produktumfang müssen nachvollziehbar sein. Unbekannte Kriterien nicht mit „nein“ ersetzen. Unsichere Kandidaten nicht zur kosmetischen Bereinigung löschen.

## 6. Kriterienprofil

Jede gefundene Lösung erhält gesonderte, einzeln belegte Kriterien. Prioritäten:
1. Rückführbarkeit/Zertifikate/Normen: `traceability`, `certificate_scope`, `norm_reference`. ISO 9001, SIL oder Herstellerzertifikat allein bestätigen keine spezifische Verifikationsgüte. Zertifikatsgeltung und Testabdeckung/TTC nur im tatsächlich belegten Umfang nennen.
2. Lizenz/Stufe/Kosten: `license_model`, `cost_model`. Basic/Standard/Premium, Geräteoption, externe Software und Preisstand getrennt erfassen; keine Preise oder Gratisnutzung erfinden.
3. In-situ, Prozessunterbrechung, Dauer: `in_situ`, `process_interruption`, `duration`. Für die ersten beiden `yes`, `no`, `partial`, `unknown` verwenden. Dauer an Bedingungen binden.
4. Ergebnis und Fernzugriff: `report_type`, `remote_access`. Auslösung und Reportabruf über App/Leitsystem/Cloud/Asset-Management einzeln belegen; Kommunikationsschnittstelle allein genügt nicht.
5. Zusatzdiagnose: `diagnostics_monitoring`; ausdrücklich als Zusatz, ohne Einfluss auf den Verifikationsstatus.

Kriterienfreigabe erfordert eigenes Review, `criterion_value_supported`, passende `supports_fields` mit dem konkreten Kriterien-Schlüssel (zum Beispiel `in_situ`) und direkte Evidenz. Eine positive Gesamtbewertung vererbt sich nicht auf Lizenz, In-situ oder Zertifizierung.

## 7. Review, Zeit und Zielausgabe

Zusätzlich zu den gemeinsamen Checks aus `prompts/system.md`/Code müssen `direct_product_function_link`, `active_or_guided_execution` und `documented_result` tatsächlich geprüft werden. Planung und Negativstatus benötigen die zusätzlichen Plan-/Negativchecks. Sicherheitsurteil mindestens 95 begründen, nicht automatisch setzen. Widersprüche ausdrücklich lösen. Reviewart ehrlich als Selbstprüfung, unabhängige KI-Prüfung oder menschliche Prüfung dokumentieren.

Aktueller Nachweis ist keine Bestätigung historischer Verfügbarkeit. Marktneuheiten/Abkündigungen brauchen datierte Ereignisbelege im Updatezeitraum; Funddatum und Baselinekorrektur sind keine Marktneuheit. Altstand ungeklärt bleibt ungeklärt. Übersetzung ist kein Delta; unverändert bleibt aus veröffentlichtem Change-Log ausgeschlossen.

Fachliches Ziel der späteren Verifikationsausgabe: vorläufige und finale Verifikationsmatrix, vorläufiges und finales Kriterienprofil, Quellenregister, Änderungsliste und Prüf-/Managementstand. Vorläufige Blätter klar als nicht freigegeben kennzeichnen. Diese Liste ist eine fachliche Zielbeschreibung und kein vorhandener CLI-Funktionsumfang. Aktuell nur den tatsächlich gespeicherten Vorbereitungsstand und dessen offene Export-/Prüfschritte übergeben.
