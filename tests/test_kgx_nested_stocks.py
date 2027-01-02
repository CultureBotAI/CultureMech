"""Nested stock structure, volume bases and citations survive KGX publication."""

import hashlib
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from culturemech.export import kgx_export as kgx


def stock():
    return {
        "preferred_term": "Outer stock",
        "concentration": {"value": "10", "unit": "ML_PER_L"},
        "solutions": [
            {
                "preferred_term": "Inner stock",
                "concentration": {"value": "25", "unit": "PERCENT_V_V"},
                "composition": [
                    {
                        "preferred_term": "Sodium nitrate",
                        "term": {"id": "CHEBI:63005"},
                        "concentration": {
                            "value": "0.70",
                            "unit": "MOLAR",
                            "per_volume": "per liter of inner stock",
                        },
                        "evidence": [
                            {
                                "reference": "https://utex.org/products/das-macro-solution",
                                "snippet": "0.70 M",
                            }
                        ],
                    }
                ],
            }
        ],
    }


def record(outer):
    return {"id": "CultureMech:900001", "name": "Nested regression", "solutions": [outer]}


@pytest.fixture(autouse=True)
def empty_index(monkeypatch):
    monkeypatch.delenv(kgx.RECORDS_DIR_ENV, raising=False)


def test_nested_stocks_have_distinct_nodes_and_scoped_edges():
    outer = stock()
    inner = outer["solutions"][0]
    outer_id = kgx.nested_solution_target(outer)[0]
    inner_id = kgx.nested_solution_target(inner)[0]
    doc = record(outer)
    saved = deepcopy(doc)
    nodes = {n["id"]: n for n in kgx.nodes(doc)}
    assert nodes[outer_id]["name"] == "Outer stock"
    assert nodes[inner_id]["name"] == "Inner stock"
    edges = list(kgx.transform(doc))
    parent_link = next(e for e in edges if e["subject"] == outer_id and e["object"] == inner_id)
    assert (parent_link["value"], parent_link["unit"]) == ("25", "PERCENT_V_V")
    reagent = next(e for e in edges if e["subject"] == inner_id)
    assert reagent["object"] == "CHEBI:63005"
    assert reagent["value"] is None and reagent["unit"] is None
    assert "per liter of inner stock" in reagent["qualifiers"][0]["qualifier_value"]
    assert doc == saved


def test_nameless_stock_keeps_its_child_and_edges():
    outer = stock()
    outer["preferred_term"] = ""
    doc = record(outer)
    outer_id, minted = kgx.nested_solution_target(outer)
    assert minted and outer_id
    child_id = kgx.nested_solution_target(outer["solutions"][0])[0]
    nodes = {node["id"]: node["name"] for node in kgx.nodes(doc)}
    assert nodes[outer_id] == "Unnamed stock"
    edges = {(edge["subject"], edge["object"]) for edge in kgx.transform(doc)}
    assert {(doc["id"], outer_id), (outer_id, child_id), (child_id, "CHEBI:63005")} <= edges
    assert outer["preferred_term"] == ""


def test_nameless_stock_respects_an_existing_reference():
    outer = {**stock(), "preferred_term": "", "culturemech_term": {"id": "CultureMech:900003"}}
    assert kgx.nested_solution_target(outer) == ("CultureMech:900003", False)


def test_stock_component_citations_are_not_dropped():
    ingredient = stock()["solutions"][0]["composition"][0]
    edge = kgx.solution_to_ingredient_edge("CultureMech:900002", ingredient)
    assert edge["publications"] == ["https://utex.org/products/das-macro-solution"]


@pytest.mark.parametrize(
    "change", ["basis", "nested_dose", "nested_strength", "nested_basis", "nested_name"]
)
def test_formulation_distinctions_change_the_stock_fingerprint(change):
    first = stock()
    second = deepcopy(first)
    if change == "basis":
        first = first["solutions"][0]
        second = second["solutions"][0]
        second["composition"][0]["concentration"]["per_volume"] = "per liter of initial water"
    elif change == "nested_dose":
        second["solutions"][0]["concentration"]["value"] = "30"
    elif change == "nested_strength":
        second["solutions"][0]["composition"][0]["concentration"]["value"] = "0.02"
    elif change == "nested_basis":
        second["solutions"][0]["concentration"]["per_volume"] = "per liter of starting carrier"
    else:
        second["solutions"][0]["preferred_term"] = "Different inner stock"
    assert kgx.nested_solution_target(first)[0] != kgx.nested_solution_target(second)[0]


def test_receiving_dose_is_not_part_of_stock_identity():
    first = stock()
    second = deepcopy(first)
    second["concentration"] = {
        "value": "20",
        "unit": "ML_PER_L",
        "per_volume": "per liter of carrier",
    }
    assert kgx.nested_solution_target(first)[0] == kgx.nested_solution_target(second)[0]


def test_permutation_of_nested_stocks_preserves_identity():
    first = stock()
    child = deepcopy(first["solutions"][0])
    child["preferred_term"] = "Second child"
    first["solutions"].append(child)
    second = deepcopy(first)
    second["solutions"].reverse()
    assert kgx.nested_solution_target(first)[0] == kgx.nested_solution_target(second)[0]


def test_flat_unqualified_stocks_keep_legacy_ids():
    value = {
        "preferred_term": "Flat stock",
        "composition": [
            {"preferred_term": "NaCl", "concentration": {"value": "1", "unit": "G_PER_L"}}
        ],
    }
    legacy = hashlib.sha1(repr(("Flat stock", [("NaCl", "1", "G_PER_L")])).encode()).hexdigest()[:8]
    assert kgx.nested_solution_target(value)[0] == "CultureMech:solution_Flat_stock_" + legacy


