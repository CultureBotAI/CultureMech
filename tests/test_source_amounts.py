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
    expected = [2522, 12894, 14774, 15207, 10856, 11893, 13432, 14495, 14615]
    assert [item["id"] for item in records] == [f"CultureMech:{n:06d}" for n in expected]
    for item in records:
        original = json.loads((plan.parent.parent / item["batch"] / "plan.json").read_bytes())
        (review,) = [r for r in original["records"] if r["path"] == item["path"]]
        assert review["after_sha256"] == item["before_sha256"]
        raw = (ROOT.parents[1] / item["path"]).read_bytes()
        assert AUDIT.invert_chain(raw, [item]) == yaml.safe_load(item["before_text"])


@pytest.mark.parametrize(
    "name, volumes",
    [
        ("6049_Mail_sol_C58", {0: ("1", "L")}),
        ("841_Milk_Medium", {0: ("0.1", "L")}),
        ("1372_Main_sol_645a", {0: ("0.9", "L")}),
        ("2550_Solution_E", {0: ("0.000058", "L"), 1: ("0.1", "L")}),
        ("4451_Solution_C", {3: ("0.05", "L"), 5: ("variable", "VARIABLE")}),
        ("5620_Dibenzofuran_solution", {1: ("1", "L")}),
        ("575_Main_sol_310", {0: ("200", "ML_PER_L"), 3: ("variable", "VARIABLE")}),
    ],
)
def test_stock_input_volumes_are_not_percentages(name, volumes):
    rows = record("mediadive_" + name)["composition"]
    for row in rows:
        amount = row.get("concentration", {})
        if amount.get("unit") == "PERCENT_V_V":
            assert 0 <= float(amount["value"]) <= 100
    for index, expected in volumes.items():
        row = rows[index]
        amount = row["concentration"]
        assert (amount["value"], amount["unit"]) == expected
        assert row["evidence"][-1]["reference"].endswith("/solution/" + name.split("_")[0])
        if amount["unit"] in {"VARIABLE", "L"}:
            assert _quantity(amount)[1:] == (None, None)


def test_benzene_is_an_optional_substitution_only():
    doc = record("TOGO_M2474_Medium_Modified_For_Dechloromonas_SPP.")
    for field in ("ingredients", "solutions"):
        assert all("benzene" not in row["preferred_term"].lower() for row in doc[field])
    variant = next(v for v in doc["variants"] if "DSM 18852" in v["name"])
    (change,) = variant["ingredient_changes"]
    assert change["action"] == "REPLACE"
    assert change["replaced_ingredient"]["preferred_term"] == "Na-acetate"
    assert change["ingredient"]["term"]["id"] == "CHEBI:16716"
    amount = change["ingredient"]["concentration"]
    assert (amount["value"], amount["unit"]) == ("31.2", "MG_PER_L")
    assert "nominal" in amount["per_volume"]
    assert _quantity(amount)[1:] == (None, None)
    assert "1.56 mg/mL" in change["notes"] and "20 mL/L" in change["notes"]
    assert change["evidence"][0]["reference"].endswith("DSMZ_Medium944a.pdf")


@pytest.mark.parametrize(
    "name, label, percent",
    [("pm_argon75_n2o25", "#Ar", 75), ("pm_argon75_n2o25", "#N2O", 25), ("pm_n2o", "#N2O", 100)],
)
def test_atmosphere_has_no_dissolved_concentration(name, label, percent):
    rows = record(name, "specialized")["ingredients"]
    (gas,) = [row for row in rows if row["preferred_term"] == label]
    assert gas["concentration"]["unit"] == "VARIABLE"
    assert _quantity(gas["concentration"])[1:] == (None, None)
    assert f"{percent}%" in gas["notes"] and "gas" in gas["notes"]
    assert gas["evidence"][-1]["snippet"] == f"{label}\t{percent}\t%"
    filename = {"pm_n2o": "PM_N2O", "pm_argon75_n2o25": "PM_argon75_N2O25"}[name]
    merged = ROOT.parent / "merge_yaml" / "merged" / f"{filename}.yaml"
    source = (
        "https://bitbucket.org/berkeleylab/feba/src/"
        "a4708ffce004aa46158885278fe5229edc79d2ef/metadata/media"
    )
    for doc in (record(name, "specialized"), yaml.safe_load(merged.read_bytes())):
        (row,) = [item for item in doc["ingredients"] if item["preferred_term"] == label]
        assert row == gas
        assert row["evidence"][-1]["reference"] == source
        assert doc["references"][-1]["reference"] == source
        (event,) = [
            e for e in doc["curation_history"] if e["action"] == "WITHHELD_GAS_CONCENTRATION"
        ]
        assert event["source"] == source
        assert doc["sources"] == [{"database": "CultureBotHT", "database_id": doc["name"]}]
