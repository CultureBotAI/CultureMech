"""Regression tests for the corrupted leading MediaDB compound rows."""

from __future__ import annotations

import importlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))


@pytest.fixture(scope="module")
def importer_module():
    return importlib.import_module("culturemech.import.mediadb_importer")


@pytest.fixture(scope="module")
def migration_module():
    name = "fix_mediadb_leading_compounds"
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_importer_uses_corrected_export_for_every_row(importer_module, tmp_path):
    data = tmp_path / "raw"
    data.mkdir()
    compounds = [
        {"id": "1", "name": "Water", "kegg_id": "C00001", "chebi_id": "15377"},
        {"id": "2", "name": "ATP (source label)", "kegg_id": "C00002", "chebi_id": "15422"},
        {"id": "3", "name": "NAD+", "kegg_id": "C00003", "chebi_id": "15846"},
        {"id": "4", "name": "NADH", "kegg_id": "C00004", "chebi_id": "16908"},
        {"id": "5", "name": "Multiple references", "chebi_id": "16858,4222"},
        {"id": "6", "name": "No reference", "chebi_id": ""},
    ]
    # A corrected name or identifier must survive even on a leading row.
    compounds[0], compounds[3] = ({**compounds[3], "id": "1"}, {**compounds[0], "id": "4"})
    (data / "mediadb_compounds.json").write_text(json.dumps({"data": compounds}))
    for name in ("media", "organisms"):
        (data / f"mediadb_{name}.json").write_text('{"data": []}')
    importer = importer_module.MediaDBImporter(data, tmp_path / "out")
    ingredients = importer._map_ingredients(
        {"composition": [{"compound_id": row["id"]} for row in compounds]}
    )
    assert [item["preferred_term"] for item in ingredients] == [row["name"] for row in compounds]
    for item, row in zip(ingredients[:4], compounds[:4], strict=True):
        assert item["term"]["id"] == "CHEBI:" + row["chebi_id"]
        assert item["notes"] == "Cross-references: KEGG:" + row["kegg_id"]
    assert "term" not in ingredients[4]
    assert "16858,4222" in ingredients[4]["notes"]
    assert "term" not in ingredients[5]


def test_migration_is_guarded_and_idempotent(migration_module):
    doc = {
        "media_term": {"term": {"id": "MEDIADB:46"}},
        "ingredients": [
            {
                "preferred_term": "",
                "concentration": {"value": "1.25", "unit": "MILLIMOLAR"},
            }
        ],
        "curation_history": [],
    }

    changed, _ = migration_module.apply_correction(doc)
    assert changed
    assert doc["ingredients"][0]["preferred_term"] == "ATP"
    assert doc["ingredients"][0]["term"]["id"] == "CHEBI:15422"
    assert len(doc["curation_history"]) == 1

    changed, reason = migration_module.apply_correction(doc)
    assert not changed
    assert reason == "already named"
    assert len(doc["curation_history"]) == 1


def test_migration_rejects_unexpected_concentration(migration_module):
    doc = {
        "media_term": {"term": {"id": "MEDIADB:279"}},
        "ingredients": [
            {
                "preferred_term": "",
                "concentration": {"value": "1", "unit": "MILLIMOLAR"},
            }
        ],
    }

    with pytest.raises(ValueError, match="expected 0.00603 MILLIMOLAR"):
        migration_module.apply_correction(doc)
