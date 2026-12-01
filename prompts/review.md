# Quellen- und Fachreview einer eingefrorenen Runde

```text
Prüfe im PM-Research-Partner-Projekt den Lauf data/runs/[RUN-ID], Runde [ROUND-ID].
Lies die aktiven Projektregeln und den ausgewählten Master tatsächlich. Prüfe run.json, Snapshot und Receipt, die referenzierten Quellen und die Reviewpolicy. Verändere keine Snapshotbytes.
Führe die Quellenprüfung wirklich aus: Produkt, Prinzip, Technologie/Funktion, Variantenumfang, Fundstelle, relevante PDF-Seite, Profile/Kriterien, Widersprüche und Zeitbezug prüfen. Fehlende Werkzeuge und nicht erreichbare Quellen als offene Lücken dokumentieren. Kein automatisches Sicherheitslevel 95 und keine pauschal bestandenen Checks.
Bei Ethernet-Kategorieplanung (scope_kind=category, Regelstand 1.1) prüfe den expliziten offiziellen Plan je Hersteller, Messkategorie und Technologie. Kein konkretes Gerätemodell verlangen oder erfinden; product_identified=null/false, alle übrigen gemeinsamen und zusätzlichen Planchecks müssen tatsächlich bestanden sein. Direkter status-Anchor, PDF-Sichtprüfung (falls erforderlich), ≥95 % und Widerspruchsprüfung bleiben Pflicht. Freigabe ausschließlich planned, approved_scope exakt product_scope, approved_profiles leer. Für Produktclaims und Verifikation gelten die bisherigen Produktanforderungen.
Dokumentiere Identität, tatsächliche Reviewart, Zeitpunkt, expliziten Freigabeumfang und Evidence-IDs im Review dieser Runde. Derselbe Recherche-/Prüfvorgang bleibt self. independent_ai nur mit nachweisbar eigenständigem Prüfvorgang, human nur nach tatsächlicher menschlicher Prüfung. Die gespeicherte Policy nicht abschwächen.
Bei vorhandenen Entscheidungen deren Historie erhalten; Ablösung über supersedes_decision_id statt paralleler aktiver Widersprüche. Ist eine neue Recherche nötig, begründe den Bedarf einer neuen Snapshot-Runde; erfinde keine neue Evidenz im eingefrorenen Stand.
Nenne freigegebene, abgelehnte und offene IDs sowie die verbleibenden Blocker. Ein technischer Validator bescheinigt keine inhaltliche Quellenrichtigkeit. Die Verifikationsroute unterstützt Strukturvalidierung, hat aber noch keinen operativen Excel-Export.
```

Wird diese Vorlage erst nach `init` zusätzlich verwendet, kann ihr Hash nicht nachträglich in den bestehenden Auftrag geschrieben werden. Herkunft im Reviewgrund/Prüfprotokoll festhalten. Bei einem geänderten verbindlichen Regelstand gilt die Regel für einen neuen Lauf; bloße zusätzliche Prüferformulierung ändert keine freigegebenen Regeln.
