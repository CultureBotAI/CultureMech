"""Check public Batch079 copies without replaying the historical helpers (#861, #862)."""

import hashlib
import json
import re
import shlex
from pathlib import Path

import batch079_build_record08_review_v2 as builder
import yaml
from record_review import render_markdown

ROOT = Path(__file__).resolve().parents[1]
PROVENANCE = ROOT / "scripts/batch079_provenance"
CHECKPOINT = ROOT / "reviews/batch079-recovery-20261115.json"


def test_inspection_display_preserves_execution_arguments():
    executable = str(ROOT / ".venv/bin/python")
    args = ["-B", "scripts/record_review.py", "inspect", "--input", "two words"]
    command = [executable, *args]
    assert shlex.split(builder.inspection_display(command)) == [".venv/bin/python", *args]
    assert command == [executable, *args]


def test_published_inspection_identifies_the_portable_rendering():
    (folder,) = (ROOT / "reviews/structured").glob("*-batch079-record08-*")
    review = yaml.safe_load((folder / "review.yaml").read_text())
    check = next(row for row in review["checks"] if row["check_id"] == "C-inspect")
    assert check["command"].startswith(".venv/bin/python -B scripts/record_review.py inspect ")
    assert "public display" in check["scope_note"]
    assert render_markdown(review) == (folder / "review.md").read_text()


def test_history_pins_distinguish_original_and_public_bytes():
    manifest = json.loads((PROVENANCE / "manifest.json").read_text())
    paths = {ROOT / row["archive_path"] for row in manifest["versions"]}
    assert paths == set((PROVENANCE / "history").glob("*.py.txt"))
    redacted = 0
    for row in manifest["versions"]:
        data = (ROOT / row["archive_path"]).read_bytes()
        if re.search(rb"/(?:Users|home)/[^/]+/", data):
            raise AssertionError("Personal path in " + row["archive_path"])
        assert row["sha256"] == hashlib.sha256(data).hexdigest()
        assert row["bytes"] == len(data)
        if b"<home>/" in data:
            redacted += 1
            original = row.get("local_recovered_source") or row["retained_source"]
            assert "original" in original["availability"]
            assert original["sha256"] != row["sha256"]
    assert redacted == 4


def test_checkpoint_pins_public_files():
    checkpoint = json.loads(CHECKPOINT.read_text())
    pins = [checkpoint["history_manifest"], *checkpoint["historical_source_archives"]]
    pins.extend(checkpoint["helpers"])
    for review in checkpoint["reviews"]:
        pins.extend(review["bundle"])
    for pin in pins:
        data = (ROOT / pin["path"]).read_bytes()
        assert pin["sha256"] == hashlib.sha256(data).hexdigest(), pin["path"]
        assert pin["bytes"] == len(data), pin["path"]
