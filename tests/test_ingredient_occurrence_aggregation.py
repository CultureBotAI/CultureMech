"""Contract tests for lossless ingredient occurrence aggregation (#337).

The mapped and unmapped summaries are projections of one occurrence table.  The
table is the load-bearing artifact: it retains the stable recipe id and component
coordinate for every direct ingredient, while MIM decides whether the row belongs
to the mapped or unmapped projection.

These tests deliberately use tiny temporary corpora.  They exercise both recipe
shapes without paying for another parse of the normalized production corpus (the
shared corpus fixture already makes that parse once for the corpus test tier).
"""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from dataclasses import asdict, is_dataclass
from pathlib import Path
from shutil import copyfile
from typing import Any

import pytest
import yaml
from linkml.validator import Validator
from linkml.validator.plugins import JsonschemaValidationPlugin
from linkml.validator.report import Severity

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))


def _load_script(name: str):
    path = REPO_ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def occurrence_module():
    return _load_script("ingredient_occurrences")


@pytest.fixture(scope="module")
def cli_module():
    return _load_script("aggregate_ingredients")


@pytest.fixture(scope="module")
def stats_module():
    return _load_script("unmapped_ingredients_stats")


def _write(root: Path, relative: str, document: dict[str, Any] | str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    text = document if isinstance(document, str) else yaml.safe_dump(document, sort_keys=False)
    path.write_text(text, encoding="utf-8")
    return path


def _mapping(value: Any) -> dict[str, Any]:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, dict):
        return value
    return vars(value)


@pytest.mark.parametrize(
    ("name", "coordinate", "source_id", "parent"),
    [
        (
            "ytbc_medium.yaml",
            ("CultureMech:000812", "ingredients", 12),
            "CHEBI:86477",
            "CHEBI:86477",
        ),
        (
            "virgibacillus_merv_medium.yaml",
            ("CultureMech:002283", "solutions/0/composition", 1),
            "CHEBI:53258",
            "CHEBI:53258",
        ),
        (
            "TOGO_M1181_Virgibacillus_Merv_Medium.yaml",
            ("CultureMech:007707", "ingredients", 5),
            "CHEBI:53258",
            "CHEBI:53258",
        ),
        (
            "TOGO_M1182_Virgibacillus_Merv_Medium.yaml",
            ("CultureMech:007708", "ingredients", 5),
            "CHEBI:53258",
            "CHEBI:53258",
        ),
        (
            "mediadive_2723_Trace_element_solution.yaml",
            ("CultureMech:012034", "composition", 2),
            "mediadive.compound:1201",
            "CHEBI:86477",
        ),
        (
            "mediadive_5193_Main_sol_J1105.yaml",
            ("CultureMech:014104", "composition", 1),
            "mediadive.compound:1997",
            "CHEBI:53258",
        ),
    ],
    ids=["sulfite", "citrate-stock", "citrate-a", "citrate-b", "sulfite-source", "citrate-source"],
)
def test_hydrate_parent_hold_keeps_original_source(
    occurrence_module, tmp_path, name, coordinate, source_id, parent
):
    source = REPO_ROOT / "data/normalized_yaml/bacterial" / name
    record = yaml.safe_load(source.read_text())
    target = _write(tmp_path, "bacterial/" + name, record)
    scan = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not scan.errors
    [held] = [row for row in scan.occurrences if row.key == coordinate]
    assert held.resolved_identifier == ""
    assert held.resolution_source == "source_conflict"
    assert held.local_identifier == parent and parent in held.grounding_reason
    assert json.loads(held.ingredient_json)["term"]["id"] == source_id
    assert all(
        row.resolution_source != "source_conflict"
        for row in scan.occurrences
        if row.key != coordinate
    )
    # Retiring, moving, or changing a descriptor needs fresh review.
    container = record
    for part in coordinate[1].split("/"):
        container = container[int(part)] if isinstance(container, list) else container[part]
    container.pop(coordinate[2])
    target.write_text(yaml.safe_dump(record, sort_keys=False))
    drift = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not drift.occurrences
    assert any(error.category == "held_source_changed" for error in drift.errors)


def _rows(result: Any) -> list[dict[str, Any]]:
    return [_mapping(row) for row in result.occurrences]


def test_jcm1503_source_conflict_stays_unresolved_with_either_lookup(occurrence_module, tmp_path):
    from dataclasses import replace

    from culturemech.ingredients.mim_label_index import ResolutionSource, resolve_ingredient

    corpus = REPO_ROOT / "data/normalized_yaml/bacterial"
    target = tmp_path / "bacterial"
    target.mkdir()
    for name in ("JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml", "NBRC_904.yaml"):
        copyfile(corpus / name, target / name)
    coordinates = ("CultureMech:015920", "solutions/1/composition", 0)
    control = ("CultureMech:007503", "solutions/0/composition", 2)
    source_recipe = yaml.safe_load(
        (target / "JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml").read_text()
    )
    source = source_recipe["solutions"][1]["composition"][0]

    def label_match(descriptor):
        decision = resolve_ingredient(descriptor)
        if descriptor.get("preferred_term") == "MnSO4·xH2O":
            return replace(
                decision, identifier="cas:15244-36-7", resolution_source=ResolutionSource.MIM_EXACT
            )
        return decision

    for resolver in (resolve_ingredient, label_match):
        result = occurrence_module.scan_ingredient_occurrences(tmp_path, resolver)
        assert result.errors == ()
        rows = {row.key: row for row in result.occurrences}
        held = rows[coordinates]
        assert held.resolved_identifier == ""
        assert held.resolution_source == "source_conflict"
        assert "MIM #1241" in held.grounding_reason
        assert held.local_identifier == "CHEBI:86360"
        assert json.loads(held.ingredient_json) == source
        assert (held.concentration_value, held.concentration_unit) == ("33.8", "MG_PER_L")
        other = rows[control]
        assert other.preferred_term == held.preferred_term
        assert other.resolved_identifier == (
            resolver(json.loads(other.ingredient_json)).identifier or ""
        )
        assert (
            rows[("CultureMech:015920", "solutions/1/composition", 1)].resolved_identifier
            == "CHEBI:33118"
        )

    source["preferred_term"] = "MgCl2·6H2O"
    _write(tmp_path, "bacterial/JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml", source_recipe)
    changed = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert any("held ingredient descriptor changed" in error.message for error in changed.errors)
    assert coordinates not in {row.key for row in changed.occurrences}


def test_jcm1503_relocation_preserves_prior_cli_outputs(cli_module, tmp_path):
    source_dir = REPO_ROOT / "data/normalized_yaml/bacterial"
    corpus = tmp_path / "input"
    category = corpus / "bacterial"
    category.mkdir(parents=True)
    copyfile(source_dir / "NBRC_904.yaml", category / "NBRC_904.yaml")
    outputs = _output_args(tmp_path, "output")
    args = ["--input-dir", str(corpus)]
    for name, path in outputs.items():
        args.extend(["--" + name.replace("_", "-"), str(path)])
    assert cli_module.main(args) == 0
    output_dir = outputs["occurrences_output"].parent
    products = {p: p.read_bytes() for p in output_dir.iterdir() if p != outputs["errors_output"]}
    assert products[outputs["occurrences_output"]]

    filename = "JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml"
    recipe = yaml.safe_load((source_dir / filename).read_text())
    removed = recipe["solutions"][1].pop("composition")
    recipe["solutions"][0]["composition"].extend(removed)
    _write(category, filename, recipe)
    assert cli_module.main(args) != 0
    assert "held_source_changed" in outputs["errors_output"].read_text()
    assert {p: p.read_bytes() for p in products} == products


def _coordinate(row: dict[str, Any]) -> tuple[str, str, int]:
    return row["recipe_id"], row["component_field"], int(row["component_index"])


def _ingredient_label(row: dict[str, Any]) -> str:
    return row["preferred_term"]


