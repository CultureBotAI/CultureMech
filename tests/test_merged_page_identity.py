"""The normalized recipe owns its ID even when a merged view shares its slug."""

from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from culturemech.render_media_pages import DEFAULT_YAML_DIR, REPO_ROOT, render_pages


def html(path: Path) -> BeautifulSoup:
    return BeautifulSoup(path.read_text(), "html.parser")


@pytest.mark.parametrize(
    "filename, primary, sources",
    [
        ("3n_bbm_v", "000039", {"000039"}),
        ("dethiosulfovibrio_peptidovorans_medium__d1ce302a", "006487", {"006487", "001923"}),
    ],
)
def test_merged_view_names_its_sources_without_claiming_a_recipe_id(
    tmp_path, filename, primary, sources
):
    media = tmp_path / "pages/media"
    assert (
        render_pages(
            source_files=[DEFAULT_YAML_DIR / f"{filename}.yaml"],
            out_dir=media,
            index_dir=media.parent,
        )
        == 0
    )
    page = html(media / f"{primary}.html")
    for heading in (page.title, page.h1):
        assert f"Merged view of {len(sources)} normalized record" in heading.text
        assert "CultureMech:" not in heading.text
    assert "CultureMech:" not in page.nav.text
    assert not page.header.select_one(".curie")
    link = page.header.select_one(f'a[href$="/normalized/{primary}.html"]')
    assert link.text == f"CultureMech:{primary}"
    assert page.header.select_one('a[href="#provenance"]')
    assert len(page.select("#provenance > ul > li")) == len(sources)
    for number in sources - {primary}:
        assert page.select_one(f'#provenance > ul a[href$="/normalized/{number}.html"]')


def test_same_slug_keeps_both_urls_but_only_normalized_page_owns_id(tmp_path):
    pages = tmp_path / "pages"
    normalized = pages / "normalized"
    source = REPO_ROOT / "data/normalized_yaml/algae/3n_bbm_v.yaml"
    assert render_pages(source_files=[source], out_dir=normalized, index_dir=normalized) == 0
    assert (
        render_pages(
            source_files=[DEFAULT_YAML_DIR / "3n_bbm_v.yaml"],
            out_dir=pages / "media",
            index_dir=pages,
        )
        == 0
    )
    recipe = html(normalized / "000039.html")
    assert "CultureMech:000039" in recipe.title.text
    assert recipe.header.select_one(".curie").text == "CultureMech:000039"
    assert "Merged view" not in recipe.header.text
    first = html(normalized / "index.html")
    second = html(pages / "index.html")
    for index, label in ((first, "Normalized"), (second, "Merged")):
        assert label in index.title.text and label in index.h1.text
    assert first.select_one('a[href="000039.html"]').text == "CultureMech:000039"
    assert second.select_one('a[href="media/000039.html"]').text == "3n_bbm_v"
    assert second.select_one('a[href$="/normalized/000039.html"]').text == "CultureMech:000039"
