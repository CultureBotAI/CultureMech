import gzip
import json
import re
import shutil
import subprocess
from html import unescape
from pathlib import Path

import pytest
import yaml

import culturemech.render_media_pages as renderer
from culturemech.export.browser_export import BrowserExporter
from culturemech.export.tree_index import NAMES, write_tree_index
from culturemech.render_media_pages import render_pages


def test_browser_exports_all_declared_source_databases(tmp_path):
    exporter = BrowserExporter(tmp_path)
    exporter.recipes = [
        {
            "id": "CultureMech:000001",
            "name": "Test entry",
            "sources": [{"database": "First"}, {"database": "Second"}, {"database": "First"}],
        }
    ]
    exporter.export(tmp_path / "data.js")
    manifest = json.loads((tmp_path / "tree-groups.json").read_text())
    assert manifest["count"] == 1
    assert [(c["id"], c["count"]) for c in manifest["categories"]] == [("First", 1), ("Second", 1)]


def test_every_recipe_stays_addressable_across_categories_and_shards(tmp_path):
    originals = {
        f"CultureMech:{i:06}": {
            "id": f"CultureMech:{i:06}",
            "name": "Repeated label" if i % 2 else f"Label {i}",
            "media_database": "Source A" if i % 3 else None,
            "html_page": f"normalized/{i:06}.html",
        }
        for i in range(111)
    }
    explicit = {"CultureMech:000000": {"Source B", "Source C"}}
    write_tree_index(list(originals.values()), tmp_path, explicit)

    def read(name):
        return json.loads((tmp_path / name).read_text())

    manifest = read("tree-groups.json")
    locations = read("tree-lookup.json")
    assert locations.keys() == originals.keys()
    assert manifest["count"] == len(originals)
    shards = [read(name) for name in NAMES[2:]]
    flat = [item for shard in shards for item in shard]
    memberships = {}
    for category in manifest["categories"]:
        start = category["start"]
        for id_, name, path in flat[start : start + category["count"]]:
            row = originals[id_]
            assert (name, path) == (row["name"], row["html_page"])
            memberships.setdefault(id_, set()).add(category["id"])
            assert [id_, name, path] in shards[locations[id_]]
    for identifier, row in originals.items():
        assert memberships[identifier] == (
            explicit.get(identifier) or {row["media_database"] or "Source catalogue unrecorded"}
        )
    with pytest.raises(ValueError, match="Duplicate"):
        write_tree_index([*originals.values(), next(iter(originals.values()))], tmp_path, explicit)


@pytest.mark.parametrize("fields", [{}, {"id": None}, {"id": ""}, {"id": "  "}, {"id": 7}])
def test_invalid_recipe_id_is_rejected_before_sort_or_write(tmp_path, fields):
    row = {"name": "Repeated", "html_page": "normalized/000001.html", "media_database": None}
    with pytest.raises(ValueError, match="recipe identifier"):
        write_tree_index([{**row, "id": "CultureMech:000001"}, {**row, **fields}], tmp_path, {})
    assert not list(tmp_path.iterdir())


def test_duplicate_id_fails_before_any_output(tmp_path):
    row = {
        "id": "CultureMech:000001",
        "name": "A",
        "html_page": "normalized/000001.html",
        "media_database": None,
    }
    with pytest.raises(ValueError, match="Duplicate recipe identifier"):
        write_tree_index([row, {**row, "name": "B"}], tmp_path, {})
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "source,expected", [("  \t", "Source catalogue unrecorded"), ("  A  ", "A")]
)
def test_tree_trims_fallback_catalogue(tmp_path, source, expected):
    row = {
        "id": "CultureMech:000001",
        "name": "A",
        "html_page": "normalized/000001.html",
        "media_database": source,
    }
    write_tree_index([row], tmp_path, {})
    categories = json.loads((tmp_path / "tree-groups.json").read_text())["categories"]
    assert [(c["id"], c["label"]) for c in categories] == [(expected, expected)]


