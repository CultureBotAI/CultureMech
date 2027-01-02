from pathlib import Path

import yaml
from click.testing import CliRunner

import culturemech.render_media_pages as renderer
from culturemech.cli import cli
from culturemech.render_media_pages import render_pages, safe_mermaid


def _write_recipe(
    path: Path,
    *,
    recipe_id: str,
    name: str,
    category: str = "bacterial",
    ingredients: list[dict] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(
            {
                "id": recipe_id,
                "name": name,
                "category": category,
                "physical_state": "LIQUID",
                "ingredients": ingredients or [],
            },
            sort_keys=False,
        )
    )


def test_wrap_opportunities_preserve_labels_and_url_text(tmp_path):
    url = "https://example.org/" + "x" * 80 + "?a=1&b=2"
    escaped_url = url.replace("&", "&amp;")
    source = tmp_path / "sample.yaml"
    source.write_text(
        yaml.safe_dump(
            {
                "id": "CultureMech:123456",
                "name": "two_words",
                "notes": f"Source <note> {url}",
                "datasets": [
                    {"title": "Archive", "url": url},
                    {"accession": "ArchiveID", "url": url},
                ],
            }
        )
    )
    pages = tmp_path / "pages"
    assert render_pages(source_files=[source], out_dir=pages, index_dir=pages) == 0
    html = (pages / "123456.html").read_text()
    assert "<h1>two_<wbr>words</h1>" in html
    address = f'<span class="web-address">{escaped_url}</span>'
    assert f"Source &lt;note&gt; {address}" in html
    assert f'rel="nofollow noreferrer">{address}</a>' in html
    assert f'href="{escaped_url}" rel="nofollow noreferrer">ArchiveID</a>' in html
    assert '<div class="table-scroll">\n<table class="datasets">' in html


def test_merged_view_wraps_the_name_and_escapes_it_once(tmp_path):
    source = tmp_path / "source.yaml"
    source.write_text(
        yaml.safe_dump(
            {"id": "CultureMech:123456", "name": "A_B & C", "merged_from": ["test_source"]}
        )
    )
    pages = tmp_path / "pages"
    assert render_pages(source_files=[source], out_dir=pages, index_dir=pages) == 0
    html = (pages / "123456.html").read_text()
    assert "<h1>Merged view of 1 normalized record — A_<wbr>B &amp; C</h1>" in html
    assert "<title>Merged view of 1 normalized record — A_B &amp; C — CultureMech</title>" in html


def test_safe_mermaid_keeps_graph_source_as_text() -> None:
    rendered = str(safe_mermaid("graph TD; A[</pre><script>alert(1)</script>]"))

    assert "<script>" not in rendered
    assert "&lt;/pre&gt;&lt;script&gt;" in rendered
    assert rendered.startswith('<pre class="mermaid">')


def test_index_autoescapes_imported_values(tmp_path: Path) -> None:
    source = tmp_path / "source" / "hostile.yaml"
    _write_recipe(
        source,
        recipe_id='CultureMech:000001"><img src=x onerror=alert(1)>',
        name="</a><script>alert(2)</script>",
        category="<svg onload=alert(3)>",
        ingredients=[
            {
                "preferred_term": '<img src=x onerror="alert(4)"> &lt;script&gt;',
                "notes": "</td><script>alert(5)</script>",
            }
        ],
    )
    pages = tmp_path / "site" / "media"
    index = tmp_path / "site"

    assert render_pages(source_files=[source], out_dir=pages, index_dir=index) == 0

    html = (index / "index.html").read_text()
    assert "<script>alert" not in html
    assert "<svg" not in html
    assert "<img" not in html
    assert "&lt;/a&gt;&lt;script&gt;" in html
    assert "Content-Security-Policy" in html

    page = next(pages.glob("*.html")).read_text()
    assert "<script>alert" not in page
    assert "<img src=x" not in page
    assert 'onerror="alert(4)"' not in page
    assert "&amp;lt;script&amp;gt;" in page


