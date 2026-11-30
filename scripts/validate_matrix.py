#!/usr/bin/env python3
"""Validate completeness, controlled status values, evidence, dates, and confidence."""
from __future__ import annotations

import argparse
from collections import Counter

from common import confidence_number, load_yaml, normalized_technology, parse_iso_date, read_csv


def validate(rows: list[dict[str, str]], project: dict) -> list[str]:
    companies = load_yaml("config/companies.yaml")["companies"]
    principles = load_yaml("config/measurement_principles.yaml")["measurement_principles"]
    statuses = load_yaml("config/status_values.yaml")
    quality = load_yaml("config/source_quality.yaml")
    errors = []
    keys = Counter((r["company"], r["measurement_principle"], normalized_technology(r["technology"])) for r in rows)
    for company in companies:
        for principle in principles:
            count = keys[(company, principle, "Ethernet-APL")]
            if count != 1:
                errors.append(f"Ethernet-APL-Zelle {company}/{principle}: erwartet 1 Datensatz, gefunden {count}")
    previous = parse_iso_date(project["previous_retrieval_date"])
    current = parse_iso_date(project["current_retrieval_date"])
    if not previous or not current or current < previous:
        errors.append("Abrufdaten fehlen, sind ungültig oder aktuelles Datum liegt vor dem letzten Abruf")
    minimum = quality["minimum_confidence_percent"]
    for number, row in enumerate(rows, 2):
        tech = normalized_technology(row["technology"] + " " + row.get("status", ""))
        allowed_group = "ethernet_apl" if tech == "Ethernet-APL" else "poe_podl"
        if row["status"] not in statuses[allowed_group]:
            errors.append(f"Zeile {number}: unzulässiger Status {row['status']!r} für {allowed_group}")
        confidence = confidence_number(row["confidence"])
        if confidence < minimum and row["status"] != "keine Infos":
            errors.append(f"Zeile {number}: {confidence}% unter Mindestniveau; Status muss 'keine Infos' sein")
        if row["status"] in {"verfügbar", "in Planung", "PoE", "PoDL", "PoE + PoDL"}:
            if not row["source"].strip() or not row["link"].strip().startswith(("http://", "https://")):
                errors.append(f"Zeile {number}: positiver Status ohne benannte Quelle und direkten Link")
        if row["status"] == "nicht vorhanden" and not row.get("negative_evidence", "").strip():
            errors.append(f"Zeile {number}: 'nicht vorhanden' ohne expliziten Negativnachweis")
        if not parse_iso_date(row["retrieval_date"]):
            errors.append(f"Zeile {number}: Abrufdatum ist nicht ISO-8601: {row['retrieval_date']!r}")
    return errors


def main() -> int:
    print("Legacy-Prüfung ist keine Quellenfreigabe. Bitte run_pipeline.py validate verwenden.")
    return 2
    parser = argparse.ArgumentParser()
    parser.add_argument("matrix", nargs="?", default="data/input/matrix_new.csv")
    args = parser.parse_args()
    project = load_yaml("config/project.yaml")
    errors = validate(read_csv(args.matrix), project)
    if errors:
        print("VALIDIERUNG FEHLGESCHLAGEN")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("VALIDIERUNG BESTANDEN: Statuswerte, Vollständigkeit, Evidenz, Konfidenz und Datumslogik sind konsistent.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

