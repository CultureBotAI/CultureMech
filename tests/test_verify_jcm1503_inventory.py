"""Qualify a real JCM1503 scan against small, locally pinned predecessor ledgers."""

import hashlib
import json
from pathlib import Path

import ingredient_release_bundle as bundle
import pytest
from adhoc import verify_jcm1503_inventory as verifier


@pytest.fixture
def qualification(tmp_path, monkeypatch):
    source = Path("bacterial/JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml")
    inputs = tmp_path / "inputs"
    (inputs / source).parent.mkdir(parents=True)
    (inputs / source).symlink_to(verifier.ROOT / "data/normalized_yaml" / source)
    scan = verifier.scan_ingredient_occurrences(inputs)
    assert not scan.errors
    rows = []
    for occurrence in scan.occurrences:
        row = occurrence.as_dict()
        if occurrence.key == verifier.JCM1503_HOLD:
            row.update(
                resolved_identifier="CHEBI:86360",
                resolution_source="local_fallback",
                grounding_reason="prior",
            )
        rows.append(row)

    fields = verifier.OCCURRENCE_FIELDS
    for version, columns in (
        ("v1", fields[: -len(verifier.VARIANT_CONTEXT_FIELDS)]),
        ("v3", fields),
    ):
        directory = tmp_path / version
        directory.mkdir()
        tsv = directory / "ingredient_occurrences.tsv"
        with tsv.open("w", encoding="utf-8", newline="") as stream:
            verifier._write_tsv(stream, columns, [{k: row[k] for k in columns} for row in rows])
        manifest = directory / "manifest.json"
        manifest.write_text(json.dumps({"products": {tsv.name: bundle.fingerprint(tsv)}}))
        monkeypatch.setattr(
            verifier, f"MANIFEST_{version.upper()}", bundle.fingerprint(manifest)["sha256"]
        )

    # Substitute a file for one tracked dependency without editing this checkout.
    fingerprint = bundle.fingerprint
    dependency = tmp_path / "record_kinds.py"
    tracked = bundle.REPO_ROOT / "scripts/record_kinds.py"
    monkeypatch.setattr(
        bundle,
        "fingerprint",
        lambda path: fingerprint(dependency if path == tracked and dependency.exists() else path),
    )
    return (inputs, tmp_path / "v1", tmp_path / "v3"), dependency


def test_receipt_identifies_local_producer_bytes(qualification):
    args, dependency = qualification
    first = verifier.verify(*args)
    dependency.write_text("VALUE = 2\n")
    second = verifier.verify(*args)
    assert first["producer_commit"] == second["producer_commit"]
    assert first["native_occurrence_tsv"] == second["native_occurrence_tsv"]
    assert first["producer_sha256"] != second["producer_sha256"]
    inventory = bundle.dependency_inventory()
    inventory["scripts/adhoc/verify_jcm1503_inventory.py"] = bundle.fingerprint(
        Path(verifier.__file__)
    )
    payload = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()
    assert second["producer_sha256"] == hashlib.sha256(payload).hexdigest()


def test_producer_change_during_scan_rejects_receipt(qualification, monkeypatch):
    args, dependency = qualification
    scan = verifier.scan_ingredient_occurrences

    def changing_scan(inputs):
        result = scan(inputs)
        dependency.write_text("VALUE = 2\n")
        return result

    monkeypatch.setattr(verifier, "scan_ingredient_occurrences", changing_scan)
    with pytest.raises(ValueError, match="Producer changed"):
        verifier.verify(*args)
