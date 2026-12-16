import json

import pytest

from culturemech.export.tree_index import NAMES, write_tree_index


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
    write_tree_index(list(originals.values()), tmp_path)

    def read(name):
        return json.loads((tmp_path / name).read_text())

    manifest = read("tree-groups.json")
    locations = read("tree-lookup.json")
    assert locations.keys() == originals.keys()
    assert manifest["count"] == len(originals)
    shards = [read(name) for name in NAMES[2:]]
    flat = [item for shard in shards for item in shard]
    for category in manifest["categories"]:
        start = category["start"]
        for id_, name, path in flat[start : start + category["count"]]:
            row = originals[id_]
            assert (name, path) == (row["name"], row["html_page"])
            assert category["id"] == (row["media_database"] or "Source catalogue unrecorded")
            assert [id_, name, path] in shards[locations[id_]]
    with pytest.raises(ValueError, match="Duplicate"):
        write_tree_index([*originals.values(), next(iter(originals.values()))], tmp_path)
