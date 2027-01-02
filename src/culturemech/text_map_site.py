"""Publish saved coordinates with current CultureMech names and normalized links."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from types import ModuleType

from culturemech.text_map_inputs import iter_inputs

MIN_COVERAGE_PERCENT = 95


def _current_points(root: Path, saved: list[dict]) -> tuple[list[dict], list[dict], dict]:
    """Join on stable IDs. Only the saved generation can supply coordinates."""
    current = {
        row["identifier"]: {k: v for k, v in row.items() if k != "text"}
        for row in iter_inputs(root)
    }
    total = len(current)
    points = []
    changed = 0
    for old in saved:
        row = current.pop(old["identifier"], None)
        if row is None:
            continue
        if row["text_sha256"] != old["text_sha256"] or row["category"] != old["category"]:
            changed += 1
            row["projected_text_sha256"] = old["text_sha256"]
        points.append(dict(row, x=old["x"], y=old["y"]))

    if not total or 100 * len(points) < MIN_COVERAGE_PERCENT * total:
        raise ValueError(
            f"text map coverage {len(points)}/{total} is below {MIN_COVERAGE_PERCENT}%. "
            "Run just refresh-text-map."
        )
    return (
        points,
        list(current.values()),
        {
            "total": total,
            "displayed": len(points),
            "added": len(current),
            "changed": changed,
            "removed": len(saved) - len(points),
        },
    )


def stage_text_map(root: Path, pipeline: ModuleType) -> dict:
    """Verify the immutable snapshot first, then reconcile only the staged copy."""
    source = root / "data" / "text_map"
    if source.is_symlink():
        raise ValueError("text map source must not be a symbolic link")
    pages = root / "pages"
    with pipeline.verified_stage(source, pages / "text-map", input_path=None) as (stage, saved):
        if saved["coverage"]["omitted"]:
            raise ValueError("the original map must include every normalized record")
        profile = saved["encoder"]
        if (
            profile["model"] != pipeline.MODEL
            or profile["revision"] != pipeline.MODEL_REVISION
            or profile["dimension"] != pipeline.MODEL_DIMENSION
            or profile["max_seq_length"] != pipeline.MAX_SEQ_LENGTH
        ):
            raise ValueError("publication requires the pinned BGE encoder profile")

        original = json.loads((stage / "points.json").read_bytes())
        viewer = pipeline.render_html(pipeline.DEFAULT_TITLE, original, len(original))
        if viewer.encode() != (stage / "index.html").read_bytes():
            raise ValueError("saved map viewer differs from the verified points or template")

        points, additions, coverage = _current_points(root, original)
        for row in points + additions:
            if not (pages / row["page"]).is_file():
                raise ValueError(f"missing normalized page: {row['page']}")
        date = datetime.fromisoformat(saved["generated_at_utc"]).date()
        summary = (
            f"Map made {date} · {len(points):,} of {coverage['total']:,} current records covered. "
            f"Since then, {coverage['added']:,} added and {coverage['changed']:,} changed. "
            "Nearby points had similar descriptions when mapped."
        )
        viewer = pipeline.render_html(
            pipeline.DEFAULT_TITLE, points, coverage["total"], summary=summary, additions=additions
        ).encode()
        if len(viewer) > 5_000_000:
            raise ValueError("text map page exceeds 5 MB")

        (stage / "index.html").write_bytes(viewer)
        (stage / "points.json").write_bytes(pipeline.canonical(points) + b"\n")
        # Keep the original vector and input receipts scoped to the saved order.
        manifest = {
            "generated_at_utc": saved["generated_at_utc"],
            "source_generation": pipeline.manifest_identity(saved),
            "source_manifest": saved,
            "coverage": coverage,
            "files": {
                name: pipeline.digest_file(stage / name) for name in ("index.html", "points.json")
            },
        }
        (stage / "manifest.json").write_bytes(pipeline.canonical(manifest) + b"\n")
        return manifest
