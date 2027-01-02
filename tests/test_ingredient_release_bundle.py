"""Candidate-bundle provenance and failure boundaries, using tiny native corpora."""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import ingredient_release_bundle as bundle
import pytest
import yaml


@pytest.fixture
def inputs(tmp_path):
    root = tmp_path / "inputs"
    (root / "bacterial").mkdir(parents=True)
    (root / ".hidden").mkdir()
    medium = {
        "id": "CultureMech:000001",
        "name": "Bundle fixture",
        "physical_state": "LIQUID",
        "category": "bacterial",
        "ingredients": [
            {"preferred_term": "water", "term": {"id": "CHEBI:15377"}},
            {"preferred_term": "fixture unknown\nmaterial\twith quoted cells"},
        ],
        "solutions": [
            {
                "preferred_term": "inline stock",
                "composition": [{"preferred_term": "water", "term": {"id": "CHEBI:15377"}}],
            }
        ],
    }
    (root / "bacterial" / "medium.yaml").write_text(yaml.safe_dump(medium), encoding="utf-8")
    empty = {
        "id": "CultureMech:000002",
        "name": "Zero direct ingredients",
        "physical_state": "LIQUID",
        "ingredients": [],
    }
    (root / ".hidden" / "zero.yaml").write_text(yaml.safe_dump(empty), encoding="utf-8")
    return root


@pytest.fixture
def candidate(inputs, tmp_path):
    output = tmp_path / "candidate"
    manifest = bundle.build(inputs, output)
    return output, manifest


def test_native_bundle_counts_quoted_cells_hidden_and_zero_records(inputs, candidate):
    output, manifest = candidate
    counts = manifest["counts"]
    assert counts["scanned_records"] == 2
    assert counts["records_with_occurrences"] == 1
    assert counts["records_without_direct_occurrences"] == 1
    assert counts["occurrences"] == 3
    assert counts["mapped_occurrences"] == 2
    assert counts["unresolved_occurrences"] == 1
    assert counts["ingredient_groups"] == 2
    assert counts["groups_by_status"] == {"MAPPED": 1, "UNMAPPED": 1}
    assert ".hidden/zero.yaml" in manifest["inputs"]
    assert manifest["scope"] == "subset"
    assert manifest["integrated_release"] is False
    assert len(manifest["mim_label_index"]["source_commit"]) == 40
    assert bundle.verify(output, inputs)["status"] == "VERIFIED_CANDIDATE"


