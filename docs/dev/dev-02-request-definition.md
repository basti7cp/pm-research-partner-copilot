# DEV-02 – Auftragsdefinition

Ausgangsstand ist DEV-01 auf Commit `8d05aab`. Für neue Rechercheaufträge übersetzt Copilot die geklärte Nutzerabsicht in `request.json`. Python löst die Scope-Dimensionen auf, wählt genau eine passende registrierte Baseline und prüft die Pflichtdateien der Route. Die Bedienung ist in `docs/workflow.md` dokumentiert. Das ausführbare Eingabebeispiel liegt in `examples/request-definition/request.json`.

`define --check-only` prüft den Auftrag ohne Schreibzugriff auf den Lauf. `define` schreibt die geprüfte Definition atomar und verweigert das Überschreiben. Bei der weiteren Verarbeitung prüft die Pipeline die Request-Bindung und die abgeleiteten Werte erneut. Ein gültiger Preflight dokumentiert die technische Auftragsanlage. Aussagen über Quellenzugriff, Lesen und Verstehen von Anweisungen oder fachliche Qualität brauchen weiterhin die entsprechenden Nachweise.

Der Katalogstandard dieses Repos umfasst zwölf Unternehmen und acht Kategorien. Ein reiner Durchflussauftrag kann die fünf Durchflussprinzipien ausdrücklich in `scope.principle_ids` auswählen. Ein reiner APL-Auftrag setzt `scope.technology_ids` auf `["ethernet_apl"]`. Bestehende technische Fixtures und historische Läufe behalten ihren Einstieg. Die Verifikationsroute unterstützt die Auftragsanlage und Strukturprüfung. Ihr produktiver Export bleibt offen.

Lokale Abnahme: 411 erfolgreiche Unittests, darunter vier neue CLI-Tests mit Gegenproben, und 193 erfolgreiche Prüfpunkte der Schritt-7-Regression. Die Abnahme im Enterprise-Tenant steht aus.
