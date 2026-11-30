"""Shared, dependency-free helpers for the market-intelligence pipeline."""
from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX_FIELDS = [
    "company", "measurement_principle", "technology", "status", "product",
    "communication_profile", "reason", "source", "link", "source_type",
    "publication_date", "retrieval_date", "confidence", "negative_evidence",
    "change_date_evidence",
]


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else ROOT / path


def load_yaml(path: str | Path) -> dict:
    """Load JSON-compatible YAML, keeping runtime dependency-free."""
    with resolve(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with resolve(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: str | Path, rows: list[dict], fields: list[str]) -> None:
    target = resolve(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def normalized_technology(value: str) -> str:
    value = value.strip().casefold().replace("–", "-")
    if re.search(r"ethernet\s*-?\s*apl", value):
        return "Ethernet-APL"
    if "poe + podl" in value or "podl + poe" in value:
        return "PoE + PoDL"
    if "podl" in value and "poe" in value:
        return "PoE/PoDL"
    if "podl" in value:
        return "PoDL"
    if re.search(r"\bpoe\b|power over ethernet", value):
        return "PoE"
    return value


def confidence_number(value: str) -> int:
    match = re.search(r"\d+", value or "")
    return int(match.group()) if match else 0


def parse_iso_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def key(row: dict[str, str]) -> tuple[str, str, str]:
    technology = normalized_technology(row["technology"])
    if technology == "PoE/PoDL" and row.get("status") in {"PoE", "PoDL", "PoE + PoDL"}:
        technology = row["status"]
    return row["company"], row["measurement_principle"], technology


def display_stand(row: dict[str, str] | None) -> str:
    if not row:
        return "kein Eintrag"
    product = row.get("product", "").strip() or "kein Produkt dokumentiert"
    return f'{row.get("status", "").strip()} – {product}'

