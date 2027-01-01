"""Audit the growth example successors of 28 December 2026 without exempting recipe content.

Purpose: let the sealed concentration audits accept the records that gained growth examples
(#842). Inputs: one digest-pinned plan with the exact bytes before and after. Output:
structural counters or the exact earlier bytes. This is a structural check. It does not
approve any growth claim, and it reads no Git history, so it survives a squash merge.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ACTION = "REGISTERED_GROWTH_EXAMPLE_SUCCESSOR"
PLAN = ROOT / "reports/ingredient_concentration_curation/20261228-growth-examples/plan.json"
PLAN_SHA256 = "169a3a0091593523a4e7cc2df9465729ec29a21b4235f2ffd7aa2b70101ecaad"
EVENTS = {
    "ADDED_GROWTH_EVIDENCE",
    "CLARIFIED_VARIANT_SCOPE",
    "CORRECTED_REFERENCE_TITLE",
    "SCOPED_GROWTH_TO_VARIANT",
}
APPENDED = ("target_organisms", "variants", "references", "curation_history")
ALLOWED = {*APPENDED, "organism_culture_type"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def provenance_counts(node):
    result = Counter()
    if isinstance(node, dict):
        for key, value in node.items():
            if key in {"evidence", "references", "curation_history"}:
                result["new_" + key] += len(value)
            else:
                result.update(provenance_counts(value))
    elif isinstance(node, list):
        for value in node:
            result.update(provenance_counts(value))
    return result


def check_semantics(before, after, item):
    """Require an unchanged recipe, append-only lists and evidence for every new
    organism and for every appended variant."""
    assert before["id"] == after["id"] == item["id"], "Successor identity changed"
    assert {k: v for k, v in before.items() if k not in ALLOWED} == {
        k: v for k, v in after.items() if k not in ALLOWED
    }, "Growth successor changed recipe content"
    if "organism_culture_type" in before:
        assert after.get("organism_culture_type") == before["organism_culture_type"]
    added = {}
    for key in APPENDED:
        old, new = before.get(key) or [], after.get(key) or []
        assert len(new) >= len(old), f"Removed {key}"
        if key == "references":
            # Only the title of an existing citation may be corrected. The rule
            # is structural: that the new title is the right one is checked by
            # scripts/validate_recipe_references.py against the official
            # capture or the Crossref record (#848).
            for prior, current in zip(old, new, strict=False):
                assert {k: v for k, v in prior.items() if k != "title"} == {
                    k: v for k, v in current.items() if k != "title"
                }, "Rewrote citation"
                assert current.get("title") or not prior.get("title"), "Removed citation title"
        else:
            assert new[: len(old)] == old, f"Rewrote prior {key}"
        added[key] = new[len(old) :]
    assert added["target_organisms"], "No growth example added"
    assert added["curation_history"], "No history event"
    assert all(event.get("action") in EVENTS for event in added["curation_history"])
    assert all(entry.get("reference") for entry in added["references"]), "Empty citation"
    names = [variant["name"] for variant in after.get("variants") or []]
    assert len(names) == len(set(names)), "Duplicate inline variant name"
    for variant in added["variants"]:
        assert variant.get("name"), "Unnamed variant"
        assert variant.get("evidence"), "Appended variant has no evidence"
        for claim in variant["evidence"]:
            assert claim.get("reference") and claim.get("snippet"), "Incomplete variant evidence"
            assert claim.get("supports") == "SUPPORT", "Variant evidence does not support it"
    for organism in added["target_organisms"]:
        assert organism.get("preferred_term"), "Unnamed organism"
        assert organism.get("strain") or organism.get("genome_assembly_id"), "No strain or genome"
        scope = organism.get("scoped_to_variant")
        assert scope is None or scope in names, "Unknown variant scope"
        assert organism.get("evidence"), "Growth example has no evidence"
        for claim in organism["evidence"]:
            assert claim.get("reference") and claim.get("snippet"), "Incomplete evidence"
            assert claim.get("supports") == "SUPPORT", "Evidence does not support growth"
    delta = provenance_counts(after)
    delta.subtract(provenance_counts(before))
    assert all(value >= 0 for value in delta.values()), "Provenance was removed"
    delta["new_target_organisms"] = len(added["target_organisms"])
    return delta


@lru_cache(maxsize=1)
def registered():
    raw = PLAN.read_bytes()
    assert sha(raw) == PLAN_SHA256, "Reviewed growth example plan changed"
    records = json.loads(raw)["records"]
    by_path = {item["path"]: item for item in records}
    assert len(by_path) == len(records), "Duplicate growth example path"
    return by_path


def check(before, after, item):
    """Verify one registered edge: pinned entry, exact bytes and additions only."""
    assert item == registered().get(item["path"]), "Edge differs from the reviewed plan"
    for label, doc in (("before", before), ("after", after)):
        text = item[label + "_text"]
        assert sha(text.encode("utf-8")) == item[label + "_sha256"], "Snapshot hash mismatch"
        assert doc == yaml.load(text, Loader=yaml.CSafeLoader), f"The {label} content changed"
    return check_semantics(before, after, item)


def restore_before(raw, path):
    """Return the earlier bytes of a registered record after auditing this layer."""
    item = registered().get(path)
    if item is None:
        return raw
    assert sha(raw) == item["after_sha256"], "Current growth example successor hash mismatch"
    check(
        yaml.load(item["before_text"], Loader=yaml.CSafeLoader),
        yaml.load(raw, Loader=yaml.CSafeLoader),
        item,
    )
    return item["before_text"].encode("utf-8")
