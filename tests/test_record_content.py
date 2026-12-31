import json
import re
import shutil

import pytest

from culturemech import record_content
from culturemech.claw_facets.facets import verify
from culturemech.export.browser_export import BrowserExporter
from culturemech.record_content import COMPONENT, FACETS, PROFILE, content_vector
from culturemech.render_media_pages import make_env, write_index


def test_flattened_metadata_matches_detail_sections() -> None:
    assert content_vector({}) == "---"
    assert content_vector({"name": "Label", "original_name": "Label", "media_term": "old"}) == "---"
    record = {
        "name": "Label",
        "original_name": "Archive name",
        "media_term": {"term": {"id": "CAT:42"}},
        "curation_history": [{"action": "import"}, {"action": "review", "notes": "PMID:1234"}],
    }
    assert content_vector(record) == "+++"
    assert FACETS.matching({"original": "present", "citations": "present"})(content_vector(record))
    for notes, state in [("doi:10.1234/example", "+"), ("DOI: PMID:0", "-"), ("revised", "-")]:
        assert content_vector({"curation_history": [{"notes": notes}]}) == "--" + state
    assert not FACETS.matching({"original": "unassessed"})(content_vector(record))


@pytest.mark.parametrize(
    "history,state",
    [
        ("legacy", "?"),
        ([None], "?"),
        ([{"notes": []}], "?"),
        ([None, {"notes": "PMID:123"}], "+"),
        ([{"notes": "PMID:123"}, None], "+"),
        ([], "-"),
        ([{"notes": ""}], "-"),
    ],
)
def test_unreadable_provenance_retains_an_unassessed_state(history, state):
    assert content_vector({"curation_history": history}) == "--" + state


def test_normal_export_and_relocated_index_verify_the_release(tmp_path):
    assert re.fullmatch(r"[a-f0-9]{40}", verify(COMPONENT))
    output = tmp_path / "app" / "data.js"
    exporter = BrowserExporter(tmp_path)
    exporter.recipes = [
        {"id": "CultureMech:123456", "name": "Example", "_source_file": "example.yaml"}
    ]
    exporter.export(output)
    records = json.loads((output.parent / "recipes.json").read_text())
    assert records[0]["content_vector"] == "---"
    assert json.dumps(PROFILE) in output.read_text()
    for name in ("record-facets.js", "record-facets.css"):
        assert (output.parent / name).read_bytes() == (COMPONENT / name).read_bytes()
    index, details = tmp_path / "index", tmp_path / "records"
    index.mkdir()
    details.mkdir()
    rows = [{"medium": exporter.recipes[0], "slug": "123456"}]
    write_index(make_env(), index, details, rows, include_content_facets=True)
    html = (index / "index.html").read_text()
    assert "mech-content-strip" in html and "../records/123456.html" in html
    assert (index / "record-facets.css").read_bytes() == (
        COMPONENT / "record-facets.css"
    ).read_bytes()
    write_index(make_env(), details, details, rows)
    assert "mech-content-strip" not in (details / "index.html").read_text()


def test_corrupt_component_preserves_previous_publication(tmp_path, monkeypatch):
    component = tmp_path / "component"
    shutil.copytree(COMPONENT, component)
    (component / "record-facets.js").write_text("different bytes")
    monkeypatch.setattr(record_content, "COMPONENT", component)
    output = tmp_path / "app" / "data.js"
    output.parent.mkdir()
    previous = ("data.js", "recipes.json", "recipes.tsv", "record-facets.js", "record-facets.css")
    for name in previous:
        (output.parent / name).write_text("previous " + name)
    with pytest.raises(ValueError, match="pinned release"):
        BrowserExporter(tmp_path).export(output)
    assert {path.name: path.read_text() for path in output.parent.iterdir()} == {
        name: "previous " + name for name in previous
    }
