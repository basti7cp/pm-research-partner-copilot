# Lessons Learned – lokaler Vorbereitungsstand

Herkunft: freigegebene Regeln und lokale Implementierungsschritte 1–5, Stand 2026-10-19. Keine vollständige Migration des früheren Second Brain; keine neue Herstellerrecherche.

- „Nicht bearbeitet“ und „keine Infos“ dürfen nicht zusammenfallen. Coverage-IDs und dokumentierte Suchwege erhalten.
- APL- und Protokollbeleg trennen; Profile nur mit eigener Evidenz freigeben. PoE und PoDL getrennt nachweisen.
- Eine neue Fundstelle beweist keine Marktneuheit. Aktueller Abruf belegt keinen historischen Stichtag.
- Fehlende neue Zeile ist kein Abkündigungsereignis. Originale und Korrekturvergleich erhalten.
- Kandidaten mit Beleglücken bleiben Kandidaten. Prozentangaben und vorhandene Linkfelder ersetzen keine Quellenprüfung.
- Reviews an exakte Snapshotbytes binden. Auftrag und referenzierte Anweisungen nach Initialisierung nicht umschreiben; bei geändertem Regelstand neuen Lauf beginnen.
- Excel muss unabhängig gelesen und visuell geprüft werden. Die frühere minimale Testsuite allein erkannte einen Kompatibilitätsfehler nicht. Technischer Build-Erfolg ist keine fachliche Freigabe.
- Namen mehrerer Prüferrollen in derselben Sitzung erzeugen keine unabhängigen Prüfer. Tatsächliche Reviewherkunft dokumentieren.
- Vorhandene alte Outputs, Legacy-Master und das breite Sprachplan-Zielbild bilden keinen automatisch aktiven Regelstand.

## FIX-01 – Kategorieplanung (Regelstand 1.1)

- Offizielle Planungen auf Ebene einer Messkategorie sind keine verfügbaren Gerätemodelle. Der frühere gemeinsame Produktidentitätscheck widersprach dem zulässigen Kategoriescope des Ethernet-Masters.
- `scope_kind: category` erlaubt ausschließlich Ethernet-Planungsclaims ab Regelstand 1.1; kein erfundenes Modell, keine freigegebenen Profile, keine Produktintegration oder Produktkriterien. Produktclaims behalten sämtliche bisherigen Checks.
- Status-Anchor, offizielle abgerufene Quelle, passende Kategorie, Planchecks, PDF-Sichtprüfung (falls erforderlich), Gegenprobe, Widerspruchsauflösung und Sicherheitsgrenze bleiben verbindlich. Ein älterer Roadmapbeleg allein beweist weder aktuelle Umsetzung noch einen Einführungstermin.
- Synthetische Regressionen in `tests/test_fix01_category_planning.py`; bisherige Snapshots und Ausgangsmatrizen unverändert. Geänderter Regelstand erfordert neuen Lauf mit aktuellen Instruktionshashes; alte Läufe zur Reproduktion am ursprünglichen Commit ausführen. Keine fachliche Marktfreigabe durch Softwaretests.
