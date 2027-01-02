"""Prove the buffer label repairs against the saved KOMODO rows and review pins."""

import hashlib
import json
from collections import Counter

import pytest
import yaml
from review_solution_concentration_evidence import followup_chain

from tests.test_medium_concentration_batch import AUDIT, FOLLOWUPS, REPORTS, ROOT

PLAN = REPORTS / "20270102-buffer-names/plan.json"


@pytest.mark.parametrize(
    "plan,komodo_ids",
    [
        (PLAN, {"1063", "220_13870", "372_18494", "372_18495", "830_21670", "86_19627"}),
        (REPORTS / "20270102-buffer-phrases/plan.json", {"1285", "195a", "163_10520"}),
    ],
)
def test_buffer_names_match_komodo_and_preserve_reviewed_rows(monkeypatch, plan, komodo_ids):
    assert plan in FOLLOWUPS
    records = json.loads(plan.read_bytes())["records"]
    inventory = json.loads((REPORTS / "20261007-komodo-source-inventory.json").read_bytes())
    sources = {row["path"]: row for row in inventory["records"] if row["komodo_id"] in komodo_ids}
    assert len(records) == len(sources) == len(komodo_ids)
    successors = [r for plan in FOLLOWUPS for r in json.loads(plan.read_bytes())["records"]]
    monkeypatch.setattr(AUDIT, "counts", Counter())
    for item in records:
        source = sources.pop(item["path"])
        assert source["id"] == item["id"]
        assert source["before_sha256"] == item["before_sha256"]
        label = source["mapping"]["cells"][2].partition(", ")[2]
        assert yaml.safe_load(item["before_text"])["notes"].startswith(f"pH buffer: {label} |")
        assert f"{label}</TD>" in source["mapping"]["snippet"]
        assert item["source"] == f"KOMODO ModelSEED {source['komodo_id']}, pH column"
        chain = [item, *followup_chain(item, successors)]
        current = (ROOT / item["path"]).read_bytes()
        restored = AUDIT.invert_chain(current, chain)
        assert restored == yaml.safe_load(item["before_text"])


def test_buffer_successor_rejects_an_added_identity_even_if_rehashed():
    item = json.loads(PLAN.read_bytes())["records"][0]
    doc = yaml.safe_load(item["before_text"])
    row = doc["ingredients"][item["index"]]
    row["preferred_term"] = "Na-sesquicarbonate"
    row["data_quality_flags"].append("needs_manual_curation")
    row["term"] = {"id": "TEST:1", "label": "unreviewed"}
    doc["curation_history"].append({"action": item["action"], "source": item["source"]})
    raw = yaml.safe_dump(doc).encode()
    item["after_sha256"] = hashlib.sha256(raw).hexdigest()
    with pytest.raises(AssertionError):
        AUDIT.invert_chain(raw, [item])