def test_bundle_keeps_local_amount_separate_from_withheld_stock_and_extra_row(inputs, tmp_path):
    water = {"preferred_term": "Water", "concentration": {"value": "1000", "unit": "PERCENT_V_V"}}
    stock = {
        "id": "CultureMech:000007",
        "preferred_term": "Shared stock",
        "term": {"id": "mediadive.solution:7"},
        "composition": [water],
    }
    (inputs / "stock.yaml").write_text(yaml.safe_dump(stock))
    source = inputs / "bacterial" / "medium.yaml"
    medium = yaml.safe_load(source.read_text())
    local = {"value": "1", "unit": "L"}
    extra = {"value": "0.01", "unit": "G_PER_L"}
    medium["solutions"] = [
        {
            "preferred_term": stock["preferred_term"],
            "term": stock["term"],
            "composition": [
                {"preferred_term": "Water", "concentration": local},
                {"preferred_term": "Biotin", "concentration": extra},
            ],
        }
    ]
    source.write_text(yaml.safe_dump(medium))
    output = tmp_path / "candidate"
    manifest = bundle.build(inputs, output)
    with (output / "ingredient_occurrences.tsv").open(newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == manifest["counts"]["occurrences"] == 4
    (shared,) = (row for row in rows if row["recipe_id"] == stock["id"])
    assert shared["concentration_value"] == shared["concentration_unit"] == ""
    assert json.loads(shared["ingredient_json"]) == water
    assert json.loads(shared["local_amounts_json"]) == [
        {
            "recipe_id": medium["id"],
            "source_path": "bacterial/medium.yaml",
            "descriptor_path": "/solutions/0/composition/0",
            "concentration": local,
        }
    ]
    (added,) = (row for row in rows if row["component_field"] == "solutions/0/composition")
    assert (added["recipe_id"], added["component_index"]) == (medium["id"], "1")
    assert json.loads(added["ingredient_json"])["concentration"] == extra
    assert all(not row["local_amounts_json"] for row in rows if row != shared)
    coverage = manifest["coverage"]
    assert "extra components in copies of referenced stocks" in coverage["included"]
    assert (
        "copies inside referenced stocks beyond the referenced record" not in coverage["excluded"]
    )
    assert bundle.verify(output, inputs)["status"] == "VERIFIED_CANDIDATE"


def test_repeated_native_generation_has_identical_products(inputs, candidate, tmp_path):
    _, first = candidate
    second = bundle.build(inputs, tmp_path / "second")
    assert second["products"] == first["products"]
    assert second["inputs"] == first["inputs"]
    assert second["counts"] == first["counts"]


@pytest.mark.parametrize("change", ["added", "removed", "changed"])
def test_input_membership_and_content_drift_fail(inputs, candidate, change):
    output, _ = candidate
    if change == "added":
        (inputs / "new.yaml").write_text("id: another\n", encoding="utf-8")
    elif change == "removed":
        (inputs / ".hidden" / "zero.yaml").unlink()
    else:
        path = inputs / ".hidden" / "zero.yaml"
        path.write_text(path.read_text() + "# changed input\n", encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="Input membership or content"):
        bundle.verify(output, inputs)


@pytest.mark.parametrize("product", ["mapped_ingredients.yaml", "ingredients_list.tsv"])
def test_artifact_edits_are_rejected(inputs, candidate, product):
    output, _ = candidate
    path = output / product
    path.write_text(path.read_text() + "\n", encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="artifacts or accounting"):
        bundle.verify(output, inputs)


def test_native_invalid_input_leaves_error_evidence_without_candidate(inputs, tmp_path):
    (inputs / "invalid.yaml").write_text("not: [valid\n", encoding="utf-8")
    output = tmp_path / "invalid-output"
    with pytest.raises(bundle.BundleError, match="Native ingredient aggregation failed"):
        bundle.build(inputs, output)
    assert not output.exists()
    stages = list(tmp_path.glob(".invalid-output.incomplete-*"))
    assert len(stages) == 1
    assert not (stages[0] / "manifest.json").exists()
    assert list(bundle._rows(stages[0] / "ingredient_aggregation_errors.tsv"))


def test_input_change_during_generation_never_publishes(inputs, tmp_path, monkeypatch):
    native = bundle._aggregate

    def changing_source(input_dir, stage):
        result = native(input_dir, stage)
        (input_dir / "new.yaml").write_text("new: record\n", encoding="utf-8")
        return result

    monkeypatch.setattr(bundle, "_aggregate", changing_source)
    output = tmp_path / "drifting-output"
    with pytest.raises(bundle.BundleError, match="changed during aggregation"):
        bundle.build(inputs, output)
    assert not output.exists()


def test_plan_does_not_aggregate_or_create_output(inputs, tmp_path, monkeypatch):
    def forbidden(*args):
        pytest.fail("plan must not run aggregation")

    monkeypatch.setattr(bundle, "_aggregate", forbidden)
    output = tmp_path / "plan-output"
    plan = bundle.build(inputs, output, plan=True)
    assert plan["scanned_records"] == 2
    assert plan["status"] == "PLAN_ONLY"
    assert not output.exists()
    assert bundle.main(["build", "--input-dir", str(inputs), "--plan"]) == 0


def test_late_input_change_during_accounting_never_publishes(inputs, tmp_path, monkeypatch):
    accounting = bundle.artifact_accounting

    def changing_source(directory, corpus):
        result = accounting(directory, corpus)
        (inputs / "late.yaml").write_text("new: record\n", encoding="utf-8")
        return result

    monkeypatch.setattr(bundle, "artifact_accounting", changing_source)
    output = tmp_path / "late-drift"
    with pytest.raises(bundle.BundleError, match="changed during artifact accounting"):
        bundle.build(inputs, output)
    assert not output.exists()


def test_source_change_during_verification_is_detected(inputs, candidate, monkeypatch):
    output, _ = candidate
    inventory = bundle.product_inventory

    def changing_source(directory, counts):
        result = inventory(directory, counts)
        (inputs / "late.yaml").write_text("new: record\n", encoding="utf-8")
        return result

    monkeypatch.setattr(bundle, "product_inventory", changing_source)
    with pytest.raises(bundle.BundleError, match="changed during verification"):
        bundle.verify(output, inputs)


def test_subset_cannot_claim_full_catalog(inputs, candidate):
    output, manifest = candidate
    manifest["scope"] = "full_catalog_direct_ingredients"
    (output / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="scope does not match"):
        bundle.verify(output, inputs)


def test_existing_destination_is_preserved(inputs, candidate):
    output, _ = candidate
    previous = (output / "manifest.json").read_bytes()
    with pytest.raises(bundle.BundleError, match="Output already exists"):
        bundle.build(inputs, output)
    assert (output / "manifest.json").read_bytes() == previous


def test_changed_implementation_fails_currentness(inputs, candidate, monkeypatch):
    output, _ = candidate
    actual = bundle.dependency_inventory()
    actual["scripts/ingredient_occurrences.py"] = {"sha256": "0" * 64, "bytes": 0}
    monkeypatch.setattr(bundle, "dependency_inventory", lambda: actual)
    with pytest.raises(bundle.BundleError, match="Implementation/schema/resolver"):
        bundle.verify(output, inputs)


def test_outputs_inside_input_tree_are_refused(inputs):
    with pytest.raises(bundle.BundleError, match="outside the scanned input"):
        bundle.build(inputs, inputs / "output")


def test_unpinned_verification_reports_local_consistency_only(inputs, candidate):
    output, manifest = candidate
    result = bundle.verify(output, inputs)
    assert result["assurance"] == "local_consistency_only"
    assert result["recorded_source_commit"] == manifest["git"]["commit"]
    assert "not independently verified" in result["qualification"]


def test_pinned_verification_rejects_changed_origin_before_parsing(inputs, candidate):
    output, manifest = candidate
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]
    assert bundle.verify(output, inputs, expected_manifest_sha256=pin)["assurance"] == (
        "externally_pinned_manifest"
    )
    manifest["git"]["commit"] = "0" * 40
    (output / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="expected handoff pin"):
        bundle.verify(output, inputs, expected_manifest_sha256=pin)
    # A changed manifest must fail its pin even before JSON parsing is attempted.
    (output / "manifest.json").write_text("not-json", encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="expected handoff pin"):
        bundle.verify(output, inputs, expected_manifest_sha256=pin)


