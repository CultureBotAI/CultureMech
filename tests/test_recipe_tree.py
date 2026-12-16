import json

import pytest

from culturemech.export.browser_export import BrowserExporter
from culturemech.export.tree_index import NAMES, write_tree_index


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
