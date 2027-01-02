"""Exercise the publication gate with tiny fixtures, without a model or network."""

import json
from pathlib import Path

import embedding_pipeline as pipeline
import pytest
import yaml

from culturemech.text_map_inputs import export_inputs
from culturemech.text_map_site import stage_text_map


def make_map(root: Path, maximum=4):
    records = root / "data/normalized_yaml/bacterial"
    pages = root / "pages/normalized"
    records.mkdir(parents=True)
    pages.mkdir(parents=True)
    for n in range(4):
        identifier = f"CultureMech:{n:06d}"
        recipe = {"id": identifier, "name": f"Example {n} </script> & more"}
        if n == 1:
            recipe["record_kind"] = "SOLUTION"
        (records / f"{n}.yaml").write_text(yaml.safe_dump(recipe))
        (pages / f"{n:06d}.html").write_text(identifier)
    inputs, cache = root / "input.jsonl", root / "cache.sqlite"
    export_inputs(root, inputs)
    profile = pipeline.encoder_profile(library_versions={"test": "1"})
    vector = [1.0] + [0.0] * (pipeline.MODEL_DIMENSION - 1)
    pipeline.populate_cache(inputs, cache, profile, lambda texts: [vector] * len(texts))
    output = root / "data/text_map"
    pipeline.build_map(
        inputs,
        cache,
        output,
        profile,
        maximum=maximum,
        projector=lambda matrix, **kwargs: [[i, -i] for i in range(len(matrix))],
        projection_versions={"test": "1"},
    )
    return pipeline.current_bundle(output)


def test_compact_page_includes_every_record_and_escapes_its_name(tmp_path):
    bundle = make_map(tmp_path)
    points = json.loads((bundle / "points.json").read_bytes())
    html = (bundle / "index.html").read_text()
    payload = html.split('id="points">', 1)[1].split("</script>", 1)[0]
    assert "source_path" not in payload and "text_sha256" not in payload
    assert json.loads(payload) == [
        [p["identifier"], p["label"], p["page"], int(p["identifier"].endswith("1")), p["x"], p["y"]]
        for p in points
    ]
    assert "</script> & more" not in html
    # Synthetic coordinates exercise the other checks but can never be published.
    with pytest.raises(ValueError, match="actual PaCMAP"):
        stage_text_map(tmp_path, pipeline)


@pytest.mark.parametrize("change", ["rename", "add", "remove"])
def test_stale_corpus_preserves_published_map(tmp_path, change):
    make_map(tmp_path)
    live = tmp_path / "pages/text-map/index.html"
    live.parent.mkdir()
    live.write_text("previous map")
    source = tmp_path / "data/normalized_yaml/bacterial/0.yaml"
    if change == "rename":
        source.write_text(source.read_text().replace("Example", "Changed"))
    elif change == "add":
        (source.parent / "extra.yaml").write_text("id: CultureMech:111111\nname: Extra\n")
    else:
        source.unlink()
    with pytest.raises(ValueError, match="stale"):
        stage_text_map(tmp_path, pipeline)
    assert live.read_text() == "previous map"


def test_full_input_with_a_sampled_map_is_refused(tmp_path):
    make_map(tmp_path, maximum=3)
    with pytest.raises(ValueError, match="every normalized record"):
        stage_text_map(tmp_path, pipeline)


def test_missing_record_page_is_refused(tmp_path):
    make_map(tmp_path)
    (tmp_path / "pages/normalized/000002.html").unlink()
    with pytest.raises(ValueError, match="missing normalized page"):
        stage_text_map(tmp_path, pipeline)