def test_duplicate_mim_metadata_must_match_actual_pin_even_without_manifest_pin(inputs, candidate):
    output, manifest = candidate
    manifest["mim_label_index"]["source_commit"] = "0" * 40
    (output / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="MIM label-index metadata"):
        bundle.verify(output, inputs)


def test_manifest_change_during_verification_fails(inputs, candidate, monkeypatch):
    output, manifest = candidate
    inventory = bundle.product_inventory
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]

    def changing_manifest(directory, counts):
        result = inventory(directory, counts)
        manifest["git"]["commit"] = "0" * 40
        (directory / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        return result

    monkeypatch.setattr(bundle, "product_inventory", changing_manifest)
    with pytest.raises(bundle.BundleError, match="Manifest changed during verification"):
        bundle.verify(output, inputs, expected_manifest_sha256=pin)


def test_full_catalog_relocation_requires_pin_and_exact_input_membership(
    inputs, tmp_path, monkeypatch
):
    # Use a tiny authoritative corpus to exercise the full-catalog path without
    # scanning production records. The native parser and artifact writers run.
    monkeypatch.setattr(bundle, "DEFAULT_INPUT", inputs)
    output = tmp_path / "full-candidate"
    manifest = bundle.build(inputs, output)
    assert manifest["scope"] == "full_catalog_direct_ingredients"
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]
    relocated = tmp_path / "relocated"
    shutil.copytree(inputs, relocated)
    with pytest.raises(bundle.BundleError, match="relocation requires"):
        bundle.verify(output, relocated)
    result = bundle.verify(output, relocated, expected_manifest_sha256=pin)
    assert result["scope"] == "full_catalog_direct_ingredients"
    assert result["relocated_catalog"] is True
    assert result["assurance"] == "externally_pinned_manifest"
    (relocated / "added.yaml").write_text("new: record\n", encoding="utf-8")
    with pytest.raises(bundle.BundleError, match="Input membership or content"):
        bundle.verify(output, relocated, expected_manifest_sha256=pin)