def _resolved_identifier(row: dict[str, Any]) -> str:
    return row["resolved_identifier"]


def _mapped_entry(output: dict[str, Any], label: str) -> dict[str, Any]:
    return next(row for row in output["mapped_ingredients"] if row["preferred_term"] == label)


def _unmapped_entry(output: dict[str, Any], label: str) -> dict[str, Any]:
    return next(
        row
        for row in output["unmapped_ingredients"]
        if row.get("preferred_term", row.get("parsed_chemical_name", row.get("placeholder_id")))
        == label
    )


def _output_args(root: Path, stem: str) -> dict[str, Path]:
    out = root / stem
    out.mkdir(parents=True, exist_ok=True)
    return {
        "occurrences_output": out / "ingredient_occurrences.tsv",
        "mapped_output": out / "mapped_ingredients.yaml",
        "unmapped_output": out / "unmapped_ingredients.yaml",
        "errors_output": out / "ingredient_occurrence_errors.tsv",
        "list_output": out / "ingredients_list.tsv",
    }


def test_shape_selects_the_root_field_and_inline_stocks_add_their_composition(
    occurrence_module, tmp_path
):
    """Shape, not the semantic ``record_kind``, selects the authoritative root field.

    The curated solution is intentionally MediaRecipe-shaped.  Routing it via
    ``is_solution_record`` would select its absent composition and drop the real
    ingredient.  Conversely, a true SolutionRecipe must ignore its legacy
    ``ingredients`` placeholder.  An inline stock in ``solutions[]`` belongs to
    its recipe alone, so its composition, and that of stocks nested inside it,
    are direct occurrences under a path-shaped ``component_field`` (#604).  A
    nested reference to a standalone solution record is not expanded: that
    record contributes its own composition once (#312).
    """

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/media.yaml",
        {
            "id": "CultureMech:000001",
            "name": "legacy_medium_name",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
            "solutions": [
                {
                    "preferred_term": "Inline stock",
                    "composition": [{"preferred_term": "Proteose peptone no. 2"}],
                    "solutions": [
                        {
                            "preferred_term": "Inner stock",
                            "composition": [{"preferred_term": "Lipoic acid"}],
                        }
                    ],
                },
                {
                    "preferred_term": "Shared stock",
                    "term": {"id": "mediadive.solution:3"},
                    "composition": [{"preferred_term": "Nicotinic acid"}],
                },
                {
                    "preferred_term": "Local reference",
                    "culturemech_term": {"id": "CultureMech:000002"},
                    "composition": [{"preferred_term": "Biotin"}],
                },
            ],
        },
    )
    _write(
        corpus,
        "bacterial/solution_with_placeholder.yaml",
        {
            "id": "CultureMech:000002",
            "preferred_term": "Canonical stock label",
            "term": {"id": "mediadive.solution:2"},
            "composition": [{"preferred_term": "Biotin"}],
            "ingredients": [{"preferred_term": "See source for composition"}],
        },
    )
    _write(
        corpus,
        "bacterial/solution_without_ingredients.yaml",
        {
            "id": "CultureMech:000003",
            "preferred_term": "Stock without stub",
            "term": {"id": "mediadive.solution:3"},
            "composition": [{"preferred_term": "Nicotinic acid"}],
        },
    )
    _write(
        corpus,
        "bacterial/curated_solution_media_shape.yaml",
        {
            "id": "CultureMech:000004",
            "record_kind": "SOLUTION",
            "name": "Curated solution retaining media shape",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "See source for composition"},
                {"preferred_term": "PABA"},
            ],
        },
    )

    result = occurrence_module.scan_ingredient_occurrences(corpus)
    rows = _rows(result)

    assert [(row["recipe_id"], row["component_field"], _ingredient_label(row)) for row in rows] == [
        ("CultureMech:000001", "ingredients", "EDTA"),
        ("CultureMech:000001", "solutions/0/composition", "Proteose peptone no. 2"),
        ("CultureMech:000001", "solutions/0/solutions/0/composition", "Lipoic acid"),
        ("CultureMech:000002", "composition", "Biotin"),
        ("CultureMech:000003", "composition", "Nicotinic acid"),
        ("CultureMech:000004", "ingredients", "PABA"),
    ]
    assert rows[-1]["component_index"] == 1  # keep the source coordinate across a stub
    assert {row["recipe_label"] for row in rows if row["recipe_id"] == "CultureMech:000001"} == {
        "legacy_medium_name"
    }
    assert {row["label_source"] for row in rows if row["recipe_id"] == "CultureMech:000001"} == {
        "legacy_name"
    }
    assert {row["recipe_label"] for row in rows if row["recipe_id"] == "CultureMech:000002"} == {
        "Canonical stock label"
    }
    assert {row["label_source"] for row in rows if row["recipe_id"] == "CultureMech:000002"} == {
        "preferred_term"
    }
    assert not result.errors

    paba = next(
        entry
        for entry in occurrence_module.build_mapped_output(result.occurrences)["mapped_ingredients"]
        if entry["resolved_identifier"] == "CHEBI:30753"
    )
    assert paba["preferred_term"] == "p-Aminobenzoic acid"
    assert paba["mapping_quality"] == "SYNONYM_MATCH"


def _medium_with_references(recipe_id: str) -> dict[str, Any]:
    return {
        "id": recipe_id,
        "name": f"medium_{recipe_id[-1]}",
        "physical_state": "LIQUID",
        "ingredients": [{"preferred_term": "EDTA"}],
        "solutions": [
            {
                "preferred_term": "Shared stock",
                "term": {"id": "mediadive.solution:7"},
                "composition": [{"preferred_term": "Biotin"}],
            },
            {
                "preferred_term": "Stock with no record",
                "term": {"id": "mediadive.solution:999"},
                "composition": [{"preferred_term": "Nicotinic acid"}],
            },
        ],
    }


def test_stock_amount_notes_keep_each_recipe_coordinate_without_counting_again(
    occurrence_module, tmp_path
):
    corpus = tmp_path / "corpus"
    shared = {
        "preferred_term": "Biotin",
        "term": {"id": "mediadive.compound:7"},
        "concentration": {"value": "3", "unit": "G_PER_L"},
    }
    stock = _write(
        corpus,
        "stocks/shared.yaml",
        {
            "id": "CultureMech:000007",
            "preferred_term": "Shared stock",
            "term": {"id": "mediadive.solution:7"},
            "composition": [{"preferred_term": "EDTA"}, shared],
        },
    )
    original = stock.read_bytes()
    expected = []
    for number, value in enumerate(("0.010", "0.020"), 1):
        medium = _medium_with_references(f"CultureMech:{number:06d}")
        local = medium["solutions"][0]["composition"][0]
        amount = {"value": value, "unit": "L", "per_volume": "stock batch"}
        local["concentration"] = amount
        prefix = "/solutions/0"
        if number == 2:
            local.update(preferred_term="Local label", term=shared["term"])
            medium["solutions"] = [
                {
                    "preferred_term": "First medium",
                    "culturemech_term": {"id": "CultureMech:000001"},
                    "solutions": [medium["solutions"][0]],
                }
            ]
            prefix += "/solutions/0"
        path = f"media/{number}.yaml"
        _write(corpus, path, medium)
        expected.append(
            {
                "recipe_id": medium["id"],
                "source_path": path,
                "descriptor_path": f"{prefix}/composition/0",
                "concentration": amount,
            }
        )

    scan = occurrence_module.scan_ingredient_occurrences(corpus)
    assert not scan.errors
    output = tmp_path / "occurrences.tsv"
    occurrence_module.write_occurrences_tsv(output, scan.occurrences)
    with output.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    (row,) = [r for r in rows if r["preferred_term"] == "Biotin"]
    assert (row["recipe_id"], row["component_index"]) == ("CultureMech:000007", "1")
    assert (row["concentration_value"], row["concentration_unit"]) == ("3", "G_PER_L")
    assert json.loads(row["ingredient_json"]) == shared
    assert stock.read_bytes() == original
    assert json.loads(row["local_amounts_json"]) == expected
    assert not any(r["local_amounts_json"] for r in rows if r != row)
    assert all(r["preferred_term"] != "Local label" for r in rows)


