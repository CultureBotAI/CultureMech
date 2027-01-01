"""Exercise the real merged target with local, deterministic ontology replies."""

from pathlib import Path

import pytest
import validate_id_label_correspondence as validator
import yaml

CONFIG = Path(__file__).resolve().parents[1] / "conf/id_label_targets.yaml"


class Adapter:
    def label(self, curie):
        return {"CHEBI:15377": "water"}.get(curie)

    def entity_alias_map(self, curie):
        return {}


@pytest.fixture
def merged(tmp_path, monkeypatch):
    config = validator.load_config(CONFIG)
    config["targets"] = [t for t in config["targets"] if t["name"] == "merge_yaml"]
    assert len(config["targets"]) == 1
    monkeypatch.setattr(validator, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(validator, "load_config", lambda path: config)
    monkeypatch.setattr(
        validator.AdapterPool, "get", lambda self, k: Adapter() if k == "CHEBI" else None
    )
    path = tmp_path / "data" / "merge_yaml" / "merged" / "sample.yaml"
    path.parent.mkdir(parents=True)
    return path


@pytest.mark.parametrize(
    "term,code",
    [
        ({"id": "CHEBI:15377", "label": "water"}, 0),
        ({"id": "CHEBI:15377", "label": "unrelated"}, 2),
        ({"id": "CHEBI:299999", "label": "water"}, 2),
        ({"id": "TYPO:1", "label": "water"}, 2),
    ],
)
def test_merged_target_enforces_identifier_and_canonical_label(merged, term, code):
    merged.write_text(
        yaml.safe_dump({"id": "CultureMech:000001", "target_organisms": [{"term": term}]})
    )
    assert validator.run(CONFIG, None) == code


def test_missing_merged_target_fails(merged):
    assert validator.run(CONFIG, None) == 2


def test_merged_adapter_failure_fails(merged, monkeypatch):
    merged.write_text("term: {id: 'CHEBI:15377', label: water}")
    monkeypatch.setattr(validator.AdapterPool, "get", lambda self, key: validator.LOAD_FAILED)
    assert validator.run(CONFIG, None) == 2


@pytest.mark.parametrize(
    "contents", ["[", "", "[]", "id: null", "id: CultureMech:000001\nterm: {label: water}"]
)
def test_malformed_merged_input_fails(merged, contents):
    from check_merged_inputs import check_merged_inputs

    merged.write_text(contents)
    with pytest.raises((ValueError, yaml.YAMLError)):
        check_merged_inputs(merged.parent)


def test_published_input_is_required_even_with_test_fixtures(merged):
    from check_merged_inputs import check_merged_inputs

    with pytest.raises(ValueError, match="No merged"):
        check_merged_inputs(merged.parent)
    merged.write_text("id: CultureMech:000001\nname: sample")
    check_merged_inputs(merged.parent)


@pytest.mark.parametrize("failure", ["empty", "missing exception", "implausible"])
def test_merged_waiver_cannot_hide_a_bad_id_or_an_unrelated_label(merged, monkeypatch, failure):
    from check_merged_inputs import check_merged_inputs

    if failure == "empty":
        monkeypatch.setattr(validator.AdapterPool, "get", lambda self, key: validator.EMPTY_ADAPTER)
    term = (
        {"id": "CHEBI:144434", "label": "Eisencitrat"}
        if failure == "missing exception"
        else {"id": "CHEBI:15377", "label": "Example unrelated material"}
    )
    merged.write_text(yaml.safe_dump({"id": "CultureMech:000001", "ingredients": [{"term": term}]}))
    with pytest.raises(ValueError, match="CHEBI:"):
        check_merged_inputs(merged.parent)
