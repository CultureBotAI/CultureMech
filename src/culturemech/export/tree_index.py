"""A compact, paged index of the public browser's recipe IDs and source catalogues."""

import json
from itertools import groupby
from pathlib import Path

SHARDS = 32
NAMES = (
    "tree-groups.json",
    "tree-lookup.json",
    *(f"tree-rows-{i:02d}.json" for i in range(SHARDS)),
)


def write_tree_index(rows: list[dict], directory: Path) -> None:
    def write(name: str, value: object) -> None:
        (directory / name).write_text(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    def source(row: dict) -> str:
        return row["media_database"] or "Source catalogue unrecorded"

    ordered = sorted(rows, key=lambda row: (source(row), row["name"].casefold(), row["id"]))
    shard_size = max(1, (len(ordered) + SHARDS - 1) // SHARDS)
    categories = []
    locations = {}
    values = []
    for catalogue, memberships in groupby(ordered, source):
        start = len(values)
        for row in memberships:
            if row["id"] in locations:
                raise ValueError(f"Duplicate recipe identifier in tree: {row['id']}")
            locations[row["id"]] = len(values) // shard_size
            values.append([row["id"], row["name"], row["html_page"]])
        categories.append(
            {"id": catalogue, "label": catalogue, "start": start, "count": len(values) - start}
        )
    write(
        "tree-groups.json",
        {"count": len(values), "categories": categories, "shardSize": shard_size},
    )
    write("tree-lookup.json", locations)
    for i in range(SHARDS):
        write(f"tree-rows-{i:02d}.json", values[i * shard_size : (i + 1) * shard_size])