def test_a_reference_is_skipped_only_when_its_record_is_in_the_same_scan(
    occurrence_module, tmp_path
):
    """Whether a nested reference counts is decided by the records this scan emits.

    The referenced record may sit at any depth.  A reference to a record outside
    the scanned tree, or to no record at all, is expanded: nothing else in the
    output carries its components.
    """

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/stocks/deeper/shared_stock.yaml",
        {
            "id": "CultureMech:000007",
            "preferred_term": "Shared stock",
            "term": {"id": "mediadive.solution:7"},
            "composition": [{"preferred_term": "Biotin"}],
        },
    )
    _write(corpus, "bacterial/media.yaml", _medium_with_references("CultureMech:000001"))
    _write(corpus, "archaea/media.yaml", _medium_with_references("CultureMech:000002"))

    whole = _rows(occurrence_module.scan_ingredient_occurrences(corpus))
    assert [
        (row["recipe_id"], row["component_field"], _ingredient_label(row)) for row in whole
    ] == [
        ("CultureMech:000001", "ingredients", "EDTA"),
        ("CultureMech:000001", "solutions/1/composition", "Nicotinic acid"),
        ("CultureMech:000002", "ingredients", "EDTA"),
        ("CultureMech:000002", "solutions/1/composition", "Nicotinic acid"),
        ("CultureMech:000007", "composition", "Biotin"),
    ]

    archaea = _rows(occurrence_module.scan_ingredient_occurrences(corpus / "archaea"))
    assert [(row["component_field"], _ingredient_label(row)) for row in archaea] == [
        ("ingredients", "EDTA"),
        ("solutions/0/composition", "Biotin"),
        ("solutions/1/composition", "Nicotinic acid"),
    ]


UNMAPPED_STOCK_REAGENT = "CultureMech test-only nested reagent 604 order"


def test_inline_stocks_sort_in_document_order(occurrence_module, tmp_path):
    """The table and both summaries list ``solutions/2`` before ``solutions/10``."""

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/media.yaml",
        {
            "id": "CultureMech:000001",
            "name": "many_stocks",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
            "solutions": [
                {
                    "preferred_term": f"Stock {index}",
                    "composition": [
                        {"preferred_term": "Biotin"},
                        {"preferred_term": UNMAPPED_STOCK_REAGENT},
                    ],
                }
                for index in range(11)
            ],
        },
    )

    result = occurrence_module.scan_ingredient_occurrences(corpus)
    expected = [f"solutions/{index}/composition" for index in range(11)]

    assert [row.component_field for row in result.occurrences] == ["ingredients"] + [
        field for field in expected for _ in range(2)
    ]
    mapped = _mapped_entry(occurrence_module.build_mapped_output(result.occurrences), "Biotin")
    assert [row["component_field"] for row in mapped["recipe_occurrences"]] == expected
    unmapped = _unmapped_entry(
        occurrence_module.build_unmapped_output(result.occurrences), UNMAPPED_STOCK_REAGENT
    )
    assert [row["component_field"] for row in unmapped["recipe_occurrences"]] == expected


@pytest.mark.parametrize("summary", [True, False])
def test_blank_placeholders_follow_stock_and_component_order(occurrence_module, tmp_path, summary):
    _write(
        tmp_path,
        "medium.yaml",
        {
            "id": "CultureMech:000001",
            "name": "many_stocks",
            "ingredients": [],
            "physical_state": "LIQUID",
            "solutions": [
                {
                    "preferred_term": f"Stock {i}",
                    "composition": [{"preferred_term": ""} for _ in range(11 if i == 2 else 1)],
                }
                for i in range(11)
            ],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not result.errors and len(result.occurrences) == 21
    expected = [
        f"blank:{row.recipe_id}:{row.component_field}:{row.component_index}"
        for row in result.occurrences
    ]
    if summary:
        output = occurrence_module.build_unmapped_output(result.occurrences)
        assert [row["placeholder_id"] for row in output["unmapped_ingredients"]] == expected
    else:
        entries = occurrence_module.build_ingredient_list(result.occurrences)
        assert [row["preferred_term"] for row in entries] == expected


def test_reference_rules_cover_local_links_fallback_and_nested_stocks(occurrence_module, tmp_path):
    """Which nested solutions count as references, and what lies below one.

    A ``culturemech_term`` may name a medium as well as a solution record.  A
    local link naming no scanned record falls back to the ``term.id``; with
    neither, the stock is inline. Keep new components below the reference
    without repeating the components already on the referenced record.
    """

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/shared_stock.yaml",
        {
            "id": "CultureMech:000007",
            "preferred_term": "Shared stock",
            "term": {"id": "mediadive.solution:7"},
            "composition": [{"preferred_term": "Biotin"}],
        },
    )
    _write(
        corpus,
        "bacterial/base_medium.yaml",
        {
            "id": "CultureMech:000008",
            "name": "base_medium",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "PABA"}],
        },
    )
    _write(
        corpus,
        "bacterial/media.yaml",
        {
            "id": "CultureMech:000001",
            "name": "references",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
            "solutions": [
                {
                    "preferred_term": "Base medium",
                    "culturemech_term": {"id": "CultureMech:000008"},
                    "composition": [{"preferred_term": "PABA"}],
                },
                {
                    "preferred_term": "Shared stock",
                    "culturemech_term": {"id": "CultureMech:999999"},
                    "term": {"id": "mediadive.solution:7"},
                    "composition": [{"preferred_term": "Biotin"}],
                },
                {
                    "preferred_term": "Stock with a stale link",
                    "culturemech_term": {"id": "CultureMech:999999"},
                    "composition": [{"preferred_term": "Nicotinic acid"}],
                },
                {
                    "preferred_term": "Shared stock with a nested copy",
                    "term": {"id": "mediadive.solution:7"},
                    "composition": [{"preferred_term": "Biotin"}],
                    "solutions": [
                        {
                            "preferred_term": "Inner stock",
                            "composition": [{"preferred_term": "Only in child"}],
                        }
                    ],
                },
            ],
        },
    )

    rows = _rows(occurrence_module.scan_ingredient_occurrences(corpus))

    assert [
        (row["component_field"], _ingredient_label(row))
        for row in rows
        if row["recipe_id"] == "CultureMech:000001"
    ] == [
        ("ingredients", "EDTA"),
        ("solutions/2/composition", "Nicotinic acid"),
        ("solutions/3/solutions/0/composition", "Only in child"),
    ]


def test_copies_emit_only_differences_from_the_nearest_reference(occurrence_module, tmp_path):
    corpus = tmp_path / "corpus"
    canonical = {"preferred_term": "Shared", "term": {"id": "mediadive.compound:9"}}
    _write(
        corpus,
        "bacterial/z_shared.yaml",
        {
            "id": "CultureMech:000007",
            "name": "Shared",
            "physical_state": "LIQUID",
            "ingredients": [canonical],
            "solutions": [
                {"preferred_term": "Local", "composition": [{"preferred_term": "Extra"}]}
            ],
        },
    )
    _write(
        corpus,
        "bacterial/z_child.yaml",
        {
            "id": "CultureMech:000008",
            "preferred_term": "Child",
            "term": {"id": "mediadive.solution:8"},
            "composition": [{"preferred_term": "Already here"}],
        },
    )
    _write(
        corpus,
        "bacterial/a_medium.yaml",
        {
            "id": "CultureMech:000001",
            "name": "Parent",
            "physical_state": "LIQUID",
            "ingredients": [],
            "solutions": [
                {
                    "preferred_term": "Shared",
                    "culturemech_term": {"id": "CultureMech:000007"},
                    "composition": [
                        {**canonical, "preferred_term": "Alias"},
                        {"preferred_term": "EXTRA"},
                        {"preferred_term": "Only here"},
                    ],
                    "solutions": [
                        {
                            "preferred_term": "Child",
                            "term": {"id": "mediadive.solution:8"},
                            "composition": [
                                {"preferred_term": "already   HERE"},
                                {"preferred_term": "Extra"},
                            ],
                        }
                    ],
                }
            ],
        },
    )
    scan = occurrence_module.scan_ingredient_occurrences(corpus)
    assert not scan.errors
    assert [
        (row.component_field, row.component_index, row.preferred_term, row.concentration_scope)
        for row in scan.occurrences
        if row.recipe_id == "CultureMech:000001"
    ] == [
        ("solutions/0/composition", 2, "Only here", "inline_stock"),
        ("solutions/0/solutions/0/composition", 1, "Extra", "inline_stock"),
    ]


