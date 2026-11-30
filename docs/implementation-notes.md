# Implementierungsentscheidungen Schritt 5

- Separate lokale Implementierungsbranch aus dem gelesenen Repository-Snapshot. Keine Remote-Änderung, kein Merge und kein Enterprise-Test.
- Direkte Umsetzung ohne zusätzliche Agenten gemäß freigegebenem Plan. Abschließender Review ist eine Selbstprüfung.
- Die in Skilldateien genannten Hilfsskripte waren hier nicht als lokale Programme verfügbar; Aufgabenfortschritt, Tests und Commits wurden gleichwertig lokal protokolliert.
- Unbekanntes Abrufdatum einer noch nicht abgerufenen Legacy-Quelle bleibt null. Für tatsächlich abgerufene Quellen bleibt ein gültiges Datum Pflicht.
- Ergänzung zum Datenvertrag: target_type=coverage für no_info-Abschluss einer vollständig dokumentierten Suche ohne Produktkandidaten. Andernfalls müsste ein fiktives Produkt angelegt werden. Keine andere finale Aussage ist über diesen Zieltyp zulässig.
- catalog_ref bindet die Katalogbytes. Snapshot-Receipt bindet Auftrag und Recherche. CLI prüft reale Original- und Anweisungsdateihashes.
- Exportabnahme bleibt von fachlicher Freigabe getrennt. Build erzeugt eine fachlich freigegebene Ansicht oder einen Entwurf; Manifest zeigt unabhängige und visuelle Excel-Prüfung zunächst als not_run. Ein erfolgreicher Build ist keine veröffentlichte Gesamtfreigabe.
- Legacy-CSV-Kompatibilitätsvergleich gibt ausschließlich Unklar aus; er kann keine neue Marktbehauptung freigeben.
- Der alte CSV-Exporter-Test wurde auf die neue strukturierte Schnittstelle umgestellt und durch einen unabhängigen Excel-Leser ergänzt. Der sichere neue Blattname lautet PoE-PoDL Matrix.
- Teilaufträge werden gegen den expliziten Scope geprüft. Nicht angeforderte Technologieansichten werden nicht erzeugt.
- Der Auftrag wird bereits bei init über init.receipt.json gebunden, nicht erst beim Freeze. Änderungen benötigen einen neuen Lauf.
- Fachliche Protokollfreigabe erfolgt ausdrücklich über approved_profiles und passende supports_fields-Evidenz. Eine freigegebene Gerätefunktion übernimmt keine ungeprüften Profile.
- Kriterienfreigabe benötigt criterion_value_supported und eine Feld-Evidenzzuordnung. Widersprüchliche Evidenz erfordert ausdrückliche Auflösung über resolved_contradiction_ids; sonst keine positive Freigabe.
- Englisch wird als Ausgabesprache übersetzt; interne IDs bleiben stabil. Der Delta-Export zeigt lesbare Alt-/Neu-Zusammenfassungen statt vollständiger interner JSON-Objekte.
- In Schritt 6 sind Copilot-Instructions, aktive Master, Routing-Register und ein Agentenprofil lokal vorbereitet. Noch offen bleiben produktive Verifikationspipeline, Enterprise-Test, vollständige Second-Brain-Übernahme und fachliche Baselinefreigabe.


## Nachprüfung Schritt 7

- Gemeinsame Quellen-/PDF-Zulässigkeitsprüfung für Produktclaims und Kriterien: explizite PDF-Pflicht oder PDF-URL verlangt passed; not_applicable umgeht sie nicht.
- Kriterien und Kommunikationsprofile benötigen unterstützende anchor/support-Evidenz. Ein contradicts-Eintrag wird durch seine Auflösung nicht zum positiven Beleg. Kriterienwidersprüche zum selben Feld sind ausdrücklich aufzulösen.
- Eine normalisierte Vergleichsbaseline muss im Register approved sein und einen vollständig geprüften Endstand mit gültiger Route, Scope und Zellen enthalten. Ein cells-Schlüssel oder ein passender Hash allein genügt nicht. Es wird keine echte Baseline automatisch hochgestuft.
- Teilweise geprüfte Originale bleiben als Ausgangspunkt eines Entwurfs nutzbar, ohne freigegebene normalisierte Altfakten zu behaupten. V1 führt keine teilweise freigegebene normalisierte Vergleichsmatrix zusammen; solche Dateien werden als E_BASELINE_APPROVAL zurückgewiesen. Für die weitere Prüfung einen registrierten Originalkanal ohne normalized_path verwenden und Lücken offenhalten.
