"""Normalize source volume spellings without inventing a batch denominator."""

from decimal import Decimal


def normalize_volume(amount, unit: str):
    """Keep absolute and per-litre inputs distinct until the importer's batch step."""
    key = str(unit or "").casefold().replace(" ", "")
    if key in {"ul", "μl", "ul/l", "μl/l"}:
        amount = Decimal(str(amount)) / 1000
        key = "ml" + key[2:]
    return amount, {"ml": "ml", "ml/l": "ml/L", "l": "L"}.get(key, unit)