def test_a_nested_composition_that_is_not_a_list_is_an_error(
    occurrence_module, tmp_path, monkeypatch
):
    """The scanner's own guard, behind the closed schema that rejects this first."""

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/media.yaml",
        {
            "id": "CultureMech:000001",
            "name": "malformed_stock",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
            "solutions": [{"preferred_term": "Malformed stock", "composition": "Biotin"}],
        },
    )
    monkeypatch.setattr(occurrence_module, "_schema_errors", lambda instance, source_path: [])

    result = occurrence_module.scan_ingredient_occurrences(corpus)

    assert [(error.category, error.path) for error in result.errors] == [
        ("invalid_component_collection", "/solutions/0/composition")
    ]
    assert [row.component_field for row in result.occurrences] == ["ingredients"]


def test_nested_expansion_matches_the_kgx_walk(occurrence_module, tmp_path, monkeypatch):
    """The scan expands exactly the inline stocks for which KGX mints a node."""

    from culturemech.export import kgx_export

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/shared_stock.yaml",
        {
            "id": "CultureMech:000007",
            "preferred_term": "Shared stock",
            "term": {"id": "mediadive.solution:7"},
            "composition": [{"preferred_term": "Biotin"}],
        },
    )
    medium = {
        "id": "CultureMech:000001",
        "name": "parity",
        "physical_state": "LIQUID",
        "ingredients": [{"preferred_term": "EDTA"}],
        "solutions": [
            {
                "preferred_term": "Inline stock",
                "composition": [{"preferred_term": "Proteose peptone no. 2"}],
                "solutions": [
                    {
                        "preferred_term": "Inner stock",
                        "composition": [{"preferred_term": "Lipoic acid"}],
                    },
                    {
                        "preferred_term": "Shared stock",
                        "term": {"id": "mediadive.solution:7"},
                        "composition": [{"preferred_term": "Biotin"}],
                    },
                ],
            },
            {
                "preferred_term": "Local link",
                "culturemech_term": {"id": "CultureMech:000007"},
                "composition": [{"preferred_term": "Biotin"}],
            },
            {
                "preferred_term": "Stock with no record",
                "term": {"id": "mediadive.solution:999"},
                "composition": [{"preferred_term": "Nicotinic acid"}],
            },
        ],
    }
    _write(corpus, "bacterial/media.yaml", medium)
    monkeypatch.setenv(kgx_export.RECORDS_DIR_ENV, str(corpus))

    def labels(solution: dict[str, Any]) -> list[str]:
        return [row["preferred_term"] for row in solution.get("composition") or []]

    kgx = sorted(
        label
        for _parent, solution, _target, minted in kgx_export._walk_solutions(medium, medium["id"])
        if minted
        for label in labels(solution)
    )
    scanned = sorted(
        row.preferred_term
        for row in occurrence_module.scan_ingredient_occurrences(corpus).occurrences
        if row.recipe_id == medium["id"] and "/" in row.component_field
    )

    assert scanned == kgx == ["Lipoic acid", "Nicotinic acid", "Proteose peptone no. 2"]


def test_solution_record_rule_matches_the_kgx_solution_index():
    """The scan treats a record as a standalone stock exactly when KGX indexes it."""

    from record_kinds import SOLUTION_TERM_PREFIXES

    from culturemech.export.kgx_export import _SOLUTION_TERM_PREFIXES

    assert SOLUTION_TERM_PREFIXES == _SOLUTION_TERM_PREFIXES


def test_recipe_preferred_term_precedes_legacy_media_name(occurrence_module):
    assert occurrence_module._recipe_label(
        {"preferred_term": "Canonical recipe label", "name": "Legacy recipe name"},
        "MediaRecipe",
    ) == ("Canonical recipe label", "preferred_term")


def test_repeated_positions_and_duplicate_names_keep_stable_coordinates(
    occurrence_module, tmp_path
):
    corpus = tmp_path / "corpus"
    for suffix, recipe_id in (("a", "CultureMech:000011"), ("b", "CultureMech:000012")):
        ingredients = [{"preferred_term": "EDTA"}]
        if suffix == "a":
            ingredients.append({"preferred_term": "EDTA"})
        _write(
            corpus,
            f"bacterial/{suffix}.yaml",
            {
                "id": recipe_id,
                "name": "Duplicate display name",
                "physical_state": "LIQUID",
                "ingredients": ingredients,
            },
        )

    rows = _rows(occurrence_module.scan_ingredient_occurrences(corpus))
    assert [_coordinate(row) for row in rows] == [
        ("CultureMech:000011", "ingredients", 0),
        ("CultureMech:000011", "ingredients", 1),
        ("CultureMech:000012", "ingredients", 0),
    ]
    assert len({_coordinate(row) for row in rows}) == len(rows)
    assert {row["recipe_id"] for row in rows} == {
        "CultureMech:000011",
        "CultureMech:000012",
    }
    assert all(not Path(row["source_path"]).is_absolute() for row in rows)


def test_more_than_fifty_occurrences_remain_lossless_and_counts_use_full_rows(
    occurrence_module, tmp_path
):
    corpus = tmp_path / "corpus"
    for index in range(51):
        ingredients = [{"preferred_term": "EDTA"}]
        if index == 0:
            ingredients.append({"preferred_term": "EDTA"})
        _write(
            corpus,
            f"bacterial/{50 - index:03d}.yaml",  # reverse filenames versus ids
            {
                "id": f"CultureMech:{index + 1000:06d}",
                "name": f"Recipe {index:02d}",
                "physical_state": "LIQUID",
                "ingredients": ingredients,
            },
        )

    result = occurrence_module.scan_ingredient_occurrences(corpus)
    rows = _rows(result)
    edta = [row for row in rows if _ingredient_label(row) == "EDTA"]
    assert len(edta) == 52
    assert len({_coordinate(row) for row in edta}) == 52

    mapped = occurrence_module.build_mapped_output(result.occurrences)
    entry = _mapped_entry(mapped, "EDTA")
    assert entry["occurrence_count"] == 52
    assert entry["distinct_recipe_count"] == 51
    assert len(entry["recipe_occurrences"]) == 52

    out = tmp_path / "occurrences.tsv"
    occurrence_module.write_occurrences_tsv(out, result.occurrences)
    with out.open(encoding="utf-8", newline="") as stream:
        written = list(csv.DictReader(stream, delimiter="\t"))
    assert len(written) == 52