@pytest.mark.parametrize(
    "route",
    [
        "../000002.html",
        "normalized/../000002.html",
        "normalized/%2e%2e%2f000002.html",
        "normalized/%3000002.html",
        "normalized/000002.html?query",
        "normalized/000002.html#target",
        "/normalized/000002.html",
        "https://example.invalid/normalized/000002.html",
        "normalized\\000002.html",
        "normalized/000002.html\n",
        "normalized/000001.html",
        None,
    ],
)
def test_invalid_tree_route_preserves_the_previous_release(tmp_path, route):
    exporter = BrowserExporter(tmp_path)
    exporter.recipes = [
        {"id": "CultureMech:000001", "name": "A"},
        {"id": "CultureMech:000002", "name": "Z # ? % /"},
    ]
    rows = exporter.extract_browser_data()
    assert rows[1]["html_page"] == "normalized/000002.html"
    write_tree_index(rows, tmp_path, {})
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    rows[0]["name"] = "Changed"
    rows[1]["html_page"] = route
    with pytest.raises(ValueError, match="html_page"):
        write_tree_index(rows, tmp_path, {})
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before


def stage_recipe_site(tmp_path, recipes):
    """Publish a tiny ordinary browser export and matching normalized pages."""
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    for index, recipe in enumerate(recipes):
        (corpus / f"source # {index} %.yaml").write_text(yaml.safe_dump(recipe))
    site = tmp_path / "site"
    app = site / "app"
    app.mkdir(parents=True)
    source = Path(__file__).resolve().parents[1] / "app"
    for name in ("browser.html", "index.html", "tree.html", "tree.js", "schema.js"):
        shutil.copyfile(source / name, app / name)
    exporter = BrowserExporter(corpus)
    exporter.load_recipes()
    exporter.export(app / "data.js")
    pages = site / "pages/normalized"
    assert render_pages(yaml_dir=corpus, out_dir=pages, index_dir=pages) == 0
    return site


def test_staged_tree_routes_and_static_fallback(tmp_path):
    name = "A/B #1? 50% + salt & water"
    identifier = "CultureMech:000042"
    site = stage_recipe_site(tmp_path, [{"id": identifier, "name": name}])
    app = site / "app"
    location = json.loads((app / "tree-lookup.json").read_text())[identifier]
    rows = json.loads((app / f"tree-rows-{location:02d}.json").read_text())
    assert rows == [[identifier, name, "normalized/000042.html"]]
    detail = site / "pages" / rows[0][2]
    assert name in unescape(detail.read_text())
    tree = (app / "tree.html").read_text()
    fallback = re.search(r'<noscript>.*?href="([^"]+)"', tree, re.S)
    assert fallback and fallback[1] == "../pages/normalized/index.html"
    index = app / fallback[1]
    assert name in unescape(index.read_text())
    assert f'href="{detail.name}"' in index.read_text()
    for page in ("browser.html", "index.html"):
        assert '<a href="tree.html">Recipe Tree</a>' in (app / page).read_text()


