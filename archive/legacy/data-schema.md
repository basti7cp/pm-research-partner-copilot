# Datenschema

Die Arbeitsdaten liegen als UTF-8-CSV in `data/input/`. Eine Zeile beschreibt genau eine Kombination aus Unternehmen, Messprinzip und Technologie.

| Feld | Bedeutung |
|---|---|
| `company` | Unternehmen aus `config/companies.yaml` |
| `measurement_principle` | Messprinzip aus `config/measurement_principles.yaml` |
| `technology` | `Ethernet-APL` oder PoE-/PoDL-Kontext |
| `status` | Kontrollierter Status aus `config/status_values.yaml` |
| `product` | Konkrete Produkt-/Lösungsbezeichnung |
| `communication_profile` | Explizit nachgewiesenes Profil; Ethernet-APL muss ausdrücklich genannt sein |
| `reason` | Kurze, prüfbare Statusbegründung |
| `source`, `link`, `source_type` | Quellenmetadaten |
| `publication_date`, `retrieval_date` | Quellenstand und ISO-Abrufdatum |
| `confidence` | Sicherheitslevel in Prozent; positive Fakten mindestens 95 % |
| `negative_evidence` | Pflichtnachweis für `nicht vorhanden` |
| `change_date_evidence` | Datierter Nachweis, wenn Delta `Neu` beansprucht wird |

`matrix_old.csv` ist die Baseline, `matrix_new.csv` der aktuelle Recherche-Stand. Generierte Dateien liegen unter `data/output/`.

