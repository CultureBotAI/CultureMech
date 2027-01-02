"""Exercise the publication gate with tiny fixtures, without a model or network."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import embedding_pipeline as pipeline
import pytest
import yaml

from culturemech.text_map_inputs import export_inputs
from culturemech.text_map_site import stage_text_map


def make_map(root: Path, maximum=50000, *, count=4, injected=True):
    records = root / "data/normalized_yaml/bacterial"
    pages = root / "pages/normalized"
    records.mkdir(parents=True)
    pages.mkdir(parents=True)
    for n in range(count):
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
        projector=(
            (lambda matrix, **kwargs: [[i, -i] for i in range(len(matrix))]) if injected else None
        ),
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


def saved_map(root, count=19, maximum=50000):
    """Use a tiny saved generation with a stand-in for the heavy PaCMAP backend."""

    class Reducer:
        n_MN = 1
        n_FP = 2

        def __init__(self, n_neighbors, **kwargs):
            self.n_neighbors = n_neighbors

        def fit_transform(self, matrix, **kwargs):
            return [[i, -i] for i in range(len(matrix))]

    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(sys.modules, "pacmap", SimpleNamespace(PaCMAP=Reducer))
        patch.setattr(pipeline, "versions", lambda names: {"test": "1"})
        return make_map(root, count=count, maximum=maximum, injected=False)


def change_catalogue(root, change):
    records = root / "data/normalized_yaml/bacterial"
    source = records / "0.yaml"
    if change == "rename":
        source.write_text(source.read_text().replace("Example", "Renamed"))
    elif change == "edit":
        with source.open("a") as stream:
            stream.write("description: Changed text\n")
    elif change == "add":
        (records / "extra.yaml").write_text("id: CultureMech:111111\nname: Extra\n")
        (root / "pages/normalized/111111.html").write_text("CultureMech:111111")
    elif change == "remove":
        source.unlink()
        (root / "pages/normalized/000000.html").unlink()


@pytest.mark.parametrize(
    "change,total,shown,added,changed",
    [
        ("rename", 19, 19, 0, 1),
        ("edit", 19, 19, 0, 1),
        ("add", 20, 19, 1, 0),  # Exactly at the publication boundary.
        ("remove", 18, 18, 0, 0),
    ],
)
def test_stage_reconciles_current_records(tmp_path, change, total, shown, added, changed):
    bundle = saved_map(tmp_path)
    original = {p.name: p.read_bytes() for p in bundle.iterdir()}
    saved = {p["identifier"]: p for p in json.loads(original["points.json"])}
    change_catalogue(tmp_path, change)
    result = stage_text_map(tmp_path, pipeline)
    live = tmp_path / "pages/text-map"
    page = (live / "index.html").read_text()
    points = json.loads((live / "points.json").read_bytes())
    manifest = json.loads((live / "manifest.json").read_bytes())
    assert manifest == result
    assert manifest["coverage"]["displayed"] == shown
    assert manifest["coverage"]["total"] == total
    assert manifest["coverage"]["changed"] == changed
    assert manifest["coverage"]["added"] == added
    assert json.loads(original["manifest.json"])["generated_at_utc"][:10] in page
    assert f"{shown} of {total}" in page
    assert f"{added} added" in page and f"{changed} changed" in page
    for name in ("index.html", "points.json"):
        assert manifest["files"][name] == pipeline.digest_file(live / name)
    rows = json.loads(page.split('id="points">', 1)[1].split("</script>", 1)[0])
    assert len(points) == len(rows) == shown
    for point, row in zip(points, rows, strict=True):
        old = saved[point["identifier"]]
        assert (old["x"], old["y"]) == (point["x"], point["y"]) == tuple(row[-2:])
        assert row[:3] == [point["identifier"], point["label"], point["page"]]
    if change == "rename":
        assert next(p for p in points if p["identifier"] == "CultureMech:000000")[
            "label"
        ].startswith("Renamed")
    if change == "remove":
        assert "CultureMech:000000" not in page
    assert {p.name: p.read_bytes() for p in bundle.iterdir()} == original


def previous_page(root):
    live = root / "pages/text-map/index.html"
    live.parent.mkdir()
    live.write_text("previous map")
    return live


def test_coverage_below_the_boundary_keeps_previous_page(tmp_path):
    saved_map(tmp_path, 18)
    live = previous_page(tmp_path)
    change_catalogue(tmp_path, "add")
    with pytest.raises(ValueError, match="coverage"):
        stage_text_map(tmp_path, pipeline)
    assert live.read_text() == "previous map"


@pytest.mark.parametrize("name", ["points.json", "index.html", "manifest.json"])
def test_damaged_generation_keeps_previous_page(tmp_path, name):
    bundle = saved_map(tmp_path)
    live = previous_page(tmp_path)
    change_catalogue(tmp_path, "rename")
    with (bundle / name).open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="checksum"):
        stage_text_map(tmp_path, pipeline)
    assert live.read_text() == "previous map"


def test_rehashed_mismatched_viewer_is_refused(tmp_path):
    bundle = saved_map(tmp_path)
    page = bundle / "index.html"
    page.write_text(page.read_text().replace("Example 0", "Wrong viewer"))
    manifest = json.loads((bundle / "manifest.json").read_bytes())
    manifest["files"]["index.html"] = pipeline.digest_file(page)
    pipeline.atomic_json(bundle / "manifest.json", manifest)
    new = bundle.with_name(pipeline.manifest_identity(manifest))
    bundle.rename(new)
    pipeline.atomic_json(
        new.parent / "current.json",
        {"bundle": new.name, "manifest_sha256": pipeline.digest_file(new / "manifest.json")},
    )
    with pytest.raises(ValueError, match="viewer"):
        stage_text_map(tmp_path, pipeline)


def test_full_input_with_a_sampled_map_is_refused(tmp_path):
    saved_map(tmp_path, count=4, maximum=3)
    with pytest.raises(ValueError, match="every normalized record"):
        stage_text_map(tmp_path, pipeline)


def test_missing_record_page_is_refused(tmp_path):
    saved_map(tmp_path)
    (tmp_path / "pages/normalized/000002.html").unlink()
    with pytest.raises(ValueError, match="missing normalized page"):
        stage_text_map(tmp_path, pipeline)


def test_new_name_is_searchable_without_inventing_a_coordinate(tmp_path):
    saved_map(tmp_path)
    change_catalogue(tmp_path, "add")
    stage_text_map(tmp_path, pipeline)
    stage = tmp_path / "pages/text-map"
    page = (stage / "index.html").read_text()
    assert '"CultureMech:111111","Extra","normalized/111111.html"' in page
    assert "CultureMech:111111" not in (stage / "points.json").read_text()
