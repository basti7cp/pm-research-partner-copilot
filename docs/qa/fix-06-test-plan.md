# FIX-06 – Offene Statuswerte

Stand 2026-12-01; Basis c804425c95f20e8e7854f4ecf043df2e08b6d3e4. Schema 1.0, Regelstand 1.1. Keine Herstellerrecherche.

## Sollprüfung

25 neue synthetische Unit-Tests: Nicht begonnen, Recherche läuft, ungelöste Suchfehler, Review offen, Blockermetadaten und nichtleere Textbegründung, blockierte no_info-Reviews mit/ohne Kandidaten, vollständiges no_info, no_info mit Suchfehler, positive/planned Teilclaims, zurückgehaltener Negativstatus mit erhaltenem Claim, vollständiger Negativstatus, später Review ohne Snapshotänderung, fehlende Reviewart, PoE/PoDL offene Gegen-Technologie beider Richtungen, beide vollständig/offen, keine unbestellte Technologie, alte Metadaten, Completion Gate, Delta und zweisprachiger Prüfstand. Zwei bestehende Tests an die bewusst geänderte Anzeige/Metadatenweitergabe angepasst; keine verringerte Schutzwirkung. Drei zusätzliche Preflight-Prüfungen im ungeprüften Legacy-Import: open_coverage.json enthält alle 288 Arbeitsmetadaten, Prüfstand zeigt alle offenen Arbeitszustände, APL-Matrix zeigt Nicht begonnen.

Vom Repository-Stamm:
    python -m unittest discover -s tests -v
    python qa/step7/run_preflight.py --output-dir data/runs/fix06-preflight

Soll: 197 Unit-Tests (172 Bestand + 25 neu), 108 Offline-Preflight-Prüfungen (105 + 3). Sollwerte sind keine Ist-Ergebnisse. openpyxl bei Bedarf installieren; neuen Ausgabepfad wählen. Technische Abnahme und Merge separat dokumentieren.

## Grenzen und Entscheidungen

- Keine neuen Fachstatus oder neuen Excel-Blätter. Additive Ergebnisfelder work_state, research_state, review_state, block_reason und claim_status im products-Einzelclaim. Keine neuen Research-Pflichtfelder. Bestehende Farben, APL-Profilanzeige, Baseline-Gate, CLI und Delta-Algorithmus unverändert.
- Abgeleiteter Arbeitszustand zeigt dokumentierte und geprüfte Runde, keine automatische Beurteilung tatsächlicher Quellenzugänglichkeit. Ein expliziter Blocker braucht nichtleeren Text und muss bei tatsächlicher Auflösung in einer neuen Runde korrigiert werden. Stale in_review/not_started allein blockiert kein gültiges späteres Review.
- Offene positive Claims bleiben erhalten und markiert. Offene negative oder no_info-Coverage erhält keinen abschließenden Fachstatus. Historische und Kriterienlücken bleiben separat. Alte fehlende Arbeitsdaten nicht erfinden; alte Artefakte nicht überschreiben.
- Unbelegt, generelle APL-Zelldarstellung (FIX-10), Management Summary (FIX-11), Drucklayout (FIX-12) und automatische Workflow-Orchestrierung bleiben getrennt. Keine Baseline-Promotion, keine fachliche Marktfreigabe. Tatsächliche LLM-Befolgung und reale Recherchequalität in Phase 3 prüfen.

### Abnahmestand FIX-06 – 2026-12-01

- Implementierungscommit: 924b955ce2d031ebc6bf61701385d0b96d111ca0.
- Merge PR #6 in main: 2d798bd49461b4135af240d5867cb0f67ffabb6e; Merge-Metadaten und Elterncommit verifiziert.
- Nutzer meldet 108 passed checks im Offline-Preflight und bestätigt alle 197 Unit-Tests als OK. Sollwerte laut Nutzerrückmeldung erreicht; kein eigener erneuter Testlauf, kein Rohlog oder Screenshot für diesen Lauf.
- Technische Abnahme gemäß Nutzerrückmeldung bestanden; keine fachliche Marktfreigabe. Enterprise-Übertragung und tatsächliche LLM-Befolgung in Phase 3 bleiben ausstehend.
- Künftige Optimierung: automatische Python-Abhängigkeitsinstallation im Codespace (requirements.txt und Dev Container); vom Nutzer ausdrücklich auf später verschoben, nicht Teil der laufenden FIX-/DEV-/TEST-Planung.
- Nächster Arbeitsschritt: FIX-07 – Historische Sammelclaims.
