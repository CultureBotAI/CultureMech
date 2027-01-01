"""A cited snippet must not pass solely because its reference is unsupported (#847)."""

import sys

import pytest
import validate_evidence_references as validator
import yaml


@pytest.fixture
def reports(tmp_path, monkeypatch):
    monkeypatch.setattr(validator, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(validator, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(validator, "YAML_ROOT", tmp_path)
    monkeypatch.setattr(validator, "OUT_DIR", tmp_path)
    monkeypatch.setattr(validator, "OUT_MD", tmp_path / "report.md")
    monkeypatch.setattr(validator, "OUT_TSV", tmp_path / "report.tsv")
    return tmp_path / "example.yaml"


@pytest.mark.parametrize("strict", [False, True])
def test_catalogue_snippet_fails_and_is_distinct_from_absent_reference(
    reports, monkeypatch, strict
):
    monkeypatch.setattr(sys, "argv", ["validate-growth"] + (["--strict"] if strict else []))
    url = "https://catalogue.example/item"
    evidence = [{"reference": url}, {"snippet": "uncited"}]
    record = {"target_organisms": [{"growth_metrics": [{"evidence": evidence}]}]}
    reports.write_text(yaml.safe_dump(record))
    assert validator.main() == 0

    evidence.append({"reference": url, "snippet": "example text"})
    reports.write_text(yaml.safe_dump(record))
    assert validator.main() == 2
    report = validator.OUT_MD.read_text()
    for verdict in ("UNSUPPORTED_REFERENCE", "MISSING_REFERENCE", "NO_EVIDENCE"):
        assert f"`{verdict}` | 1" in report
    assert "UNSUPPORTED_REFERENCE" in validator.OUT_TSV.read_text()
    assert url in validator.OUT_TSV.read_text()


def test_unsupported_curie_with_excerpt_is_unchecked():
    item = {"reference": "Catalogue:123", "excerpt": "example text"}
    assert validator.check_evidence(item, "demo", "evidence").verdict == "UNSUPPORTED_REFERENCE"


def test_supported_reference_still_uses_cache_and_strict_mode(reports, monkeypatch):
    reports.write_text("evidence: [{reference: 'PMID:123', snippet: 'example text'}]")
    monkeypatch.setattr(sys, "argv", ["validate-growth"])
    assert validator.main() == 0
    monkeypatch.setattr(sys, "argv", ["validate-growth", "--strict"])
    assert validator.main() == 2
    cache = reports.parent / "PMID_123.md"
    cache.write_text("Example    text")
    assert validator.main() == 0
    cache.write_text("Something else")
    monkeypatch.setattr(sys, "argv", ["validate-growth"])
    assert validator.main() == 2