def test_real_mim_decisions_partition_rows_and_preserve_source_ids(occurrence_module, tmp_path):
    """The projection follows #260, not the presence of a colon in ``term.id``."""

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/resolver_canary.yaml",
        {
            "id": "CultureMech:000021",
            "name": "Resolver canary",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "EDTA", "term": {"id": "CHEBI:64755"}},
                {"preferred_term": "Beef heart", "term": {"id": "UBERON:0000948"}},
                {"preferred_term": "Calf brains", "term": {"id": "UBERON:0000955"}},
                {
                    "preferred_term": "CultureMech test-only local reagent 337",
                    "term": {"id": "mediadive.compound:337001"},
                    "chebi_term": {"id": "CHEBI:12345"},
                },
                {
                    "preferred_term": "CultureMech test-only source reagent 337",
                    "term": {"id": "mediadive.compound:337002"},
                },
            ],
        },
    )

    result = occurrence_module.scan_ingredient_occurrences(corpus)
    rows = {_ingredient_label(row): row for row in _rows(result)}
    assert _resolved_identifier(rows["EDTA"]) == "CHEBI:4735"
    assert _resolved_identifier(rows["Beef heart"]).startswith("FOODON:")
    assert _resolved_identifier(rows["Calf brains"]) == ""
    assert _resolved_identifier(rows["CultureMech test-only local reagent 337"]) == "CHEBI:12345"
    assert rows["CultureMech test-only local reagent 337"]["source_compound_id"] == (
        "mediadive.compound:337001"
    )
    assert _resolved_identifier(rows["CultureMech test-only source reagent 337"]) == ""
    assert rows["CultureMech test-only source reagent 337"]["source_compound_id"] == (
        "mediadive.compound:337002"
    )

    mapped = occurrence_module.build_mapped_output(result.occurrences)
    unmapped = occurrence_module.build_unmapped_output(result.occurrences)
    mapped_count = sum(row["occurrence_count"] for row in mapped["mapped_ingredients"])
    unmapped_count = sum(row["occurrence_count"] for row in unmapped["unmapped_ingredients"])
    assert mapped_count == 3
    assert unmapped_count == 2
    assert mapped_count + unmapped_count == len(result.occurrences)
    assert _unmapped_entry(unmapped, "Calf brains")["occurrence_count"] == 1


def test_complete_runs_are_byte_identical(cli_module, tmp_path):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/z.yaml",
        {
            "id": "CultureMech:000032",
            "name": "Same count Z",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "Biotin"}],
        },
    )
    _write(
        corpus,
        "bacterial/a.yaml",
        {
            "id": "CultureMech:000031",
            "name": "Same count A",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
        },
    )

    first = _output_args(tmp_path, "first")
    second = _output_args(tmp_path, "second")

    def run(outputs: dict[str, Path]) -> int:
        return cli_module.main(
            [
                "--input-dir",
                str(corpus),
                "--occurrences-output",
                str(outputs["occurrences_output"]),
                "--mapped-output",
                str(outputs["mapped_output"]),
                "--unmapped-output",
                str(outputs["unmapped_output"]),
                "--errors-output",
                str(outputs["errors_output"]),
                "--list-output",
                str(outputs["list_output"]),
            ]
        )

    assert run(first) == 0
    assert run(second) == 0
    for name in first:
        assert first[name].read_bytes() == second[name].read_bytes(), name
        assert first[name].stat().st_mode & 0o777 == 0o644
    assert b"\r\n" not in first["occurrences_output"].read_bytes()


def test_fatal_errors_are_reported_without_replacing_success_artifacts(cli_module, tmp_path):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/good.yaml",
        {
            "id": "CultureMech:000041",
            "name": "Good record",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
        },
    )
    _write(corpus, "bacterial/bad.yaml", "id: [unclosed\n")
    invalid_utf8 = corpus / "bacterial" / "invalid_utf8.yaml"
    invalid_utf8.write_bytes(b"\xff\xfe\x00")
    _write(
        corpus,
        "bacterial/missing_id.yaml",
        {
            "name": "Schema-invalid record",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "Biotin"}],
        },
    )

    outputs = _output_args(tmp_path, "out")
    sentinels = {
        name: f"existing {name}\n".encode()
        for name in ("occurrences_output", "mapped_output", "unmapped_output", "list_output")
    }
    for name, content in sentinels.items():
        outputs[name].write_bytes(content)

    rc = cli_module.main(
        [
            "--input-dir",
            str(corpus),
            "--occurrences-output",
            str(outputs["occurrences_output"]),
            "--mapped-output",
            str(outputs["mapped_output"]),
            "--unmapped-output",
            str(outputs["unmapped_output"]),
            "--errors-output",
            str(outputs["errors_output"]),
            "--list-output",
            str(outputs["list_output"]),
        ]
    )
    assert rc != 0
    for name, content in sentinels.items():
        assert outputs[name].read_bytes() == content, f"fatal run replaced {name}"

    with outputs["errors_output"].open(encoding="utf-8", newline="") as stream:
        errors = list(csv.DictReader(stream, delimiter="\t"))
    assert errors
    parse_error = next(row for row in errors if row["category"] == "yaml_parse_error")
    assert parse_error["file"].endswith("bacterial/bad.yaml")
    assert parse_error["message"]
    decode_error = next(row for row in errors if row["category"] == "input_decode_error")
    assert decode_error["file"].endswith("bacterial/invalid_utf8.yaml")
    schema_error = next(row for row in errors if row["category"] == "missing_required")
    assert schema_error["file"].endswith("bacterial/missing_id.yaml")


def test_blank_labels_are_preserved_as_separate_occurrences(occurrence_module, tmp_path):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/blanks.yaml",
        {
            "id": "CultureMech:000051",
            "name": "Blank label canary",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "", "notes": "first blank"},
                {"preferred_term": "", "notes": "second blank"},
            ],
        },
    )

    result = occurrence_module.scan_ingredient_occurrences(corpus)
    blank_rows = [row for row in _rows(result) if _ingredient_label(row) == ""]
    assert len(blank_rows) == 2
    assert {_coordinate(row) for row in blank_rows} == {
        ("CultureMech:000051", "ingredients", 0),
        ("CultureMech:000051", "ingredients", 1),
    }
    assert all(_resolved_identifier(row) == "" for row in blank_rows)

    unmapped = occurrence_module.build_unmapped_output(result.occurrences)
    blank_entries = [row for row in unmapped["unmapped_ingredients"] if row["preferred_term"] == ""]
    assert len(blank_entries) == 2
    assert [row["occurrence_count"] for row in blank_entries] == [1, 1]
    assert {
        (
            row["recipe_occurrences"][0]["recipe_id"],
            row["recipe_occurrences"][0]["component_field"],
            row["recipe_occurrences"][0]["component_index"],
        )
        for row in blank_entries
    } == {
        ("CultureMech:000051", "ingredients", 0),
        ("CultureMech:000051", "ingredients", 1),
    }


def test_unmapped_stats_consumes_recipe_level_summary(stats_module, tmp_path, capsys):
    report = {
        "total_unmapped_count": 1,
        "total_instances": 2,
        "recipe_count": 2,
        "unmapped_ingredients": [
            {
                "preferred_term": "Unknown reagent",
                "placeholder_id": "Unknown reagent",
                "raw_ingredient_text": [],
                "parsed_chemical_name": "Unknown reagent",
                "occurrence_count": 2,
            }
        ],
        "summary_by_category": [
            {
                "category": "BACTERIAL",
                "recipes_with_unmapped": 2,
                "total_unmapped_instances": 2,
                "unique_unmapped_count": 1,
            }
        ],
    }
    report_path = tmp_path / "unmapped_ingredients.yaml"
    report_path.write_text(yaml.safe_dump(report, sort_keys=False), encoding="utf-8")

    assert stats_module.main(["--input", str(report_path), "--top", "1"]) == 0
    output = capsys.readouterr().out
    assert "Total direct occurrences: 2" in output
    assert "Recipes with unresolved ingredients: 2" in output
    assert "2 occurrences across 2 recipes" in output


def test_empty_input_is_a_machine_readable_failure(occurrence_module, tmp_path):
    result = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not result.occurrences
    assert [error.category for error in result.errors] == ["no_input_files"]


