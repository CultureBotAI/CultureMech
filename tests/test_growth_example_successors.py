"""Growth example successors (#842) may add growth claims, never change a recipe."""

import copy
import hashlib
import json
from collections import Counter

import pytest
import yaml
from audit_growth_example_successor import ACTION, PLAN, check_semantics, restore_before

from tests.test_medium_concentration_batch import AUDIT, FOLLOWUPS, ROOT

RECORDS = json.loads(PLAN.read_text())["records"]


@pytest.fixture(autouse=True)
def isolated_counts(monkeypatch):
    monkeypatch.setattr(AUDIT, "counts", Counter())


def example():
    item = copy.deepcopy(next(r for r in RECORDS if r["id"] == "CultureMech:001751"))
    return item, yaml.safe_load(item["before_text"]), yaml.safe_load(item["after_text"])


def test_plan_is_registered_once_and_every_edge_matches_the_corpus():
    assert FOLLOWUPS.count(PLAN) == 1
    assert len(RECORDS) == len({r["path"] for r in RECORDS}) == 93
    for item in RECORDS:
        assert item["action"] == ACTION
        raw = (ROOT / item["path"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == item["after_sha256"]
        assert restore_before(raw, item["path"]) == item["before_text"].encode()
        assert AUDIT.invert_chain(raw, [item]) == yaml.safe_load(item["before_text"])


def test_reviewed_example_passes_and_counts_its_additions():
    item, before, after = example()
    delta = check_semantics(before, after, item)
    assert delta["new_target_organisms"] == 2
    assert delta["new_curation_history"] == 1


def amount(doc):
    doc["ingredients"][0]["concentration"]["value"] = "9999"


def identity(doc):
    doc["ingredients"][0]["preferred_term"] = "Wrong chemical"


def history(doc):
    doc["curation_history"][0]["notes"] = "Overwritten history"


def no_event(doc):
    doc["curation_history"].pop()


def reference(doc):
    doc["references"][0]["reference"] = "doi:10.0000/wrong"


def reference_notes(doc):
    doc["references"][0]["notes"] = "Lost source digest"


def removed_reference(doc):
    doc["references"].pop(0)


def snippet(doc):
    doc["target_organisms"][-1]["evidence"][0]["snippet"] = ""


def no_evidence(doc):
    doc["target_organisms"][-1]["evidence"] = []


def refuted(doc):
    doc["target_organisms"][-1]["evidence"][0]["supports"] = "REFUTE"


def unidentified(doc):
    doc["target_organisms"][-1].pop("strain")
    doc["target_organisms"][-1].pop("genome_assembly_id", None)


def unknown_variant(doc):
    doc["target_organisms"][-1]["scoped_to_variant"] = "No such variant"


def new_field(doc):
    doc["ph_value"] = 1.0


def variant_without_evidence(doc):
    doc.setdefault("variants", []).append(
        {"name": "Unreviewed variant", "modifications": ["Agar 15 g/L instead of 20 g/L."]}
    )


def variant_evidence_without_snippet(doc):
    doc.setdefault("variants", []).append(
        {
            "name": "Unreviewed variant",
            "modifications": ["Agar 15 g/L instead of 20 g/L."],
            "evidence": [{"reference": "https://example.org/strain", "supports": "SUPPORT"}],
        }
    )


def variant_evidence_refutes(doc):
    doc.setdefault("variants", []).append(
        {
            "name": "Unreviewed variant",
            "modifications": ["Agar 15 g/L instead of 20 g/L."],
            "evidence": [
                {
                    "reference": "https://example.org/strain",
                    "snippet": "no growth",
                    "supports": "REFUTE",
                }
            ],
        }
    )


MUTATIONS = [
    amount,
    identity,
    history,
    no_event,
    reference,
    reference_notes,
    removed_reference,
    snippet,
    no_evidence,
    refuted,
    unidentified,
    unknown_variant,
    new_field,
    variant_without_evidence,
    variant_evidence_without_snippet,
    variant_evidence_refutes,
]


@pytest.mark.parametrize("mutate", MUTATIONS, ids=lambda f: f.__name__)
def test_each_unreviewed_change_fails_the_structural_check(mutate):
    item, before, after = example()
    mutate(after)
    with pytest.raises(AssertionError):
        check_semantics(before, after, item)


def test_changed_or_removed_earlier_organism_fails():
    item, _, after = example()
    before = copy.deepcopy(after)
    before["target_organisms"].pop()
    before["curation_history"].pop()
    assert check_semantics(before, after, item)["new_target_organisms"] == 1
    removed = copy.deepcopy(after)
    removed["target_organisms"].pop(0)
    after["target_organisms"][0]["preferred_term"] = "Another organism"
    for changed in (after, removed):
        with pytest.raises(AssertionError):
            check_semantics(before, changed, item)


def test_rehashing_the_plan_entry_cannot_hide_a_change():
    item, _, after = example()
    after["target_organisms"][-1]["strain"] = "DSM 1"
    raw = yaml.safe_dump(after).encode()
    item["after_text"], item["after_sha256"] = raw.decode(), hashlib.sha256(raw).hexdigest()
    with pytest.raises(AssertionError):
        AUDIT.invert_chain(raw, [item])
    with pytest.raises(AssertionError):
        restore_before(raw, item["path"])


def test_unregistered_records_pass_through_unchanged():
    raw = b"id: CultureMech:000000\n"
    assert restore_before(raw, "data/normalized_yaml/unregistered.yaml") == raw


def test_an_appended_variant_needs_supporting_evidence():
    item, before, after = example()
    after.setdefault("variants", []).append(
        {
            "name": "Reviewed variant",
            "modifications": ["pH 5."],
            "evidence": [
                {
                    "reference": "https://www.dsmz.de/collection/catalogue/details/culture/DSM-1",
                    "snippet": "pH 5",
                    "supports": "SUPPORT",
                }
            ],
        }
    )
    assert check_semantics(before, after, item)["new_target_organisms"] == 2
