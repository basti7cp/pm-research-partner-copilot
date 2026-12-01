# FIX-05 – Delta-Logik: Unklar ist nicht unverändert

Stand 2026-12-01; Basis aa6ce1a42f5ddf55034828eb95330ba765de901f. Schema 1.0, technischer Regelstand 1.1. Keine neue Herstellerrecherche.

## Sollprüfung

18 neue synthetische Unit-Tests in tests/test_fix05_delta_logic.py:
null/null, null/Status und Status/null, offene Zellen auf einer oder beiden Seiten, unvollständiger positiver Claim trotz datiertem Ereignis, fehlendes oder nichtboolesches complete, unveränderte vollständige Fachstände, vollständige/unvollständige no_info-Paare, bekannter Stand zu no_info, historisch belegte Datenkorrektur, datierte Einführung/Abkündigung, Scope-Wechsel, fehlende Zelle im Scope, Excel-Sichtbarkeit und Vergleich einer vollständigen Zelle in einem ansonsten unvollständigen Lauf.

Der bestehende fehlerhafte Test test_both_unreviewed_do_not_create_change_log wird durch test_both_unreviewed_remain_visible_as_unclear ersetzt. Die Anzahl der bisherigen Unit-Tests bleibt dadurch gleich. Bestehende Datumsgrenzen, Quellen-/Kriterienänderungen, Baseline-Gate und FIX-01 bis FIX-04 bleiben Regressionstests.

Offline-Preflight real-baseline-draft: 288 eindeutige unclear/unresolved/unknown-Vergleiche, keine erfundenen Marktveränderungen oder Ereignisbelege; beide JSON-Exporte enthalten alle 288 Einträge, alle 288 sind im Excel-Change-Log sichtbar. Originalbytes unverändert. Zwei zusätzliche Exportprüfungen, bisheriger falscher Leer-Log-Test fachlich korrigiert.

Vom Repository-Stamm:
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix05-preflight

Soll: 172 Unit-Tests (154 Bestand + 18 neu), 105 Offline-Preflight-Prüfungen (103 Bestand + 2 neu). Sollwerte sind keine Ist-Ergebnisse. openpyxl bei Bedarf installieren; neuen Ausgabepfad verwenden. Technische Abnahme und Merge separat dokumentieren.

## Grenzen und Entscheidungen

- Nur Delta-Vorprüfung und additive Warnung W_DELTA_UNCLEAR. Keine Änderung der Baseline-Freigabe, Statusableitung, Completion Gate, CLI-Verträge, vorhandenen Exportfilter oder Formatierung. Warnung im Build-Bericht, nicht als neue Vollständigkeitssperre.
- Vergleich je Coverage, nicht pauschal je Lauf. Unvollständige aktuelle Zellen mit belegten Einzelclaims bleiben fachlich sichtbar; ihr Delta bleibt unklar.
- Historische Beleglogik, Quellen-/Kriterienidentität über Läufe und offene Kriterienwerte später separat prüfen. Unklar ist keine Marktänderung; vollständig geprüftes no_info/no_info belegt ausschließlich unveränderten Kenntnisstand. Scope-Wechsel bleibt scope_change.
- Viele unklare Zeilen werden bewusst nicht verborgen; FIX-11 verbessert Übersicht. FIX-06 behandelt offene Statusdarstellung, FIX-09 historische Beleglage. Alte Artefakte nicht verändern; ursprünglichen Commit zur Reproduktion verwenden. Neue Instruktionshashes für neue Läufe.
- Fachliche LLM-Befolgung und reale Recherchequalität in Phase 3 prüfen. Keine Baseline-Promotion.

### Abnahmestand FIX-05 – 2026-12-01

- Implementierungscommit: 2dd99ae75c1814e4148955047f02593bec819d34.
- Merge PR #5 in main: 0cdd740954f537f721885321cdf40d97bec40fc3; Merge-Metadaten und Elterncommit verifiziert.
- Nutzer-Screenshot des Codespaces auf fix/FIX-05-delta-logic: Ran 172 tests in 5.501s; OK. Offline-Preflight: passed_checks=105; complete-de, complete-en, independent-review-missing, criterion-pdf-missing, real-baseline-draft. Beide Sollwerte erreicht. Nutzer bestätigt erfolgreichen Lauf und Merge.
- Technische Regression und Offline-Preflight bestanden. Kein eigenes erneutes Ausführen, kein vollständiges Rohlog und kein lokaler Commit-Hash im Screenshot. Die kumulative Suite umfasst auch FIX-03/04; deren frühere separate Testläufe sind damit nicht rückwirkend nachgewiesen.
- Fachliche LLM-Befolgung, Enterprise-Übertragung und reale Recherchequalität bleiben ausstehend. Kein neuer Marktcheck und keine Baseline-Promotion. Nächster Arbeitsschritt: FIX-06 – Offene Statuswerte.