def test_multi_output_replace_failure_rolls_back_and_preserves_modes(
    occurrence_module, tmp_path, monkeypatch
):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000061",
            "name": "Rollback canary",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(corpus)
    mapped = occurrence_module.build_mapped_output(result.occurrences)
    occurrences_path = tmp_path / "ingredient_occurrences.tsv"
    mapped_path = tmp_path / "mapped_ingredients.yaml"
    occurrences_path.write_text("old occurrences\n", encoding="utf-8")
    mapped_path.write_text("old mapped\n", encoding="utf-8")
    occurrences_path.chmod(0o640)
    mapped_path.chmod(0o640)

    real_replace = occurrence_module.os.replace
    replace_count = 0

    def fail_second_replace(source, destination):
        nonlocal replace_count
        replace_count += 1
        if replace_count == 2:
            raise OSError("synthetic second replacement failure")
        return real_replace(source, destination)

    monkeypatch.setattr(occurrence_module.os, "replace", fail_second_replace)
    with pytest.raises(OSError, match="synthetic second replacement failure"):
        occurrence_module.write_occurrences_and_yaml(
            occurrences_path,
            result.occurrences,
            mapped_path,
            mapped,
        )

    assert occurrences_path.read_text(encoding="utf-8") == "old occurrences\n"
    assert mapped_path.read_text(encoding="utf-8") == "old mapped\n"
    assert occurrences_path.stat().st_mode & 0o777 == 0o640
    assert mapped_path.stat().st_mode & 0o777 == 0o640


@pytest.mark.parametrize(
    "kind, label", [("mapped", "EDTA"), ("unmapped", "Synthetic unmapped ingredient 616")]
)
def test_closed_summary_accepts_withheld_and_ordinary_concentrations(
    occurrence_module, tmp_path, kind, label
):
    _write(
        tmp_path,
        "stock.yaml",
        {
            "id": "CultureMech:000002",
            "preferred_term": "Stock",
            "term": {"id": "mediadive.solution:2"},
            "composition": [
                {"preferred_term": label, "concentration": {"value": value, "unit": "PERCENT_V_V"}}
                for value in ("101", "100")
            ],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not result.errors
    output = getattr(occurrence_module, f"build_{kind}_output")(result.occurrences)
    (ingredient,) = output[f"{kind}_ingredients"]
    withheld, ordinary = ingredient["concentration_info"]
    assert withheld == {
        "scope": "stock",
        "value": "",
        "unit": "",
        "notes": "",
        "status": "withheld",
        "source_locator": "stock.yaml#/composition/0/concentration",
    }
    assert ordinary == {"scope": "stock", "value": "100", "unit": "PERCENT_V_V", "notes": ""}
    validator = Validator(
        schema=str(REPO_ROOT / f"src/culturemech/schema/{kind}_ingredients_schema.yaml"),
        validation_plugins=[JsonschemaValidationPlugin(closed=True)],
    )
    target = f"{kind.capitalize()}IngredientsCollection"
    report = validator.validate(output, target_class=target)
    assert not [issue for issue in report.results if issue.severity == Severity.ERROR]
    withheld["status"] = "unverified"
    report = validator.validate(output, target_class=target)
    assert any(issue.severity == Severity.ERROR for issue in report.results)


def test_summary_concentrations_deduplicate_only_within_scope(occurrence_module, tmp_path):
    amounts = [
        {
            "preferred_term": label,
            "concentration": {"value": "5", "unit": "G_PER_L"},
            "notes": "same note",
        }
        for label in ("EDTA", "Synthetic unmapped ingredient 616")
    ]
    medium = {
        "id": "CultureMech:000001",
        "name": "Example",
        "physical_state": "LIQUID",
        "ingredients": amounts,
        "solutions": [
            {
                "preferred_term": "Inline",
                "composition": amounts,
                "solutions": [{"preferred_term": "Nested", "composition": amounts}],
            }
        ],
    }
    _write(tmp_path, "medium.yaml", medium)
    _write(
        tmp_path,
        "stock.yaml",
        {
            "id": "CultureMech:000002",
            "preferred_term": "Stock",
            "term": {"id": "mediadive.solution:2"},
            "composition": amounts,
        },
    )
    # A curated stock can have the same root fields as a medium.
    _write(
        tmp_path,
        "curated.yaml",
        {**medium, "id": "CultureMech:000003", "record_kind": "SOLUTION", "solutions": []},
    )
    result = occurrence_module.scan_ingredient_occurrences(tmp_path)
    assert not result.errors
    for kind in ("mapped", "unmapped"):
        builder = getattr(occurrence_module, f"build_{kind}_output")
        output = builder(result.occurrences)
        (ingredient,) = output[f"{kind}_ingredients"]
        assert ingredient["occurrence_count"] == 5
        expected = [
            {"scope": scope, "value": "5", "unit": "G_PER_L", "notes": "same note"}
            for scope in ("inline_stock", "medium", "stock")
        ]
        assert ingredient["concentration_info"] == expected
        curated = builder([row for row in result.occurrences if row.recipe_id.endswith("000003")])
        assert curated[f"{kind}_ingredients"][0]["concentration_info"] == [expected[-1]]
        validator = Validator(
            schema=str(REPO_ROOT / f"src/culturemech/schema/{kind}_ingredients_schema.yaml"),
            validation_plugins=[JsonschemaValidationPlugin(closed=True)],
        )
        target = f"{kind.capitalize()}IngredientsCollection"
        report = validator.validate(output, target_class=target)
        assert not [issue for issue in report.results if issue.severity == Severity.ERROR]
        del ingredient["concentration_info"][0]["scope"]
        report = validator.validate(output, target_class=target)
        assert any(issue.severity == Severity.ERROR for issue in report.results)


def test_imported_category_outputs_validate_against_closed_summary_schemas(
    occurrence_module, tmp_path
):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "imported/one.yaml",
        {
            "id": "CultureMech:000071",
            "name": "Imported category canary",
            "category": "imported",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "EDTA"},
                {
                    "preferred_term": "CultureMech test-only source reagent 337 schema",
                    "term": {"id": "mediadive.compound:337071"},
                },
            ],
            "solutions": [
                {
                    "preferred_term": "Inline stock",
                    "composition": [
                        {"preferred_term": "EDTA"},
                        {"preferred_term": "CultureMech test-only nested reagent 604 schema"},
                    ],
                    "solutions": [
                        {
                            "preferred_term": "Inner stock",
                            "composition": [{"preferred_term": "EDTA"}],
                        }
                    ],
                }
            ],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(corpus)
    assert not result.errors
    nested = {"solutions/0/composition", "solutions/0/solutions/0/composition"}
    assert nested <= {row.component_field for row in result.occurrences}
    jobs = [
        (
            occurrence_module.build_mapped_output(result.occurrences),
            REPO_ROOT / "src/culturemech/schema/mapped_ingredients_schema.yaml",
            "MappedIngredientsCollection",
        ),
        (
            occurrence_module.build_unmapped_output(result.occurrences),
            REPO_ROOT / "src/culturemech/schema/unmapped_ingredients_schema.yaml",
            "UnmappedIngredientsCollection",
        ),
    ]
    for index, (output, schema, target_class) in enumerate(jobs):
        path = tmp_path / f"summary-{index}.yaml"
        occurrence_module.write_yaml_output(path, output)
        published = yaml.safe_load(path.read_text(encoding="utf-8"))
        validator = Validator(
            schema=str(schema),
            validation_plugins=[JsonschemaValidationPlugin(closed=True)],
        )
        report = validator.validate(published, target_class=target_class)
        assert not [result for result in report.results if result.severity == Severity.ERROR]
        entries = next(value for key, value in published.items() if key.endswith("_ingredients"))
        fields = {
            occurrence["component_field"]
            for entry in entries
            for occurrence in entry.get("recipe_occurrences") or []
        }
        assert any(field.startswith("solutions/") for field in fields), target_class
        entries[0]["recipe_occurrences"][0]["component_field"] += "\n"
        report = validator.validate(published, target_class=target_class)
        assert any(issue.severity == Severity.ERROR for issue in report.results), target_class


def test_output_paths_must_be_distinct_before_publication(occurrence_module, tmp_path):
    shared = tmp_path / "shared.tsv"
    with pytest.raises(ValueError, match="output paths must be distinct"):
        occurrence_module.run_aggregation(
            input_dir=tmp_path,
            occurrences_output=shared,
            mapped_output=shared,
            unmapped_output=tmp_path / "unmapped.yaml",
            errors_output=tmp_path / "errors.tsv",
        )
    assert not shared.exists()


def _read_list(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def test_ingredient_list_reconciles_with_mapped_and_unmapped_views(occurrence_module, tmp_path):
    """One list row per view group; counts reconcile with the uncapped table."""

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000051",
            "name": "List one",
            "category": "bacterial",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "EDTA"},
                {"preferred_term": "EDTA"},
                {"preferred_term": "Calf brains"},
                {"preferred_term": ""},
            ],
        },
    )
    _write(
        corpus,
        "algae/two.yaml",
        {
            "id": "CultureMech:000052",
            "name": "List two",
            "category": "algae",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}, {"preferred_term": "Calf brains"}],
        },
    )

    outputs = _output_args(tmp_path, "out")
    assert occurrence_module.run_aggregation(input_dir=corpus, **outputs) == 0
    rows = _read_list(outputs["list_output"])
    mapped = yaml.safe_load(outputs["mapped_output"].read_text(encoding="utf-8"))
    unmapped = yaml.safe_load(outputs["unmapped_output"].read_text(encoding="utf-8"))

    with outputs["occurrences_output"].open(encoding="utf-8", newline="") as stream:
        occurrence_rows = list(csv.DictReader(stream, delimiter="\t"))

    assert list(rows[0]) == list(occurrence_module.INGREDIENT_LIST_FIELDS)
    assert len(rows) == mapped["total_mapped_count"] + unmapped["total_unmapped_count"]
    assert sum(int(row["occurrence_count"]) for row in rows) == len(occurrence_rows)
    # Same groups as the views, not merely the same number of groups.
    assert sorted(
        (row["resolved_identifier"], int(row["occurrence_count"]))
        for row in rows
        if row["mapping_status"] == "MAPPED"
    ) == sorted(
        (entry["resolved_identifier"], entry["occurrence_count"])
        for entry in mapped["mapped_ingredients"]
    )
    assert sorted(
        (row["preferred_term"], int(row["occurrence_count"]))
        for row in rows
        if row["mapping_status"] != "MAPPED"
    ) == sorted(
        (entry["placeholder_id"], entry["occurrence_count"])
        for entry in unmapped["unmapped_ingredients"]
    )

    edta = next(row for row in rows if row["resolved_identifier"] == "CHEBI:4735")
    assert edta["mapping_status"] == "MAPPED"
    assert edta["identifier_prefix"] == "CHEBI"
    assert (edta["occurrence_count"], edta["distinct_recipe_count"]) == ("3", "2")
    assert edta["recipe_categories"] == "ALGAE | BACTERIAL"
    assert rows[0]["resolved_identifier"] == "CHEBI:4735"

    calf = next(row for row in rows if row["preferred_term"] == "Calf brains")
    assert calf["resolved_identifier"] == ""
    assert calf["mapping_status"] == "UNMAPPED"

    blank = next(row for row in rows if row["preferred_term"].startswith("blank:"))
    assert blank["preferred_term"] == "blank:CultureMech:000051:ingredients:3"
    assert blank["label_variant_count"] == "0"


