from __future__ import annotations

import copy
import importlib
import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
MediaDiveImporter = importlib.import_module(
    "culturemech.import.mediadive_importer"
).MediaDiveImporter


def load_migration():
    path = REPO / "scripts" / "repair_mediadive_jcm_structure.py"
    spec = importlib.util.spec_from_file_location("repair_mediadive_jcm_structure", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def importer_for(payload: dict) -> MediaDiveImporter:
    importer = MediaDiveImporter.__new__(MediaDiveImporter)
    importer.mediadive_dir = REPO / "tests" / "fixtures" / "missing" / "mediadive"
    importer.ingredients_by_name = {}
    importer._api_data_cache = {"data": [payload]}
    return importer


def small_payload() -> dict:
    return {
        "medium": {"id": "J1", "name": "TEST"},
        "solutions": [
            {
                "id": 1,
                "name": "Main sol. J1",
                "volume": 1000,
                "recipe": [
                    {
                        "compound": "Salt",
                        "compound_id": 1,
                        "amount": 2,
                        "unit": "g",
                        "g_l": 2.0,
                    },
                    {
                        "solution": "Trace stock",
                        "solution_id": 99,
                        "amount": 3,
                        "unit": "ml",
                    },
                ],
            },
            {
                "id": 99,
                "name": "Trace stock",
                "recipe": [
                    {
                        "compound": "Trace metal",
                        "compound_id": 2,
                        "amount": 4,
                        "unit": "g",
                        "g_l": 4.0,
                    }
                ],
            },
        ],
    }


def test_importer_keeps_stock_contents_out_of_final_ingredients():
    importer = importer_for(small_payload())

    ingredients = importer._parse_api_composition("J1")
    solutions = importer._parse_api_solutions("J1")

    assert [row["preferred_term"] for row in ingredients] == ["Salt"]
    assert [row["preferred_term"] for row in solutions] == ["Trace stock"]
    assert solutions[0]["term"]["id"] == "mediadive.solution:99"
    assert solutions[0]["concentration"] == {"value": "3", "unit": "ML_PER_L"}


@pytest.mark.parametrize(
    ("attribute", "expected"),
    [
        (
            "w/v) Yeast extract (BD-Difco, 10%",
            "10% (w/v) Yeast extract (BD-Difco) solution",
        ),
        (
            "w/v) Trypticase peptone (BD-BBL, 10%",
            "10% (w/v) Trypticase peptone (BD-BBL) solution",
        ),
        ("w/v) MES (pH 6.0, 20%", "20% (w/v) MES (pH 6.0) solution"),
    ],
)
def test_recovers_the_three_empty_mediadive_stock_labels(attribute: str, expected: str):
    item = {"compound": "", "compound_id": 1944, "attribute": attribute}
    assert MediaDiveImporter._api_stock_name(item) == expected


def test_migration_is_guarded_and_idempotent(monkeypatch):
    migration = load_migration()
    target = migration.Target(
        path="bacterial/test.yaml",
        direct_ingredients=("Salt",),
        solutions=(("Trace stock", "3", "mediadive.solution:99"),),
        merged_blank_value="7",
    )
    monkeypatch.setitem(migration.TARGETS, "J1", target)
    doc = {
        "media_term": {"term": {"id": "mediadive.medium:J1"}},
        "ingredients": [
            {"preferred_term": "Salt", "concentration": {"value": "2", "unit": "G_PER_L"}},
            {"preferred_term": "", "concentration": {"value": "7", "unit": "G_PER_L"}},
            {
                "preferred_term": "Trace metal",
                "concentration": {"value": "4", "unit": "G_PER_L"},
            },
        ],
        "curation_history": [],
    }

    repaired, changed = migration.repair_document(doc, small_payload(), "J1")

    assert changed is True
    assert [row["preferred_term"] for row in repaired["ingredients"]] == ["Salt"]
    assert [row["preferred_term"] for row in repaired["solutions"]] == ["Trace stock"]
    assert repaired["curation_history"][-1]["action"] == "RESTORED_STOCK_SOLUTION_BOUNDARIES"
    assert migration.repair_document(repaired, small_payload(), "J1")[1] is False

    wrong = copy.deepcopy(doc)
    wrong["ingredients"][1]["concentration"]["value"] = "8"
    with pytest.raises(ValueError, match="expected merged blank value 7"):
        migration.repair_document(wrong, small_payload(), "J1")


def test_volume_units_survive_primary_ingredients_stock_additions_and_pdf_rows():
    row = {"compound_id": 8, "compound": "Example", "amount": 250, "unit": "μl"}
    payload = {
        "medium": {"id": "example"},
        "solutions": [
            {
                "recipe": [
                    row,
                    {"solution_id": 12, "solution": "Test stock", "amount": 2, "unit": "ml/l"},
                    {**row, "amount": 3, "unit": "mL", "g_l": 0.6},
                ]
            }
        ],
    }
    importer = importer_for(payload)
    assert [s["concentration"] for s in importer._parse_api_solutions("example")] == [
        {"value": "2", "unit": "ML_PER_L"}
    ]
    assert [i["concentration"] for i in importer._parse_api_composition("example")] == [
        {"value": "0.00025", "unit": "L"},
        {"value": "0.6", "unit": "G_PER_L"},
    ]
    importer.compositions = {
        "pdf": {"composition": [{"name": "Example", "concentration": "1", "unit": "l"}]}
    }
    assert importer._parse_composition_ingredients("pdf")[0]["concentration"] == {
        "value": "1",
        "unit": "L",
    }


@pytest.mark.parametrize(
    "unit,amount,expected",
    [("µl/L", 160, "0.16"), ("mL", 1, "4"), ("ml/l", 1, "1"), ("μl", 250, "1")],
)
def test_standalone_stock_volumes_keep_their_basis(tmp_path, unit, amount, expected):
    from decimal import Decimal

    from import_mediadive_solutions import MediaDiveSolutionImporter

    source = tmp_path / "source.json"
    source.write_text('{"data": []}')
    reader = MediaDiveSolutionImporter(source, tmp_path, dry_run=True)
    item = reader._convert_ingredient({"compound": "Example", "unit": unit, "amount": amount}, 250)
    assert item["concentration"]["unit"] == "ML_PER_L"
    assert Decimal(item["concentration"]["value"]) == Decimal(expected)


@pytest.mark.parametrize(
    "medium_id, stock, amount, unit, batch, expected, expected_unit",
    [
        ("1494", True, 200, "µl", 200, 1, "ML_PER_L"),
        ("465i", False, 100, "mg/l", 1000, 100, "MG_PER_L"),
        ("J1248", False, 60, "&#956;l", 1059, 0.06 * 1000 / 1059, "ML_PER_L"),
        ("1841", False, 160, "µl/L", 250, 0.16, "ML_PER_L"),
    ],
)
def test_saved_primary_quantities(medium_id, stock, amount, unit, batch, expected, expected_unit):
    item = (
        {"solution_id": 1, "solution": "Example"}
        if stock
        else {"compound_id": 1, "compound": "Example"}
    )
    item.update(amount=amount, unit=unit)
    reader = importer_for(
        {"medium": {"id": medium_id}, "solutions": [{"volume": batch, "recipe": [item]}]}
    )
    rows = (
        reader._parse_api_solutions(medium_id)
        if stock
        else reader._parse_api_composition(medium_id)
    )
    result = rows[0]["concentration"]
    assert result["unit"] == expected_unit
    assert float(result["value"]) == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize(
    "sid,amount,unit,batch,expected,expected_unit",
    [
        (3071, 1, "mg/ml", 10, 1, "G_PER_L"),
        (3074, 1, "mg/ml", 1, 1, "G_PER_L"),
        (3083, 1, "mg/ml", 1, 1, "G_PER_L"),
        (5384, 60, "&#956;l", 1059, 0.06 * 1000 / 1059, "ML_PER_L"),
        (1, 60, "µl", None, 0.00006, "L"),
        (2, 60, "µl", 0, 0.00006, "L"),
        (3, 3, "mg/L", 250, 3, "MG_PER_L"),
        (4, 60, "µl", "unknown", 0.00006, "L"),
    ],
)
def test_saved_stock_quantities(tmp_path, sid, amount, unit, batch, expected, expected_unit):
    from import_mediadive_solutions import MediaDiveSolutionImporter

    source = tmp_path / "example.json"
    source.write_text('{"data": []}')
    reader = MediaDiveSolutionImporter(source, tmp_path, dry_run=True)
    payload = {
        "id": sid,
        "name": "Example",
        "recipe": [{"compound": "Example", "amount": amount, "unit": unit}],
    }
    if batch is not None:
        payload["volume"] = batch
    result = reader._convert_solution(payload)["composition"][0]["concentration"]
    assert result["unit"] == expected_unit
    assert float(result["value"]) == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize("unit", ["ï¿½l", "ml/aliquot"])
def test_unresolved_volume_keeps_its_source_notation(unit):
    item = {"compound_id": 1, "compound": "Example", "amount": 3, "unit": unit}
    payload = {"medium": {"id": "test"}, "solutions": [{"volume": 250, "recipe": [item]}]}
    quantity = importer_for(payload)._parse_api_composition("test")[0]["concentration"]
    assert quantity == {"value": f"3 {unit}", "unit": "VARIABLE"}


def test_volume_attribute_and_source_amount_survive_import_without_a_percentage(tmp_path):
    from import_mediadive_solutions import MediaDiveSolutionImporter

    source = tmp_path / "example.json"
    source.write_text('{"data": []}')
    reader = MediaDiveSolutionImporter(source, tmp_path, dry_run=True)
    item = {
        "compound": "Example",
        "compound_id": 1524,
        "amount": 100,
        "unit": "ml",
        "attribute": "Example attribute",
        "condition": "Example condition",
        "g_l": None,
    }
    row = reader._convert_ingredient(item, None)
    assert row["term"]["id"] == "mediadive.compound:1524"
    assert row["concentration"]["unit"] != "PERCENT_V_V"
    assert "100 ml" in row["notes"]
    assert "Example attribute" in row["notes"] and "Example condition" in row["notes"]


def test_unsupported_percentage_is_kept_as_source_text_only(tmp_path):
    import json

    from ingredient_occurrences import scan_ingredient_occurrences

    from culturemech.export.kgx_export import _quantity

    doc = tmp_path / "example.yaml"
    doc.write_text(
        "id: CultureMech:900001\npreferred_term: Sample\nterm:\n  id: mediadive.solution:1\n"
        "composition:\n- preferred_term: Example\n  concentration: {value: '1000.0', unit: PERCENT_V_V}\n"
    )
    result = scan_ingredient_occurrences(tmp_path)
    assert not result.errors
    (row,) = result.occurrences
    quantity = json.loads(row.ingredient_json)["concentration"]
    assert quantity == {"value": "1000.0", "unit": "PERCENT_V_V"}
    assert (row.concentration_value, row.concentration_unit) == ("", "")
    qualifiers, value, unit = _quantity(quantity)
    assert (value, unit) == (None, None)
    assert "1000.0 PERCENT_V_V" in qualifiers[0]["qualifier_value"]
    assert _quantity({"value": "100", "unit": "PERCENT_V_V"})[1:] == ("100", "PERCENT_V_V")
    assert _quantity({"value": "1000", "unit": "ML_PER_L"})[1:] == ("1000", "ML_PER_L")


def test_unsupported_volume_fraction_cannot_distinguish_stock_identities():
    from culturemech.export.kgx_export import _solution_fingerprint

    def stock(quantity):
        return {
            "preferred_term": "Example",
            "composition": [{"preferred_term": "Component", "concentration": quantity}],
        }

    unknown = _solution_fingerprint(stock({}))
    assert _solution_fingerprint(stock({"unit": "PERCENT_V_V", "value": "1000.0"})) == unknown
    assert _solution_fingerprint(stock({"unit": "PERCENT_V_V", "value": "100"})) != unknown