def test_tree_adapter_with_staged_export(tmp_path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is required to exercise the tree adapter")
    site = stage_recipe_site(tmp_path, [{"id": "CultureMech:000042", "name": "Example"}])
    subprocess.run(
        [node, "--test", Path(__file__).with_name("test_tree_adapter.js")],
        cwd=site / "app",
        check=True,
    )


def stage_taxon_site(tmp_path):
    from scripts.refresh_taxonmech_links import published_ids

    # Exercise membership in the same kind of detail shards that the viewer opens.
    repo = tmp_path / "TaxonMech"
    details = repo / "pages/taxon-details"
    details.mkdir(parents=True)
    records = {
        "0000": {"NCBITaxon:562": {"label": "First record", "html": "<p>First</p>"}},
        "0556": {"NCBITaxon:556484": {"label": "Later record", "html": "<p>Later</p>"}},
    }
    (details / "index.json").write_text(json.dumps({"buckets": list(records)}))
    for bucket, rows in records.items():
        (details / f"{bucket}.json.gz").write_bytes(gzip.compress(json.dumps(rows).encode()))
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "pages"], check=True)
    tree = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
    candidates = {"NCBITaxon:42", "NCBITaxon:3046", "NCBITaxon:556484", "NCBITaxon:562"}
    published = published_ids(repo, tree, candidates)
    assert published == {"NCBITaxon:556484", "NCBITaxon:562"}
    snapshot = tmp_path / "published.txt"
    snapshot.write_text("\n".join(sorted(published)) + "\n")

    recipes = [
        {
            "id": "CultureMech:000001",
            "name": "Known",
            "media_term": {"term": {"id": "DSMZ:1"}},
            "target_organisms": [
                {"preferred_term": "Known label", "term": {"id": "NCBITaxon:562"}}
            ],
        },
        {
            "id": "CultureMech:000002",
            "name": "Search",
            "target_organisms": [
                {"preferred_term": "A/B & C+#?", "gtdb_term": {"id": "GTDB:other"}}
            ],
        },
        {
            "id": "CultureMech:000003",
            "name": "Mixed",
            "target_organisms": [
                {"preferred_term": "Other", "term": {"id": "NCBITaxon:3046"}},
                {"term": {"id": "NCBITaxon:556484"}},
                {"term": {"id": "NCBITaxon:562"}},
            ],
        },
        {
            "id": "CultureMech:000004",
            "name": "Identifier",
            "target_organisms": [{"term": {"id": "NCBITaxon:42"}}],
        },
        {
            "id": "CultureMech:000005",
            "name": "Second",
            "target_organisms": [
                {"preferred_term": "  ", "term": {"id": "NCBITaxon:3046"}},
                {"preferred_term": " Label only "},
            ],
        },
        {
            "id": "CultureMech:000006",
            "name": "Absent",
            "target_organisms": [
                {"preferred_term": "Absent taxon", "term": {"id": "NCBITaxon:3046"}}
            ],
        },
        {"id": "CultureMech:000007", "name": "No organisms"},
    ]
    base = "https://culturebotai.github.io/TaxonMech/pages/"
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(renderer, "TAXONMECH_IDS", snapshot)
        site = stage_recipe_site(tmp_path, recipes)
    return site, {
        "000001": base + "taxon.html?id=NCBITaxon%3A562",
        "000002": base + "browse.html?q=A%2FB%20%26%20C%2B%23%3F",
        "000003": base + "taxon.html?id=NCBITaxon%3A556484",
        "000004": None,
        "000005": base + "browse.html?q=Label%20only",
        "000006": base + "browse.html?q=Absent%20taxon",
        "000007": None,
    }


@pytest.mark.parametrize("surface", ["page", "card"])
def test_cross_mech_links_use_working_routes_and_encode_names_once(tmp_path, surface):
    from bs4 import BeautifulSoup

    name = "A/B & C+#? 50% Δ"
    site = stage_recipe_site(
        tmp_path,
        [
            {
                "id": "CultureMech:000001",
                "name": "Different medium",
                "ingredients": [{"preferred_term": name, "term": {"id": "CHEBI:1"}}],
                "target_organisms": [{"preferred_term": "Group & co"}],
            },
            {"id": "CultureMech:000002", "name": "No search terms"},
        ],
    )
    host = "https://culturebotai.github.io/"
    encoded = "A%2FB%20%26%20C%2B%23%3F%2050%25%20%CE%94"
    mim = host + "MediaIngredientMech/browser.html?q=" + encoded
    cmm = host + "CMMMech/pages/browse.html?q=" + encoded
    community = host + "CommunityMech/browser.html?q=Group%20%26%20co"
    taxon = host + "TaxonMech/pages/browse.html?q=Group%20%26%20co"

    if surface == "page":
        links = {}
        for slug in ("000001", "000002"):
            html = (site / "pages/normalized" / f"{slug}.html").read_text()
            page = BeautifulSoup(html, "html.parser")
            links[slug] = [
                (a["href"], a.get_text(strip=True))
                for a in page.select("a[href]")
                if "culturebotai.github.io/" in a["href"] and a["href"] != host + "mechs/"
            ]
        expected = [mim, cmm, taxon, mim, cmm]
    else:
        node = shutil.which("node")
        if node is None:
            pytest.skip("Node.js is required to exercise browser result links")
        script = Path(__file__).with_name("test_browser_taxon.js")
        links = json.loads(subprocess.check_output([node, script, "--all"], cwd=site / "app"))
        expected = [mim, taxon, community]

    assert links["000002"] == []
    assert sorted(url for url, _ in links["000001"]) == sorted(expected)
    for url, label in links["000001"]:
        project = url.removeprefix(host).split("/")[0]
        assert label.startswith(f"Search {project}")
