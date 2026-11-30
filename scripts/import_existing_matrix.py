#!/usr/bin/env python3
"""Import the uploaded workbook into normalized baseline/current CSV files."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from common import MATRIX_FIELDS, ROOT, load_yaml, write_csv
from xlsx_reader import read_workbook


def clean_date(value: str) -> str:
    match = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", value or "")
    return f"{match.group(3)}-{match.group(2)}-{match.group(1)}" if match else value


def rows_as_dicts(rows):
    headers = rows[0]
    return [{headers[i]: row[i] if i < len(row) else "" for i in range(len(headers))} for row in rows[1:] if any(row)]


def import_matrix(workbook: Path) -> tuple[list[dict], list[dict]]:
    sheets = read_workbook(workbook)
    source_rows = rows_as_dicts(sheets["Quellenverzeichnis"])
    principles = set(load_yaml("config/measurement_principles.yaml")["measurement_principles"])
    source_rows = [row for row in source_rows if row.get("Messprinzip") in principles]
    current = []
    for source in source_rows:
        technology = source.get("Technologie") or source.get("Kommunikationsprofil / Technologie", "")
        current.append({
            "company": source.get("Unternehmen", ""),
            "measurement_principle": source.get("Messprinzip", ""),
            "technology": technology,
            "status": source.get("Neuer Status", ""),
            "product": source.get("Produkt / Lösung", ""),
            "communication_profile": source.get("Kommunikationsprofil / Zusatzinfo", technology),
            "reason": source.get("Begründung", ""),
            "source": source.get("Quelle", ""),
            "link": source.get("Link", ""),
            "source_type": source.get("Quellenart", ""),
            "publication_date": source.get("Veröffentlichungsdatum / Stand", ""),
            "retrieval_date": clean_date(source.get("Abrufdatum", "")),
            "confidence": source.get("Sicherheitslevel", ""),
            "negative_evidence": "",
            "change_date_evidence": "",
        })
    baseline = []
    delta_sheet = next((name for name in sheets if "Delta" in name), None)
    if delta_sheet:
        for item in rows_as_dicts(sheets[delta_sheet]):
            technology = item.get("Technologie", "Ethernet-APL")
            old_stand = item.get("Alter Stand", "")
            old_status = next((s for s in ["verfügbar", "in Planung", "nicht vorhanden", "keine Infos", "PoE + PoDL", "PoE", "PoDL"] if old_stand.startswith(s)), "keine Infos")
            product = old_stand.split(" – ", 1)[1] if " – " in old_stand else ""
            matching = next((row for row in current if row["company"] == item.get("Unternehmen") and row["measurement_principle"] == item.get("Messprinzip") and row["technology"] == technology), None)
            base = dict(matching or {field: "" for field in MATRIX_FIELDS})
            base.update(company=item.get("Unternehmen", ""), measurement_principle=item.get("Messprinzip", ""), technology=technology, status=old_status, product=product, retrieval_date="2026-06-03")
            baseline.append(base)
    if not baseline:
        baseline = [dict(row, retrieval_date="2026-06-03") for row in current]
    return baseline, current


def main() -> int:
    print('Legacy-Importer deaktiviert: scripts/run_pipeline.py import-legacy mit --run-dir verwenden. Originale werden nicht überschrieben.')
    return 2
    # Historical implementation retained below solely for audit comparison.
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", nargs="?", default=str(ROOT / "Market_Intelligence_Update_Ethernet_APL_2026-06-08_Aktualisiert.xlsx"))
    args = parser.parse_args()
    baseline, current = import_matrix(Path(args.workbook))
    write_csv("data/input/matrix_old.csv", baseline, MATRIX_FIELDS)
    write_csv("data/input/matrix_new.csv", current, MATRIX_FIELDS)
    print(f"Imported {len(baseline)} baseline and {len(current)} current records.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