def test_ingredient_list_ignores_min_occurrences(occurrence_module, tmp_path):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000061",
            "name": "Singletons",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}, {"preferred_term": "Calf brains"}],
        },
    )
    outputs = _output_args(tmp_path, "out")
    assert occurrence_module.run_aggregation(input_dir=corpus, min_occurrences=2, **outputs) == 0
    mapped = yaml.safe_load(outputs["mapped_output"].read_text(encoding="utf-8"))
    assert mapped["total_mapped_count"] == 0
    assert len(_read_list(outputs["list_output"])) == 2


def test_list_output_must_be_distinct(occurrence_module, tmp_path):
    outputs = _output_args(tmp_path, "out")
    outputs["list_output"] = outputs["occurrences_output"]
    with pytest.raises(ValueError, match="output paths must be distinct"):
        occurrence_module.run_aggregation(input_dir=tmp_path, **outputs)


def test_ingredient_list_marks_ambiguous_and_whitespace_labels(occurrence_module, tmp_path):
    # Resolve through a fixed index: which real labels are ambiguous changes with
    # every MIM pin bump ("Sea Salt" stopped being one at 6643131b).
    from culturemech.ingredients.mim_label_index import MIMLabelIndex

    index = MIMLabelIndex.from_csv_text(
        "label,match_type,identifier,preferred_term,ontology_id,mapping_status,ambiguity\n"
        "Sea Salt,ontology_label,MICRO:0001647,Artificial Sea Salt,MICRO:0001647,MAPPED,"
        "unresolved:no_chemistry\n"
        "Sea Salt,ontology_label,NCIT:C75874,Sea salts,NCIT:C75874,MAPPED,"
        "unresolved:no_chemistry\n"
    )
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000071",
            "name": "Ambiguous and blank",
            "physical_state": "LIQUID",
            "ingredients": [
                {"preferred_term": "Sea Salt"},
                {"preferred_term": "   "},
                {"preferred_term": "   "},
            ],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(corpus, resolver=index.resolve)
    assert not result.errors
    rows = occurrence_module.build_ingredient_list(result.occurrences)

    sea_salt = next(row for row in rows if row["preferred_term"] == "Sea Salt")
    assert sea_salt["mapping_status"] == "AMBIGUOUS"
    assert sea_salt["resolved_identifier"] == ""

    blanks = sorted(
        row["preferred_term"]
        for row in rows
        if row["label_variant_count"] == 1 and row["label_variants"] == "   "
    )
    assert blanks == [
        "blank:CultureMech:000071:ingredients:1",
        "blank:CultureMech:000071:ingredients:2",
    ]
    unmapped = occurrence_module.build_unmapped_output(result.occurrences)
    assert (
        sorted(
            entry["placeholder_id"]
            for entry in unmapped["unmapped_ingredients"]
            if entry["placeholder_id"].startswith("blank:")
        )
        == blanks
    )


def test_list_output_is_optional_for_library_callers(occurrence_module, tmp_path):
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000081",
            "name": "No list",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
        },
    )
    outputs = _output_args(tmp_path, "out")
    list_path = outputs.pop("list_output")
    assert occurrence_module.run_aggregation(input_dir=corpus, **outputs) == 0
    assert outputs["occurrences_output"].exists()
    assert not list_path.exists()


def _scanned_rows(occurrence_module, tmp_path, labels: list[str]) -> list[Any]:
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/terms.yaml",
        {
            "id": "CultureMech:000091",
            "name": "Canonical terms",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": label} for label in labels],
        },
    )
    result = occurrence_module.scan_ingredient_occurrences(corpus)
    assert not result.errors
    return list(result.occurrences)


def test_canonical_term_ignores_fallback_mim_terms(occurrence_module, tmp_path):
    """#509: a fallback row's MIM term must not rename a trusted identity."""

    from dataclasses import replace

    rows = _scanned_rows(occurrence_module, tmp_path, ["CaCl2 x 2 H2O", "CaCl2 x 2 H2O"])
    assert {row.resolution_source for row in rows} == {"mim_exact"}
    identifier = rows[0].resolved_identifier
    fallback = replace(
        rows[0],
        component_index=99,
        preferred_term="CaCl2",
        resolution_source="ambiguous_local_fallback",
        mim_preferred_term="CaCl2",
    )
    group = [*rows, fallback]

    assert occurrence_module._canonical_term(group) == "CaCl2 x 2 H2O"
    mapped = occurrence_module.build_mapped_output(group)
    entry = next(e for e in mapped["mapped_ingredients"] if e["resolved_identifier"] == identifier)
    assert entry["preferred_term"] == entry["ontology_label"] == "CaCl2 x 2 H2O"
    assert entry["synonyms"] == ["CaCl2"]
    listed = occurrence_module.build_ingredient_list(group)
    assert listed[0]["preferred_term"] == "CaCl2 x 2 H2O"


