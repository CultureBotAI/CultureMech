"""Check full names and note boundaries in the actual buffer extractor."""

import sys
from pathlib import Path

import cleanup_recipe_ingredients as cleanup
import pytest
import yaml
from cleanup_recipe_ingredients import extract_ph_buffers

BACTERIAL = Path(__file__).resolve().parents[1] / "data/normalized_yaml/bacterial"
SOURCES = (
    "KOMODO_1063_MICROCELLA_ALKALIPHILA_medium.yaml",
    "medium_220_modified_for_dsm_13870.yaml",
    "medium_372_modified_for_dsm_18494.yaml",
    "medium_372_modified_for_dsm_18495.yaml",
    "medium_830_modified_for_dsm_21670.yaml",
    "medium_86_modified_for_dsm_19627.yaml",
)


@pytest.mark.parametrize(
    "filename,expected",
    [
        ("KOMODO_1285_GRANULICELLA_PALUDICOLA_medium.yaml", "alginic acid"),
        ("fumarate_medium.yaml", "sodium bicarbonate"),
        ("medium_163_modified_for_dsm_10520.yaml", "sodium bicarbonate"),
    ],
)
def test_read_the_delimited_buffer_field_as_a_phrase(filename, expected):
    record = yaml.safe_load((BACTERIAL / filename).read_text())
    result, _ = extract_ph_buffers({"notes": record["notes"]})
    assert [item["preferred_term"] for item in result["ingredients"]] == [expected]
    assert extract_ph_buffers(record)[1] == []


@pytest.mark.parametrize("filename", SOURCES)
def test_komodo_buffer_name_from_complete_recipe_note(filename):
    notes = yaml.safe_load((BACTERIAL / filename).read_text())["notes"]
    assert notes.startswith("pH buffer: Na-sesquicarbonate |")
    recipe, _ = extract_ph_buffers({"notes": notes})
    assert recipe["ingredients"] == [
        {
            "preferred_term": "Na-sesquicarbonate",
            "notes": "Extracted from recipe notes (pH buffer)",
            "data_quality_flags": ["extracted_from_notes"],
        }
    ]
    assert extract_ph_buffers(recipe)[1] == []


@pytest.mark.parametrize(
    "note,expected",
    [
        ("pH buffer: Tris-HCl - stock note", "Tris-HCl"),
        ("pH buffer: HEPES - optional", "HEPES"),
        ("pH buffer: HEPES - optional | Source: KOMODO ModelSEED", "HEPES"),
        ("pH buffer: HEPES as needed", "HEPES"),
        ("pH buffer: MES- optional", "MES"),
        ("pH buffer: MOPS -see notes", "MOPS"),
        ("adjusted with Bis-Tris-propane - see note", "Bis-Tris-propane"),
        ("adjust pH with NaOH - see note", "NaOH"),
        ("using Tris-HCl for pH control", "Tris-HCl"),
        ("pH buffer: Ca(OH)2 | source", "Ca(OH)2"),
    ],
)
def test_only_internal_hyphens_belong_to_the_buffer(note, expected):
    recipe, _ = extract_ph_buffers({"notes": note})
    assert [item["preferred_term"] for item in recipe["ingredients"]] == [expected]


def test_partial_cleanup_reports_completed_and_failed_files(tmp_path, monkeypatch, capsys):
    corpus = tmp_path / "recipes"
    for category in ("a", "b", "c"):
        (corpus / category).mkdir(parents=True)
    good, unreadable, unwritable = [corpus / category / "item.yaml" for category in ("a", "b", "c")]
    original = b"notes: 'pH buffer: Example'\n"
    good.write_bytes(original)
    unreadable.symlink_to(corpus / "absent")
    unwritable.write_bytes(original + b"name: blocked\n")
    before = unwritable.read_bytes()

    dump = yaml.dump

    def fail_one_write(data, stream, **kwargs):
        if data.get("name") == "blocked":
            stream.write("incomplete")
            raise OSError("example write failure")
        return dump(data, stream, **kwargs)

    monkeypatch.setattr(yaml, "dump", fail_one_write)
    report = tmp_path / "cleanup.yaml"
    monkeypatch.setattr(
        sys, "argv", ["cleanup", "--normalized-dir", str(corpus), "--report", str(report)]
    )
    assert cleanup.main() != 0
    output = capsys.readouterr()
    assert "b/item.yaml" in output.err and "c/item.yaml" in output.err
    assert "example write failure" in output.err
    assert "a/item.yaml" in output.out
    saved = yaml.safe_load(report.read_text())
    assert saved["summary"]["recipes_failed"] == 2
    assert saved["summary"]["recipes_modified"] == 1
    assert [item["file"] for item in saved["changes_by_recipe"]] == ["a/item.yaml"]
    failures = {item["file"]: item["error"] for item in saved["failures"]}
    assert set(failures) == {"b/item.yaml", "c/item.yaml"}
    assert "example write failure" in failures["c/item.yaml"]
    assert yaml.safe_load(good.read_bytes())["ingredients"][0]["preferred_term"] == "Example"
    assert unwritable.read_bytes() == before
    assert list(unwritable.parent.iterdir()) == [unwritable]
