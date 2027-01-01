"""Read the three reviewed copy shapes against their saved stock records."""

import json
from pathlib import Path

import pytest
import yaml
from ingredient_occurrences import scan_ingredient_occurrences

SOURCE = Path(__file__).resolve().parents[1] / "data/normalized_yaml/bacterial"
PARENTS = {
    "013022": (
        "modified_thermus_medium_with_3_nacl",
        "TOGO_M634_Modified_Thermus_Medium_With_3_NaCl",
        "TOGO_M635_Modified_Thermus_Medium_With_3_NaCl",
    ),
    "013711": ("alkaline_diluted_ams_medium",),
    "011213": ("for_dsm_12341", "for_dsm_12344"),
}
STOCKS = {
    "013022": "mediadive_3963_Castenholz_basal_salt_solution",
    "013023": "mediadive_3964_Nitsch_s_trace_elements",
    "013711": "mediadive_4767_Iron_stock_solution_4_5_g_L",
    "011213": "mediadive_1776_Solution_C",
}


@pytest.fixture(scope="module")
def saved_records(tmp_path_factory):
    root = tmp_path_factory.mktemp("stock-copies")
    folder = root / "bacterial"
    folder.mkdir()
    for name in [*STOCKS.values(), *(name for group in PARENTS.values() for name in group)]:
        path = SOURCE / f"{name}.yaml"
        (folder / path.name).symlink_to(path)
    return root


def read(name):
    return yaml.safe_load((SOURCE / f"{name}.yaml").read_bytes())


@pytest.fixture(scope="module")
def scan(saved_records):
    result = scan_ingredient_occurrences(saved_records)
    assert not result.errors
    return result


@pytest.mark.parametrize("target", PARENTS)
def test_source_copy_occurrences(target, scan):
    stock = read(STOCKS[target])
    for name in PARENTS[target]:
        parent = read(name)
        index, copy = next(
            (i, s)
            for i, s in enumerate(parent["solutions"])
            if s.get("term", {}).get("id") == stock["term"]["id"]
            or s.get("culturemech_term", {}).get("id") == stock["id"]
        )
        rows = [
            row
            for row in scan.occurrences
            if row.recipe_id == parent["id"]
            and row.component_field == f"solutions/{index}/composition"
        ]
        if target == "011213":
            (row,) = rows
            assert row.component_index == 0
            assert json.loads(row.ingredient_json) == copy["composition"][0]
            assert row.source_path == f"bacterial/{name}.yaml"
            assert row.resolution_source == "source_conflict"
            assert stock["id"] in row.grounding_reason
            assert not row.resolved_identifier
        else:
            assert rows == []
