"""#619 must leave every earlier concentration and variant receipt reversible."""

import hashlib
import json
import re
from collections import Counter

import pytest
import yaml
from audit_variant_ingredient_successor import restore_before
from review_solution_concentration_evidence import followup_result_hash

from tests.test_medium_concentration_batch import AUDIT, FOLLOWUPS, REPORTS, ROOT


def test_soft_hyphen_successors(monkeypatch):
    monkeypatch.setattr(AUDIT, "counts", Counter())
    plan = REPORTS / "20270101-soft-hyphens/plan.json"
    assert FOLLOWUPS.count(plan) == 1
    edges = json.loads(plan.read_bytes())["records"]
    assert len({edge["path"] for edge in edges}) == len(edges) == 51
    for edge in edges:
        raw = (ROOT / edge["path"]).read_bytes()
        baseline = {**edge, "after_sha256": edge["before_sha256"]}
        assert followup_result_hash(baseline, [edge]) == (hashlib.sha256(raw).hexdigest(), 1)
        before = yaml.safe_load(edge["before_text"])
        assert AUDIT.invert_chain(raw, [edge]) == before
        corrected = yaml.safe_load(raw)
        assert corrected["curation_history"].pop()["action"] == "REMOVED_INVISIBLE_CHARACTERS"
        assert corrected == yaml.safe_load(
            re.sub("-\u00ad|\u00ad-|\u00ad", "-", edge["before_text"])
        )
        changed = raw + b"\n"
        with pytest.raises(AssertionError):
            AUDIT.invert_chain(
                changed, [{**edge, "after_sha256": hashlib.sha256(changed).hexdigest()}]
            )


def test_ajs_restores_both_earlier_reviews():
    path = "data/normalized_yaml/bacterial/ajs.yaml"
    earlier = json.loads(AUDIT.VARIANT_INGREDIENT_PLAN.read_bytes())["records"]
    original = next(row for row in earlier if row["path"] == path)
    raw = (ROOT / path).read_bytes()
    citations = json.loads(AUDIT.PAPER_CITATION_PLAN.read_bytes())["records"]
    paper = next(row for row in citations if row["path"] == path)
    restored = restore_before(raw, path)
    assert restored == original["before_text"].encode()
    assert hashlib.sha256(restored).hexdigest() == paper["after_sha256"]
    with pytest.raises(AssertionError):
        restore_before(raw + b"\n", path)
