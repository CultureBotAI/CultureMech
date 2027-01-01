"""Reviewed source conflicts shared by the occurrence inventory and graph export."""

import hashlib
import json
from collections.abc import Mapping
from typing import Any

JCM1503_HOLD = ("CultureMech:015920", "solutions/1/composition", 0)


def jcm1503_hold_matches(recipe: Mapping[str, Any]) -> bool:
    """Bind the MIM #1241 source conflict before emitting any part of JCM1503."""
    try:
        descriptor = recipe["solutions"][1]["composition"][0]
    except (IndexError, KeyError, TypeError):
        return False
    encoded = json.dumps(descriptor, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest() == (
        "370bd435a7b15e1b1a4316bf404cb65f5bd591d1dc116375f735838aa6be59cc"
    )