def test_render_pages_preserves_valid_mermaid_as_escaped_text(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "source" / "recipe.yaml"
    _write_recipe(source, recipe_id="CultureMech:000006", name="Graph record")
    monkeypatch.setattr(
        renderer,
        "build_ingredient_composition_graph",
        lambda _medium: "```mermaid\ngraph TD; A[water] --> B[salt]\n```",
    )
    pages = tmp_path / "site" / "media"

    assert render_pages(source_files=[source], out_dir=pages, index_dir=tmp_path / "site") == 0

    page = (pages / "000006.html").read_text()
    assert '<pre class="mermaid">' in page
    assert "graph TD; A[water] --&gt; B[salt]" in page
    assert '<script type="module" src="../mermaid-init.js"></script>' in page


def test_render_pages_sanitizes_id_before_building_output_path(tmp_path: Path) -> None:
    source = tmp_path / "source" / "recipe.yaml"
    _write_recipe(
        source,
        recipe_id="CultureMech:../../outside",
        name="Path traversal record",
    )
    pages = tmp_path / "site" / "media"

    assert render_pages(source_files=[source], out_dir=pages, index_dir=tmp_path / "site") == 0

    assert not (tmp_path / "outside.html").exists()
    assert [path.name for path in pages.glob("*.html")] == ["outside.html"]


def test_single_file_render_selects_the_requested_file(tmp_path: Path) -> None:
    source_dir = tmp_path / "source"
    first = source_dir / "aaa.yaml"
    requested = source_dir / "zzz.yaml"
    _write_recipe(first, recipe_id="CultureMech:000001", name="Wrong record")
    _write_recipe(requested, recipe_id="CultureMech:000002", name="Requested record")
    site = tmp_path / "single"

    assert render_pages(source_files=[requested], out_dir=site, index_dir=site) == 0

    assert (site / "000002.html").is_file()
    assert not (site / "000001.html").exists()
    assert 'href="000002.html"' in (site / "index.html").read_text()
    page = (site / "000002.html").read_text()
    assert 'href="style.css"' in page
    assert 'href="index.html"' in page


def test_nested_page_layout_uses_relative_links(tmp_path: Path) -> None:
    source = tmp_path / "source.yaml"
    _write_recipe(source, recipe_id="CultureMech:000003", name="Nested record")
    index = tmp_path / "site"
    pages = index / "media"

    assert render_pages(source_files=[source], out_dir=pages, index_dir=index) == 0

    assert 'href="media/000003.html"' in (index / "index.html").read_text()
    page = (pages / "000003.html").read_text()
    assert 'href="../style.css"' in page
    assert 'href="../index.html"' in page
    assert 'src="../mermaid-init.js"' not in page  # no graph, so no script needed


def test_click_render_uses_the_shared_renderer(tmp_path: Path) -> None:
    source = tmp_path / "recipe.yaml"
    _write_recipe(source, recipe_id="CultureMech:000004", name="CLI record")
    site = tmp_path / "site"

    result = CliRunner().invoke(
        cli,
        [
            "render",
            "--file",
            str(source),
            "--output-dir",
            str(site / "media"),
            "--index-dir",
            str(site),
        ],
    )

    assert result.exit_code == 0, result.output
    assert (site / "media" / "000004.html").is_file()
    assert (site / "index.html").is_file()


def test_overview_only_appears_when_it_has_rows(tmp_path):
    from bs4 import BeautifulSoup

    from tests.test_recipe_tree import stage_recipe_site

    site = stage_recipe_site(
        tmp_path,
        [
            {
                "id": "CultureMech:007500",
                "name": "869",
                "ingredients": [{"preferred_term": "Daigo's Artificial Seawater"}],
            },
            {"id": "CultureMech:000002", "name": "Notes only", "notes": "Keep this note"},
        ],
    )
    pages = site / "pages/normalized"
    empty = BeautifulSoup((pages / "007500.html").read_text(), "html.parser")
    assert empty.select_one("#overview") is None
    assert "Daigo's Artificial Seawater" in empty.select_one("#ingredients").get_text()
    populated = BeautifulSoup((pages / "000002.html").read_text(), "html.parser")
    assert populated.select_one("#overview dd").get_text(strip=True) == "Keep this note"


def test_rendered_taxon_links_require_a_published_id(tmp_path):
    from tests.test_recipe_tree import stage_taxon_site

    site, expected = stage_taxon_site(tmp_path)
    for slug, url in expected.items():
        page = (site / "pages/normalized" / f"{slug}.html").read_text()
        if url is None:
            assert "TaxonMech/pages/" not in page
        else:
            assert page.count("TaxonMech/pages/") == 1
            assert f'href="{url}" rel="noreferrer">TaxonMech</a>' in page


def test_refreshing_published_taxa_rebuilds_existing_page(tmp_path, monkeypatch):
    snapshot = tmp_path / "published.txt"
    monkeypatch.setattr(renderer, "TAXONMECH_IDS", snapshot)
    source = tmp_path / "record.yaml"
    source.write_text(
        yaml.safe_dump(
            {
                "id": "CultureMech:000003",
                "name": "Example",
                "target_organisms": [
                    {"preferred_term": "Organism", "term": {"id": "NCBITaxon:562"}}
                ],
            }
        )
    )
    pages = tmp_path / "pages"
    assert render_pages(source_files=[source], out_dir=pages, index_dir=pages) == 0
    detail = pages / "000003.html"
    assert "TaxonMech/pages/" not in detail.read_text()
    snapshot.write_text("NCBITaxon:562\n")
    assert render_pages(source_files=[source], out_dir=pages, index_dir=pages) == 0
    assert "TaxonMech/pages/taxon.html?id=NCBITaxon%3A562" in detail.read_text()


def test_merged_page_links_only_verified_source_observations_and_refreshes(tmp_path, monkeypatch):
    source = tmp_path / "source.yaml"
    merged = tmp_path / "merged.yaml"
    merged.write_text(
        "id: CultureMech:900001\nname: Merged\nmerged_from: [source, ambiguous, stale]\n"
    )
    source.write_text("id: CultureMech:900002\ntarget_organisms: [{preferred_term: Example}]\n")
    stale = tmp_path / "stale.yaml"
    stale.write_text("id: CultureMech:900099\ntarget_organisms: [{preferred_term: Other}]\n")
    monkeypatch.setattr(
        renderer,
        "normalized_source_index",
        lambda: {
            "source": "CultureMech:900002",
            "stale": "CultureMech:900003",
        },
    )
    monkeypatch.setattr(
        renderer,
        "normalized_records",
        lambda root: {
            "CultureMech:900002": str(source),
            "CultureMech:900003": str(stale),
        },
    )
    env = renderer.make_env()
    args = env, merged, tmp_path, tmp_path, "same-build"
    status, doc, slug = renderer.render_one(*args)
    assert status == "rendered" and "target_organisms" not in doc
    page = tmp_path / f"{slug}.html"
    html = page.read_text()
    assert "900002.html#target-organisms" in html
    assert "900003.html#target-organisms" not in html
    assert "No target organisms are recorded." not in html
    assert "Source records" in html
    assert renderer.render_one(*args)[0] == "skipped"
    source.write_text("id: CultureMech:900002\n")
    assert renderer.render_one(*args)[0] == "rendered"
    assert "900002.html#target-organisms" not in page.read_text()
    assert "No target organisms are recorded." in page.read_text()