def test_recorded_subset_is_never_promoted_by_destination(inputs, candidate, monkeypatch):
    output, _ = candidate
    monkeypatch.setattr(bundle, "DEFAULT_INPUT", inputs)
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]
    assert bundle.verify(output, inputs, expected_manifest_sha256=pin)["scope"] == "subset"


def test_native_long_quoted_notes_build_and_verify_losslessly(inputs, tmp_path):
    path = inputs / "bacterial" / "medium.yaml"
    record = yaml.safe_load(path.read_text(encoding="utf-8"))
    notes = 'A large quoted note: "salt"\tand a newline\n' * 5000
    record["ingredients"][0]["notes"] = notes
    path.write_text(yaml.safe_dump(record), encoding="utf-8")
    output = tmp_path / "long-notes"
    original_limit = csv.field_size_limit()
    manifest = bundle.build(inputs, output)
    assert csv.field_size_limit() == original_limit
    rows = list(bundle._rows(output / "ingredient_occurrences.tsv"))
    descriptor = json.loads(rows[0]["ingredient_json"])
    assert len(rows[0]["ingredient_json"]) > 128 * 1024
    assert descriptor["notes"] == notes
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]
    assert bundle.verify(output, inputs, expected_manifest_sha256=pin)["counts"] == (
        manifest["counts"]
    )
    assert csv.field_size_limit() == original_limit


def test_csv_limit_is_restored_before_yield_and_after_close(candidate):
    output, _ = candidate
    original_limit = csv.field_size_limit(32)
    try:
        rows = bundle._rows(output / "ingredient_occurrences.tsv")
        assert len(next(rows)["ingredient_json"]) > 32
        assert csv.field_size_limit() == 32
        rows.close()
        assert csv.field_size_limit() == 32
    finally:
        csv.field_size_limit(original_limit)


def test_csv_error_restores_reader_limit_and_cli_reports_failure(candidate, monkeypatch, capsys):
    output, _ = candidate

    class UnreadableRows:
        fieldnames = bundle._TSV_HEADERS["ingredient_occurrences.tsv"]

        def __next__(self):
            raise csv.Error("malformed fixture CSV")

    def unreadable_rows(*args, **kwargs):
        return UnreadableRows()

    monkeypatch.setattr(bundle.csv, "DictReader", unreadable_rows)
    original_limit = csv.field_size_limit(64)
    try:
        assert bundle.main(["verify", "--bundle-dir", str(output)]) == 1
        assert csv.field_size_limit() == 64
        assert "malformed fixture CSV" in capsys.readouterr().err
    finally:
        csv.field_size_limit(original_limit)


def test_stage_cleanup_failure_never_publishes_acceptance_manifest(inputs, tmp_path, monkeypatch):
    original_rmdir = Path.rmdir

    def fail_owned_stage(path):
        if path.name.startswith(".cleanup-failure.incomplete-"):
            raise OSError("injected stage cleanup failure")
        return original_rmdir(path)

    monkeypatch.setattr(Path, "rmdir", fail_owned_stage)
    output = tmp_path / "cleanup-failure"
    with pytest.raises(bundle.BundleError, match="injected stage cleanup failure") as error:
        bundle.build(inputs, output)
    assert not (output / "manifest.json").exists()
    assert all((output / name).is_file() for name in bundle.PRODUCTS)
    stages = list(tmp_path.glob(".cleanup-failure.incomplete-*"))
    assert len(stages) == 1
    assert str(output) in str(error.value)
    assert str(stages[0]) in str(error.value)
    with pytest.raises(FileNotFoundError):
        bundle.verify(output, inputs)


