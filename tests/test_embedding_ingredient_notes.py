"""Only a leading name with vendor details is an embedding fallback (#382)."""

import numpy as np
import pytest

from culturemech.embedding.aggregator import MediaVectorAggregator


@pytest.mark.parametrize("nested", [False, True])
def test_notes_do_not_promote_amounts_to_ingredient_ids(nested):
    aggregator = MediaVectorAggregator({"mediadive.ingredient:Example": np.ones(1)})
    rows = [
        {"notes": "Original amount: Example(Vendor)"},
        {"notes": "UTEX lists: amount 10 mL/L (stock)"},
        {"notes": "Example(Vendor)"},
        {"term": {"id": "CHEBI:1"}, "notes": "Example(Vendor)"},
    ]
    record = {"solutions": [{"composition": rows}]} if nested else {"ingredients": rows}
    assert aggregator._extract_ingredient_ids(record) == ["mediadive.ingredient:Example", "CHEBI:1"]
