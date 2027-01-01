"""Shared read view of a recipe's direct ingredients."""

import re
from collections.abc import Iterator, Mapping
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


CHEBI_ID = re.compile(r"CHEBI:[0-9]+")


def explicit_chebi_term(row: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """Read the ingredient's own grounding, excluding links to registry entries."""
    for field in ("term", "chebi_term"):
        term = row.get(field)
        if isinstance(term, Mapping) and CHEBI_ID.fullmatch(str(term.get("id"))):
            return term
    return None


def export_ingredients(recipe: Mapping[str, Any]) -> Iterator[dict[str, Any]]:
    """Yield direct rows and the inline stock components used by both ChEBI exports."""
    yield from ingredient_rows(recipe)
    for stock in recipe.get("solutions") or []:
        yield from ingredient_rows(stock)


def component_keys(row: Mapping[str, Any]) -> set[tuple[str, str]]:
    """Compare source rows by explicit term ID or by label, preserving punctuation and digits."""
    keys = set()
    label = " ".join(str(row.get("preferred_term") or "").casefold().split())
    if label:
        keys.add(("label", label))
    term = row.get("term")
    if isinstance(term, Mapping) and term.get("id"):
        keys.add(("term", term["id"]))
    return keys
