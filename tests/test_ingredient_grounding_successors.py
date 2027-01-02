"""The mapping fixes in #892 must preserve the earlier concentration reviews."""

import hashlib
import json
from collections import Counter

import pytest
import yaml
from review_solution_concentration_evidence import followup_chain, get_node

from tests.test_medium_concentration_batch import AUDIT, FOLLOWUPS, REPORTS, ROOT


def test_grounding_successors_restore_all_six_concentration_reviews(monkeypatch):
    assert FOLLOWUPS.count(AUDIT.GROUNDING_PLAN) == 1
    raw = AUDIT.GROUNDING_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == (
        "589faa9438d8dc58a3c9a5cfa73828b4524a523edbdbd95deaadc802b3e410f7"
    )
    records = json.loads(raw)["records"]
    paths = {r["path"] for r in records}
    assert len(records) == len(paths) == 6
    successors = [r for plan in FOLLOWUPS for r in json.loads(plan.read_bytes())["records"]]
    monkeypatch.setattr(AUDIT, "counts", Counter())
    seen = set()
    for batch in (
        "20261007-mediadive-media-1000-1500",
        "20261007-mediadive-media-2500-3000",
        "20261007-komodo-media-2000-2500",
        "20261008-komodo-media-3000-3633",
    ):
        for original in json.loads((REPORTS / batch / "plan.json").read_bytes())["records"]:
            if original["path"] not in paths:
                continue
            chain = followup_chain(original, successors)
            assert sum(edge in records for edge in chain) == 1
            current = (ROOT / original["path"]).read_bytes()
            restored = AUDIT.invert_chain(current, chain)
            assert restored["id"] == original["id"]
            for claim in original["claims"]:
                if claim["pointer"] is not None:
                    row = get_node(restored, claim["pointer"])
                    assert row.get("concentration") == claim["old"]
            seen.add(original["path"])
    assert seen == paths


@pytest.mark.parametrize("mutation", ["amount", "stock_unit", "history", "ingredient"])
def test_rehashing_cannot_hide_changes_to_grounding_successor(mutation):
    item = next(
        r
        for r in json.loads(AUDIT.GROUNDING_PLAN.read_bytes())["records"]
        if r["id"] == "CultureMech:003033"
    )
    doc = yaml.safe_load((ROOT / item["path"]).read_bytes())
    if mutation == "amount":
        doc["ingredients"][0]["concentration"]["value"] = "9999"
    elif mutation == "stock_unit":
        doc["solutions"][0]["composition"][10]["concentration"]["unit"] = "MILLIMOLAR"
    elif mutation == "history":
        doc["curation_history"][0]["notes"] = "Rewritten history"
    else:
        doc["solutions"][0]["composition"][10]["preferred_term"] = "Different ingredient"
    raw = yaml.safe_dump(doc).encode()
    item["after_sha256"] = hashlib.sha256(raw).hexdigest()
    with pytest.raises(AssertionError, match="outside the reviewed mapping"):
        AUDIT.invert_chain(raw, [item])
