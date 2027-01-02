"""Safety tests for explicit MIM dependency refreshes (#260)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.fast
ROOT = Path(__file__).resolve().parent.parent


def _load_refresh_module():
    path = ROOT / "scripts" / "refresh_mim_label_index.py"
    spec = importlib.util.spec_from_file_location("refresh_mim_label_index", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _isolated_pin(module, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> bytes:
    data = module.INDEX_PATH.read_bytes()
    metadata = module.METADATA_PATH.read_bytes()
    index_path = tmp_path / "label_index.csv"
    metadata_path = tmp_path / "label_index.metadata.json"
    index_path.write_bytes(data)
    metadata_path.write_bytes(metadata)
    monkeypatch.setattr(module, "INDEX_PATH", index_path)
    monkeypatch.setattr(module, "METADATA_PATH", metadata_path)
    return data


def test_refresh_is_preview_only_unless_apply_is_explicit(tmp_path, monkeypatch, capsys):
    module = _load_refresh_module()
    data = _isolated_pin(module, tmp_path, monkeypatch)
    before = module.METADATA_PATH.read_bytes()

    assert module.refresh("0" * 40, data) == (0, 0, 0)
    assert module.METADATA_PATH.read_bytes() == before
    assert "Preview only" in capsys.readouterr().out


def test_apply_updates_only_the_isolated_pin_after_validation(tmp_path, monkeypatch):
    module = _load_refresh_module()
    data = _isolated_pin(module, tmp_path, monkeypatch)

    module.refresh("0" * 40, data, apply=True)
    metadata = json.loads(module.METADATA_PATH.read_text(encoding="utf-8"))
    assert metadata["source_commit"] == "0" * 40
    assert module.INDEX_PATH.read_bytes() == data


def test_short_or_moving_revision_is_rejected(tmp_path, monkeypatch):
    module = _load_refresh_module()
    data = _isolated_pin(module, tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="full lowercase 40-character"):
        module.refresh("main", data)


def _pin(rows):
    header = "label,match_type,identifier,preferred_term,ontology_id,mapping_status,ambiguity\n"
    return (
        header
        + "".join(
            f"{label},preferred_term,{identifier},{label},{identifier},MAPPED,{ambiguity}\n"
            for label, identifier, ambiguity in rows
        )
    ).encode()


def test_replay_separates_lost_gained_and_moved_answers(capsys):
    module = _load_refresh_module()
    old = module.MIMLabelIndex.from_csv_bytes(
        _pin(
            [
                ("Same", "CHEBI:1", "unique"),
                ("Lost", "CHEBI:2", "unique"),
                ("Gained", "CHEBI:3", "conflict:different_substances"),
                ("Moved", "CHEBI:4", "unique"),
                ("Unsafe", "CHEBI:6", "unique"),
            ]
        )
    )
    new = module.MIMLabelIndex.from_csv_bytes(
        _pin(
            [
                ("Same", "CHEBI:1", "unique"),
                ("Gained", "CHEBI:3", "unique"),
                ("Moved", "CHEBI:5", "unique"),
                ("Unsafe", "CHEBI:6", "conflict:different_substances"),
                ("New", "CHEBI:7", "unique"),
            ]
        )
    )
    module.report_resolutions(old, new)
    assert "safe to unsafe ambiguity: 1" in capsys.readouterr().out
    results = module.replay_resolutions(old, new, {row.label for row in old.rows})
    assert results["same"] == [("Same", "CHEBI:1", "CHEBI:1")]
    assert results["lost"] == [("Lost", "CHEBI:2", None), ("Unsafe", "CHEBI:6", None)]
    assert results["gained"] == [("Gained", None, "CHEBI:3")]
    assert results["moved"] == [("Moved", "CHEBI:4", "CHEBI:5")]


def test_addition_only_refresh_exposes_lost_separator_query(tmp_path, monkeypatch, capsys):
    module = _load_refresh_module()
    original = [("A-B", "CHEBI:1", "unique")]
    old = _pin(original)
    _isolated_pin(module, tmp_path, monkeypatch)
    module.INDEX_PATH.write_bytes(old)
    module.METADATA_PATH.write_text(json.dumps(module.build_metadata("1" * 40, old, 1)))
    new = _pin([*original, ("A B", "CHEBI:2", "unique")])
    assert module.refresh("2" * 40, new) == (1, 0, 0)
    output = capsys.readouterr().out
    assert "labels +1 -0 changed=0" in output
    assert "old labels: same=1 lost=0 gained=0 moved=0" in output
    assert "separator variants: same=0 lost=1 gained=0 moved=1" in output
    assert "LOST\tA_B\tCHEBI:1 -> -" in output
    assert "MOVED\tA B\tCHEBI:1 -> CHEBI:2" in output
    assert module.INDEX_PATH.read_bytes() == old
