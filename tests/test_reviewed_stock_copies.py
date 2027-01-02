"""Read the three reviewed copy shapes against their saved stock records."""

import json
from pathlib import Path

import pytest
import yaml
from ingredient_occurrences import build_unmapped_output, scan_ingredient_occurrences
from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin
from linkml.validator.report import Severity

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/normalized_yaml/bacterial"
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


def test_conflicting_stock_copies_validate_in_unmapped_summary(scan):
    output = build_unmapped_output(scan.occurrences)
    conflicts = [
        row["recipe_id"]
        for group in output["unmapped_ingredients"]
        for row in group["recipe_occurrences"]
        if row["resolution_source"] == "source_conflict"
    ]
    assert sorted(conflicts) == ["CultureMech:006689", "CultureMech:006691"]
    validator = Validator(
        schema=str(ROOT / "src/culturemech/schema/unmapped_ingredients_schema.yaml"),
        validation_plugins=[JsonschemaValidationPlugin(closed=True)],
    )
    report = validator.validate(output, target_class="UnmappedIngredientsCollection")
    assert not [issue.message for issue in report.results if issue.severity == Severity.ERROR]


@pytest.mark.parametrize("target", PARENTS)
def test_graph_keeps_only_supported_memberships(target, saved_records, monkeypatch):
    from culturemech.export import kgx_export as kgx

    monkeypatch.setenv(kgx.RECORDS_DIR_ENV, str(saved_records))
    shared = read(STOCKS[target])

    def parts(doc):
        return {
            (edge["subject"], edge["object"])
            for edge in kgx.transform(doc)
            if edge["predicate"] == kgx.HAS_PART
        }

    shared_parts = parts(shared)
    if target == "013022":
        assert (shared["id"], "CultureMech:013023") in shared_parts

    for name in PARENTS[target]:
        parent = read(name)
        edges = parts(parent)
        assert (parent["id"], shared["id"]) in edges
        assert not any(
            n["name"].startswith(f"Inline additions to {shared['id']}") for n in kgx.nodes(parent)
        )
        if target == "013711":
            # The only path to this chemical runs through the standalone stock.
            assert {a for a, b in edges | shared_parts if b == "CHEBI:30729"} == {shared["id"]}
        elif target == "011213":
            assert (shared["id"], "CHEBI:75228") in shared_parts
            assert not any(a == shared["id"] for a, b in edges)


@pytest.mark.parametrize(
    "name,index",
    [
        ("mediadive_3507_Vitamin_Mix_solution", 0),
        ("mediadive_1567_Main_sol_769", 6),
    ],
)
def test_withheld_volume_remains_visible_with_a_source(name, index, tmp_path):
    from bs4 import BeautifulSoup
    from ingredient_occurrences import _concentration_rows

    from culturemech.export.kgx_export import medium_to_ingredient_edge
    from culturemech.render_media_pages import make_env, render_one

    source = SOURCE / f"{name}.yaml"
    folder = tmp_path / "bacterial"
    folder.mkdir()
    (folder / source.name).symlink_to(source)
    result = scan_ingredient_occurrences(tmp_path)
    assert not result.errors
    row = next(row for row in result.occurrences if row.component_index == index)
    (summary,) = _concentration_rows([row])
    assert summary["status"] == "withheld"
    assert summary["source_locator"] == f"bacterial/{name}.yaml#/composition/{index}/concentration"
    assert (summary["value"], summary["unit"]) == ("", "")
    original = json.loads(row.ingredient_json)
    assert original == read(name)["composition"][index]

    status, _, slug = render_one(make_env(), source, tmp_path, tmp_path, "test")
    assert status == "rendered"
    page = BeautifulSoup((tmp_path / f"{slug}.html").read_text(), "html.parser")
    cells = page.select("#ingredients tbody tr")[index].find_all("td")
    assert "withheld" in cells[2].get_text().lower()
    assert original["concentration"]["value"] not in cells[2].get_text()
    assert original["term"]["id"] in cells[3].get_text()
    assert source.name in page.get_text()

    edge = medium_to_ingredient_edge(row.recipe_id, original)
    assert (edge["value"], edge["unit"]) == (None, None)
    assert any(
        original["concentration"]["value"] in q["qualifier_value"] for q in edge["qualifiers"]
    )
    if index == 6:
        # The below-threshold hold belongs only to the reviewed stock and compound.
        other = medium_to_ingredient_edge("CultureMech:999999", original)
        assert other["value"] == original["concentration"]["value"]
