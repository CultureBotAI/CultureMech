"""Invisible characters must not enter names through solution imports (#619)."""

import json

import yaml
from import_mediadive_solutions import MediaDiveSolutionImporter


def test_solution_and_compound_names_are_clean_in_yaml_and_index(tmp_path):
    sample = {
        "id": 9,
        "name": "A\u00adB-C",
        "recipe": [
            {"compound": "X\u200bY\u00a0Z", "compound_id": 3},
            {"compound": "\ufeff"},
        ],
        "steps": [{"step": "Keep\u00ad prose"}],
    }
    source = tmp_path / "input.json"
    source.write_text(json.dumps({"data": [sample]}))
    importer = MediaDiveSolutionImporter(source, tmp_path / "solutions")
    importer.import_solutions()
    index = json.loads((tmp_path / "mediadive_solution_index.json").read_text())
    entry = index["solutions"]["mediadive.solution:9"]
    assert entry["name"] == "AB-C"
    assert entry["filename"] == "mediadive_9_AB-C.yaml"
    saved = yaml.safe_load((importer.output_dir / entry["filename"]).read_text())
    assert saved["preferred_term"] == saved["term"]["label"] == "AB-C"
    (compound,) = saved["composition"]
    assert compound["preferred_term"] == compound["term"]["label"] == "XY Z"
    assert saved["preparation_notes"] == sample["steps"][0]["step"]
    assert importer._convert_solution({**sample, "name": "\u2060"}) is None


def test_no_invisible_characters_in_names_or_labels(corpus):
    from culturemech.ingredients.names import INVISIBLE_CHARACTERS

    def names(node, prefix=""):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("name", "preferred_term", "label") and isinstance(value, str):
                    yield prefix + key, value
                elif isinstance(value, (list, dict)):
                    yield from names(value, f"{prefix}{key}.")
        elif isinstance(node, list):
            for i, item in enumerate(node):
                yield from names(item, f"{prefix}{i}.")

    for path, record in corpus:
        for field, value in names(record):
            assert not any(
                c in value for c in INVISIBLE_CHARACTERS
            ), f"{path.name} {field}: {value!a}"


def test_preparation_prose_has_no_soft_hyphens(corpus):
    for path, record in corpus:
        assert "\u00ad" not in (record.get("preparation_notes") or ""), path.name
        for step in record.get("preparation_steps") or []:
            assert "\u00ad" not in (step.get("description") or ""), path.name


def test_solution_names_keep_one_visible_separator(corpus):
    expected = {
        "6188": "3N-BBM+V (Bold Basal Medium with 3-fold Nitrogen  and Vitamins; modified)",
        "6197": "MY75S (Malt & Yeast Extract - 75% Seawater Agar)",
        "6207": "NCL (New Cereal Leaf-Prescott Liquid)",
        "6209": "0.01% NPA (New Cereal Leaf-Prescott Agar)",
        "6210": "modified NCL (New Cereal Leaf-Prescott Liquid)",
        "6224": "0.01% RPA (Rye Grass-Prescott Agar)",
    }
    for _, record in corpus:
        term = record.get("term") or {}
        prefix, _, number = (term.get("id") or "").partition(":")
        if prefix == "mediadive.solution" and number in expected:
            assert record["preferred_term"] == term["label"] == expected.pop(number)
    assert not expected