def test_manifest_write_failure_reports_surviving_output_evidence(inputs, tmp_path, monkeypatch):
    original_write = Path.write_text

    def fail_manifest_write(path, *args, **kwargs):
        if path.name == ".manifest.incomplete":
            raise OSError("injected manifest write failure")
        return original_write(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_manifest_write)
    output = tmp_path / "write-failure"
    with pytest.raises(bundle.BundleError, match="injected manifest write failure") as error:
        bundle.build(inputs, output)
    assert not (output / "manifest.json").exists()
    assert not list(tmp_path.glob(".write-failure.incomplete-*"))
    assert str(output) in str(error.value)
    assert ".write-failure.incomplete-" not in str(error.value)


@pytest.mark.parametrize(
    "product",
    [
        "ingredient_occurrences.tsv",
        "ingredients_list.tsv",
        "ingredient_aggregation_errors.tsv",
        "variant_ingredient_changes.tsv",
        "variant_ingredient_holds.tsv",
    ],
)
@pytest.mark.parametrize("corruption", ["empty", "missing", "duplicate"])
def test_zero_row_products_still_require_complete_unique_tsv_headers(
    inputs, tmp_path, product, corruption
):
    # A legitimate zero-occurrence corpus still exports every companion.
    # Rebinding the edited product hash tests the structural contract, not the
    # separate guarantee provided by an independently accepted manifest digest.
    source = inputs / "bacterial" / "medium.yaml"
    record = yaml.safe_load(source.read_text())
    record["ingredients"] = []
    record["solutions"] = []
    source.write_text(yaml.safe_dump(record))
    output = tmp_path / "empty-candidate"
    manifest = bundle.build(inputs, output)
    path = output / product
    with path.open(newline="") as stream:
        fields = next(csv.reader(stream, delimiter="\t"))
    if corruption == "empty":
        path.write_text("")
    else:
        fields = fields[:-1] if corruption == "missing" else fields + [fields[0]]
        with path.open("w", newline="") as stream:
            csv.writer(stream, delimiter="\t").writerow(fields)
    manifest["products"][product].update(bundle.fingerprint(path))
    (output / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(bundle.BundleError, match="header"):
        bundle.verify(output, inputs)


@pytest.mark.parametrize("product", bundle.PRODUCTS)
def test_product_change_after_hashing_is_detected(inputs, candidate, monkeypatch, product):
    output, _ = candidate
    pin = bundle.fingerprint(output / "manifest.json")["sha256"]
    inventory = bundle.product_inventory
    changed = False

    def changing_product(directory, counts):
        nonlocal changed
        result = inventory(directory, counts)
        if not changed:
            path = directory / product
            path.write_bytes(path.read_bytes() + b"\n")
            changed = True
        return result

    monkeypatch.setattr(bundle, "product_inventory", changing_product)
    with pytest.raises(bundle.BundleError, match="artifacts changed during verification"):
        bundle.verify(output, inputs, expected_manifest_sha256=pin)


@pytest.mark.parametrize(
    ("product", "writer_field"),
    [
        ("ingredient_occurrences.tsv", "OCCURRENCE_TSV_FIELDS"),
        ("ingredients_list.tsv", "INGREDIENT_LIST_FIELDS"),
        ("ingredient_aggregation_errors.tsv", "ERROR_FIELDS"),
        ("variant_ingredient_changes.tsv", "VARIANT_CHANGE_FIELDS"),
        ("variant_ingredient_holds.tsv", "HELD_MENTION_FIELDS"),
    ],
)
def test_verifier_headers_match_native_writer(product, writer_field):
    import ingredient_occurrences

    assert bundle._TSV_HEADERS[product] == getattr(ingredient_occurrences, writer_field)
