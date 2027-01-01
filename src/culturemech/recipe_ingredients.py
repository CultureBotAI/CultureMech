"""Shared read view of a recipe's direct ingredients."""

from collections.abc import Mapping
from typing import Any


def is_composition_marker(row: object) -> bool:
    """The SolutionRecipe stub is an instruction, even when the stock is empty."""
    if not isinstance(row, Mapping):
        return False
    return str(row.get("preferred_term")).strip().casefold() == "see source for composition"


def ingredient_rows(record: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Stock composition takes precedence. Keep genuine single ingredients."""
    rows = record.get("composition") or record.get("ingredients") or []
    return [row for row in rows if not is_composition_marker(row)]
