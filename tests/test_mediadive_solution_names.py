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


def test_no_new_invisible_characters_in_names_or_labels(corpus):
    """Allow only the existing soft hyphens pending separate record curation (#619)."""
    from culturemech.ingredients.names import INVISIBLE_CHARACTERS

    # Maximum number of soft hyphens in each root preferred_term and term.label.
    existing = {
        "CultureMech:014887": 2,
        "CultureMech:014894": 1,
        "CultureMech:014905": 1,
        "CultureMech:014906": 1,
        "CultureMech:014907": 1,
        "CultureMech:014920": 1,
    }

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
            if field in ("preferred_term", "term.label"):
                value = value.replace("\u00ad", "", existing.get(record.get("id"), 0))
            assert not any(
                c in value for c in INVISIBLE_CHARACTERS
            ), f"{path.name} {field}: {value!a}"