@pytest.mark.parametrize(
    "wrapper", ["aggregate_mapped_ingredients", "aggregate_unmapped_ingredients"]
)
def test_standalone_wrappers_refresh_ingredient_list(occurrence_module, tmp_path, wrapper):
    """#512: rewriting the occurrence table also rewrites the list derived from it."""

    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000101",
            "name": "Wrapper",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}, {"preferred_term": "Calf brains"}],
        },
    )
    reference = _output_args(tmp_path, "reference")
    assert occurrence_module.run_aggregation(input_dir=corpus, **reference) == 0

    out = tmp_path / "wrapper"
    out.mkdir()
    list_path = out / "ingredients_list.tsv"
    list_path.write_text("stale\n", encoding="utf-8")
    rc = _load_script(wrapper).main(
        [
            "--input-dir",
            str(corpus),
            "--output",
            str(out / "view.yaml"),
            "--occurrences-output",
            str(out / "occurrences.tsv"),
            "--errors-output",
            str(out / "errors.tsv"),
            "--list-output",
            str(list_path),
        ]
    )
    assert rc == 0
    assert list_path.read_bytes() == reference["list_output"].read_bytes()
    assert (out / "occurrences.tsv").read_bytes() == reference["occurrences_output"].read_bytes()


def test_canonical_term_prefers_dominant_trusted_term_and_breaks_ties_by_code_point(
    occurrence_module, tmp_path
):
    """#509/#533: frequency, not alphabetical order, picks the name."""

    from dataclasses import replace

    rows = _scanned_rows(occurrence_module, tmp_path, ["CaCl2 x 2 H2O"] * 3)
    minority = replace(rows[0], component_index=99, mim_preferred_term="A minority term")
    assert occurrence_module._canonical_term([*rows, minority]) == "CaCl2 x 2 H2O"

    # The old rule took the alphabetically first term from any row, including the
    # fallback row's "A fallback term"; the new rule ignores it and breaks the 1:1
    # tie between trusted terms by code point (uppercase before lowercase).
    fallback = replace(
        rows[0],
        component_index=97,
        resolution_source="ambiguous_local_fallback",
        mim_preferred_term="A fallback term",
    )
    upper = replace(rows[0], component_index=98, mim_preferred_term="Z upper")
    lower = replace(rows[0], component_index=96, mim_preferred_term="b lower")
    assert occurrence_module._canonical_term([fallback, lower, upper]) == "Z upper"


def test_canonical_term_prefers_mim_mapped_over_rejected_terms(occurrence_module, tmp_path):
    """#529: an accepted hydrate term beats a more frequent REJECTED generic term."""

    from dataclasses import replace

    base = _scanned_rows(occurrence_module, tmp_path, ["CaCl2 x 2 H2O"])[0]
    assert base.mim_mapping_status == "MAPPED"
    rejected = [
        replace(
            base,
            component_index=index,
            mim_preferred_term="Calcium chloride",
            mim_mapping_status="REJECTED",
        )
        for index in range(1, 4)
    ]
    assert occurrence_module._canonical_term([base, *rejected]) == "CaCl2 x 2 H2O"
    # REJECTED trusted terms still outrank source labels when nothing is MAPPED.
    assert occurrence_module._canonical_term(rejected) == "Calcium chloride"


def test_canonical_term_counts_mim_normalized_as_trusted(occurrence_module, tmp_path):
    from dataclasses import replace

    base = _scanned_rows(occurrence_module, tmp_path, ["CaCl2 x 2 H2O"])[0]
    normalized = [
        replace(base, component_index=index, resolution_source="mim_normalized")
        for index in range(2)
    ]
    fallback = replace(
        base,
        component_index=5,
        preferred_term="Other label",
        resolution_source="ambiguous_local_fallback",
        mim_preferred_term="Other label",
    )
    assert occurrence_module._canonical_term([*normalized, fallback]) == "CaCl2 x 2 H2O"


def test_canonical_term_falls_back_to_dominant_source_label(occurrence_module, tmp_path):
    """Without directly resolved rows, fallback MIM terms are ignored (#534)."""

    from dataclasses import replace

    base = _scanned_rows(occurrence_module, tmp_path, ["CaCl2 x 2 H2O"])[0]
    rows = [
        replace(
            base,
            component_index=index,
            preferred_term=label,
            resolution_source="ambiguous_local_fallback",
            mim_preferred_term="A different identity's term",
        )
        for index, label in enumerate(["b label", "b label", "a label"])
    ]
    assert occurrence_module._canonical_term(rows) == "b label"
    no_labels = [replace(row, preferred_term="") for row in rows]
    assert occurrence_module._canonical_term(no_labels) == base.resolved_identifier


def _wrapper_corpus(tmp_path: Path) -> Path:
    corpus = tmp_path / "corpus"
    _write(
        corpus,
        "bacterial/one.yaml",
        {
            "id": "CultureMech:000111",
            "name": "Wrapper defaults",
            "physical_state": "LIQUID",
            "ingredients": [{"preferred_term": "EDTA"}],
        },
    )
    return corpus


@pytest.mark.parametrize(
    "script",
    ["aggregate_ingredients", "aggregate_mapped_ingredients", "aggregate_unmapped_ingredients"],
)
def test_default_list_output_sits_beside_occurrence_table(tmp_path, script, monkeypatch):
    """#532: without --list-output, the list follows --occurrences-output."""

    corpus = _wrapper_corpus(tmp_path)
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "custom"
    out.mkdir()
    view_args = (
        ["--mapped-output", str(out / "m.yaml"), "--unmapped-output", str(out / "u.yaml")]
        if script == "aggregate_ingredients"
        else ["--output", str(out / "view.yaml")]
    )
    rc = _load_script(script).main(
        [
            "--input-dir",
            str(corpus),
            *view_args,
            "--occurrences-output",
            str(out / "occurrences.tsv"),
            "--errors-output",
            str(out / "errors.tsv"),
        ]
    )
    assert rc == 0
    assert (out / "ingredients_list.tsv").exists()
    assert not (tmp_path / "output").exists()


@pytest.mark.parametrize(
    "wrapper", ["aggregate_mapped_ingredients", "aggregate_unmapped_ingredients"]
)
def test_wrapper_input_errors_leave_list_untouched(tmp_path, wrapper):
    corpus = _wrapper_corpus(tmp_path)
    _write(corpus, "bacterial/bad.yaml", "id: [unclosed\n")
    out = tmp_path / "out"
    out.mkdir()
    list_path = out / "ingredients_list.tsv"
    list_path.write_text("existing\n", encoding="utf-8")
    rc = _load_script(wrapper).main(
        [
            "--input-dir",
            str(corpus),
            "--output",
            str(out / "view.yaml"),
            "--occurrences-output",
            str(out / "occurrences.tsv"),
            "--errors-output",
            str(out / "errors.tsv"),
            "--list-output",
            str(list_path),
        ]
    )
    assert rc != 0
    assert list_path.read_text(encoding="utf-8") == "existing\n"


@pytest.mark.parametrize(
    "wrapper", ["aggregate_mapped_ingredients", "aggregate_unmapped_ingredients"]
)
def test_wrapper_rejects_aliased_list_output(tmp_path, wrapper):
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(ValueError, match="output paths must be distinct"):
        _load_script(wrapper).main(
            [
                "--input-dir",
                str(_wrapper_corpus(tmp_path)),
                "--output",
                str(out / "view.yaml"),
                "--occurrences-output",
                str(out / "occurrences.tsv"),
                "--errors-output",
                str(out / "errors.tsv"),
                "--list-output",
                str(out / "occurrences.tsv"),
            ]
        )
