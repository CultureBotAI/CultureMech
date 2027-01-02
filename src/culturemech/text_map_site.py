"""Validate the full normalized text map before staging it beside record pages."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from types import ModuleType

from culturemech.text_map_inputs import export_inputs


def stage_text_map(root: Path, pipeline: ModuleType) -> dict:
    """Re-export YAML without loading a model, then stage the generation we checked."""
    source = root / "data" / "text_map"
    if source.is_symlink():
        raise ValueError("text map source must not be a symbolic link")
    with tempfile.TemporaryDirectory(prefix="culturemech-text-map-") as directory:
        inputs = Path(directory) / "inputs.jsonl"
        receipt = export_inputs(root, inputs)
        bundle = pipeline.current_bundle(source)
        manifest = pipeline.validate_bundle(bundle, input_path=inputs)
        if receipt["scope"] != "full" or manifest["coverage"]["omitted"] != 0:
            raise ValueError("publication requires every normalized record")
        profile = manifest["encoder"]
        if (
            profile["model"] != pipeline.MODEL
            or profile["revision"] != pipeline.MODEL_REVISION
            or profile["dimension"] != pipeline.MODEL_DIMENSION
            or profile["max_seq_length"] != pipeline.MAX_SEQ_LENGTH
        ):
            raise ValueError("publication requires the pinned BGE encoder profile")

        pages = root / "pages"
        points = json.loads((bundle / "points.json").read_bytes())
        for row in points:
            if not (pages / row["page"]).is_file():
                raise ValueError(f"missing normalized page: {row['page']}")
        viewer = pipeline.render_html(pipeline.DEFAULT_TITLE, points, receipt["records"]).encode()
        if len(viewer) > 5_000_000:
            raise ValueError("text map page exceeds 5 MB")
        if viewer != (bundle / "index.html").read_bytes():
            raise ValueError("text map viewer differs from the verified points or current template")
        return pipeline.stage_map(
            source, pages / "text-map", input_path=inputs, expected_bundle=bundle.name
        )
