# FIX-07 – Historische Sammelclaims

Stand 2026-12-01; Basis ea57868fa1fd38b2526779b4c8870c2c0a91d0d6. Schema 1.0, Regelstand 1.1. Keine Herstellerrecherche.

## Sollprüfung

32 neue synthetische Unit-Tests in tests/test_fix07_historical_aggregate_claims.py: explizite historische Freigabe und alte fehlende Metadaten; gemischte Historien; fehlende/fremde/nicht freigegebene Evidenz; fehlende Scope-Freigabe, nicht historisch tragfähige Felder/current_only/abgelaufene Belege; exakter Familienumfang und Kategorieplanung; zusätzliche Produkteinführung, historisch belegte Erstentdeckung und offene Historie; Einzelprodukt-Abkündigung und keine negative Kategorieaggregation; mehrere Ereignisse/Quellen, widersprüchliche Daten; kein Übertrag eines Ereignisses vom unveränderten Produkt; nicht freigegebene Events; stabile Produkt-ID, mehrdeutige Zuordnung, Legacy-Einzel-/Mehrproduktclaims; fehlende Zeile, no_info als Ausgangsstand, unvollständiger Vergleich und DE/EN-Export. Vier bestehende Testdateien an explizite historische und Event-Freigaben bzw. additive Exportspalten angepasst. Frühere Schutzziele und Testanzahl bleiben erhalten.

Sechs zusätzliche Offline-Preflight-Prüfungen (je drei in complete-de und complete-en): Event ist exakt verändertem Produkt zugeordnet; historischer Nachweis bleibt pro Kandidat getrennt; Produktänderung und Ereignisbeleg sind im Workbook sichtbar. Bestehende 288 unklaren Legacy-Deltas bleiben unverändert zu prüfen.

Vom Repository-Stamm:
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix07-preflight

Soll: 229 Unit-Tests (197 Bestand + 32 neu), 114 Offline-Preflight-Prüfungen (108 + 6). Sollwerte sind keine Ist-Ergebnisse. openpyxl bei Bedarf installieren; neuen Ausgabepfad verwenden. Technische Abnahme und Merge separat dokumentieren.

## Grenzen und Entscheidungen

- Keine neuen Fachstatus oder Excel-Blätter. Additive historische und Ereignis-Reviewgruppen, Einzelclaim-Felder und product_changes. Historische Freigabe verlangt die explizite Bestätigung desselben Status am Baseline-Stichtag; alte pauschale boolesche Freigaben ohne Evidenz bleiben in neuen Ableitungen offen. Alte Artefakte nicht verändern.
- Produktidentität innerhalb Coverage = product_scope_id/scope_kind/mode. Exakter Ethernet-Reviewumfang entspricht product_scope. Keine automatische Aufspaltung, keine automatische Hersteller-/PDF-Semantikprüfung, keine unbelegte Übertragung von Familienclaims. Bei fehlenden individuellen Statuswerten in alten Mehrproduktständen ist der Vergleich unklar; ein eindeutiger Alt-Einzelclaim kann seinen Status aus der Coverage übernehmen, nicht seine Historie.
- negative_scope=product nur für ausdrücklich freigegebene Ethernet-Einzelnegativclaims; kein negativer Coverage-Status daraus. Bestehende Kategorie-Negativregeln bleiben. FIX-05 und FIX-06 gelten; bei unvollständigem Vergleich keine bestätigten Produkt-/Coverage-Ereignisse. Bei bekanntem Status zu no_info bleibt Coverage-Delta unklar, bestätigte Einzelereignisse können als Detail erhalten bleiben.
- Event-Freigabe je Kandidat über event_checks und freigegebene evidence_ids mit event_date-Feld, genaue Event-Art und Datumsfenster. Bei widersprüchlichen Ereignisdaten keine Freigabe; mehrere Belege desselben Ereignisses erhalten. Verschiedene Ereignisdaten über Produkte ergeben kein pauschales Coverage-Ereignisdatum. Neu bei altem no_info nicht als erstmalige Kategorieverfügbarkeit; bestätigte Einführung kann als Produkt-Neu und Coverage-Geändert erscheinen. Produktänderungen ohne Nachweis bleiben offen, auch neben bestätigten Ereignissen.
- Mindestdatierung und expliziter Statusbezug historischer Belege; vertiefte Quellen-/Datums-/Intervallprüfung, historische Suche, Source-/Kriterienidentität und Übersichtsgestaltung bleiben FIX-08/09/11 bzw. getrennten Folgeaufgaben vorbehalten. Keine neue Marktprüfung oder Baseline-Promotion. Keine Änderung des Completion-Gate-Prinzips/CLI, der Originalbaselines oder des technischen Regelstands 1.1. Neue Instruktionshashes für neue Läufe.

## Technischer Korrekturlauf – 2026-12-01

- Erster Nutzer-Testlauf: 229 Tests, 1 Failure und 11 Errors. Sichtbare Importfehler: openpyxl fehlt in neuer Codespace-Umgebung. Der vollständige Fehlerlog ist nicht vorliegend.
- Regression test_category_pressure: synthetischer FIX-01-Roadmap-Claim enthielt nur den alten pauschalen historical_checks-Boolean; FIX-07 meldet korrekt W_HISTORICAL_CLAIM_OPEN und W_HISTORICAL_OPEN. Fixture um expliziten historischen Scope, vorhandene synthetische Evidenz e1 und Begründung ergänzt. Bestehende Prüfung auf leere Befundliste unverändert, zusätzliche Assertions für historischen Claimstatus und Evidenz-ID. Keine Änderung der produktiven Regeln, keine Unterdrückung von Warnungen. Testanzahl bleibt 229, Preflight-Soll 114.
- Abnahme bleibt offen bis erneuter vollständiger Testlauf nach Installation von openpyxl und Aktualisierung des Branches. Kein Merge, keine Marktfreigabe.
