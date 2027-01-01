"""Regression checks for source amounts imported with the wrong physical basis."""

import json
from pathlib import Path

import pytest
import yaml

from culturemech.export.kgx_export import _quantity
from tests.test_medium_concentration_batch import AUDIT, FOLLOWUPS

ROOT = Path(__file__).resolve().parents[1] / "data/normalized_yaml"


def record(name, folder="bacterial"):
    return yaml.safe_load((ROOT / folder / f"{name}.yaml").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "name, field",
    [("pplo_glucose_broth", "ingredients"), ("mediadive_3816_Main_sol_J163", "composition")],
)
def test_penicillin_activity_is_not_a_mass(name, field):
    row = record(name)[field][5]
    assert row["preferred_term"] == "Penicillin"
    assert row["concentration"]["unit"] == "VARIABLE"
    assert _quantity(row["concentration"])[1:] == (None, None)
    assert "1000000 U" in row["notes"]
    assert '"unit": "U"' in row["evidence"][-1]["snippet"]


def test_source_amount_successors_reverse_to_the_reviewed_bytes():
    plan = AUDIT.PLAN.parent.parent / "20270101-source-amounts/plan.json"
    assert FOLLOWUPS.count(plan) == 1
    records = json.loads(plan.read_bytes())["records"]
    expected = [2522, 12894]
    assert [item["id"] for item in records] == [f"CultureMech:{n:06d}" for n in expected]
    for item in records:
        original = json.loads((plan.parent.parent / item["batch"] / "plan.json").read_bytes())
        (review,) = [r for r in original["records"] if r["path"] == item["path"]]
        assert review["after_sha256"] == item["before_sha256"]
        raw = (ROOT.parents[1] / item["path"]).read_bytes()
        assert AUDIT.invert_chain(raw, [item]) == yaml.safe_load(item["before_text"])
