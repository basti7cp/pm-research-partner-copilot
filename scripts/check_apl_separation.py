#!/usr/bin/env python3
"""Reject Ethernet-APL positives whose evidence only proves PoE/PoDL/general Ethernet."""
from __future__ import annotations

import argparse
import re

from common import normalized_technology, read_csv

APL = re.compile(r"ethernet\s*[-–]?\s*apl", re.I)
OTHER = re.compile(r"\b(?:poe|podl|profinet|modbus\s*tcp|ethernet/ip|industrial\s+ethernet|tcp/ip)\b", re.I)
POSITIVE = {"verfügbar", "in Planung"}


def check(rows: list[dict[str, str]]) -> list[str]:
    errors = []
    for number, row in enumerate(rows, 2):
        if normalized_technology(row["technology"]) != "Ethernet-APL" or row["status"] not in POSITIVE:
            continue
        evidence = " ".join(row.get(field, "") for field in ("communication_profile", "reason", "source", "product"))
        if not APL.search(evidence):
            alternative = sorted(set(match.group(0) for match in OTHER.finditer(evidence)))
            detail = ", ".join(alternative) if alternative else "kein expliziter Ethernet-APL-Nachweis"
            errors.append(f"Zeile {number} {row['company']}/{row['measurement_principle']}: {detail}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("matrix", nargs="?", default="data/input/matrix_new.csv")
    args = parser.parse_args()
    errors = check(read_csv(args.matrix))
    if errors:
        print("TRENNUNGSPRÜFUNG FEHLGESCHLAGEN")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("LEGACY-TEXTPRÜFUNG (keine fachliche Freigabe): Kein positiver Ethernet-APL-Status basiert nur auf PoE, PoDL oder allgemeinem Ethernet.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