def test_referenced_child_is_linked_without_reminting_its_composition():
    outer = stock()
    child = outer["solutions"][0]
    child["culturemech_term"] = {"id": "CultureMech:900003", "label": "Referenced stock"}
    doc = record(outer)
    outer_id = kgx.nested_solution_target(outer)[0]
    assert any(
        e["subject"] == outer_id and e["object"] == "CultureMech:900003" for e in kgx.transform(doc)
    )
    assert not any(e["subject"] == "CultureMech:900003" for e in kgx.transform(doc))
    assert not any(n["id"] == "CultureMech:900003" for n in kgx.nodes(doc))


@pytest.mark.parametrize("operation", ["fingerprint", "nodes", "edges"])
def test_inline_cycles_are_rejected_explicitly(operation):
    outer = stock()
    outer["solutions"][0]["solutions"] = [outer]
    with pytest.raises(ValueError, match="[Cc]yclic"):
        if operation == "fingerprint":
            kgx.nested_solution_target(outer)
        elif operation == "nodes":
            list(kgx.nodes(record(outer)))
        else:
            list(kgx.transform(record(outer)))


JCM1503 = (
    Path(__file__).resolve().parents[1]
    / "data/normalized_yaml/bacterial"
    / "JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml"
)


def test_jcm1503_withholds_only_the_reviewed_occurrence():
    recipe = yaml.safe_load(JCM1503.read_text())
    stock = recipe["solutions"][1]
    target, _ = kgx.nested_solution_target(stock)
    held, adjacent = (target, "CHEBI:86360"), (target, "CHEBI:33118")

    def endpoints(doc):
        return {(edge["subject"], edge["object"]) for edge in kgx.transform(doc)}

    assert held not in endpoints(recipe)
    assert adjacent in endpoints(recipe)
    assert held in endpoints({**recipe, "id": "CultureMech:900001"})

    # An unrelated occurrence of the very same descriptor is still eligible.
    recipe["ingredients"].append(deepcopy(stock["composition"][0]))
    assert (recipe["id"], held[1]) in endpoints(recipe)


@pytest.mark.parametrize("change", ["move", "edit", "remove"])
def test_jcm1503_source_drift_stops_before_the_first_edge(change):
    recipe = yaml.safe_load(JCM1503.read_text())
    rows = recipe["solutions"][1]["composition"]
    if change == "move":
        rows[0], rows[1] = rows[1], rows[0]
    elif change == "edit":
        rows[0]["preferred_term"] = "changed"
    else:
        recipe["solutions"].pop(1)
    with pytest.raises(ValueError, match="JCM1503"):
        next(kgx.transform(recipe))


def test_referenced_copy_keeps_local_rows_and_child_off_the_shared_record(tmp_path, monkeypatch):
    records = tmp_path / "example"
    records.mkdir()
    (records / "shared.yaml").write_text(
        "id: CultureMech:900003\npreferred_term: Shared\nterm:\n  id: mediadive.solution:3\n"
        "composition:\n- preferred_term: Covered\n  term:\n    id: CHEBI:63005\n"
    )
    (records / "child.yaml").write_text(
        "id: CultureMech:900004\npreferred_term: Child\nterm:\n  id: mediadive.solution:4\n"
        "composition:\n- preferred_term: Common\n"
    )
    monkeypatch.setenv(kgx.RECORDS_DIR_ENV, str(tmp_path))
    parent = {
        "preferred_term": "Shared",
        "culturemech_term": {"id": "CultureMech:900003"},
        "composition": [
            {"preferred_term": "Alias", "term": {"id": "CHEBI:63005"}},
            {"preferred_term": "Only here", "term": {"id": "CHEBI:32312"}},
        ],
        "solutions": [
            {
                "preferred_term": "Child",
                "term": {"id": "mediadive.solution:4"},
                "composition": [
                    {"preferred_term": "common"},
                    {"preferred_term": "Child addition", "term": {"id": "CHEBI:16494"}},
                    {"preferred_term": "Unresolved source label 608"},
                ],
            }
        ],
    }
    doc = record(parent)
    original = deepcopy(doc)
    parts = {
        (e["subject"], e["object"]) for e in kgx.transform(doc) if e["predicate"] == kgx.HAS_PART
    }
    reachable = {doc["id"]}
    for _ in range(len(parts)):
        reachable |= {b for a, b in parts if a in reachable}
    assert {"CultureMech:900003", "CultureMech:900004", "CHEBI:32312", "CHEBI:16494"} <= reachable
    assert "CHEBI:63005" not in reachable
    assert not any(a in {"CultureMech:900003", "CultureMech:900004"} for a, _ in parts)
    assert {a for a, _ in parts} <= {n["id"] for n in kgx.nodes(doc)}
    assert any("Unresolved source label 608" in n["name"] for n in kgx.nodes(doc))
    assert not any("Unresolved source label 608" in obj for _, obj in parts)
    assert doc == original

    # Another medium that cites the same record must not inherit either addition.
    clean = record({**parent, "composition": parent["composition"][:1], "solutions": []})
    assert [
        (e["subject"], e["object"]) for e in kgx.transform(clean) if e["predicate"] == kgx.HAS_PART
    ] == [(clean["id"], "CultureMech:900003")]
