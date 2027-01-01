"""A compact, paged index of the public browser's recipe IDs and source catalogues."""

import json
import re
from collections import defaultdict
from pathlib import Path

SHARDS = 32
NAMES = (
    "tree-groups.json",
    "tree-lookup.json",
    *(f"tree-rows-{i:02d}.json" for i in range(SHARDS)),
)


def write_tree_index(
    rows: list[dict], directory: Path, explicit_sources: dict[str, set[str]]
) -> None:
    def write(name: str, value: object) -> None:
        (directory / name).write_text(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    memberships = defaultdict(list)
    identifiers = set()
    for row in rows:
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("Missing or blank recipe identifier in tree")
        if identifier in identifiers:
            raise ValueError(f"Duplicate recipe identifier in tree: {identifier}")
        route = row.get("html_page")
        match = (
            re.fullmatch(r"normalized/([0-9]{6})\.html", route) if isinstance(route, str) else None
        )
        if not match or identifier != f"CultureMech:{match[1]}":
            raise ValueError(f"Invalid html_page for recipe {identifier}")
        identifiers.add(identifier)
    for row in sorted(rows, key=lambda row: (row["name"].casefold(), row["id"])):
        identifier = row["id"]
        sources = explicit_sources.get(identifier) or {
            (row["media_database"] or "").strip() or "Source catalogue unrecorded"
        }
        for source in sources:
            memberships[source].append([identifier, row["name"], row["html_page"]])
    total_memberships = sum(len(members) for members in memberships.values())
    shard_size = max(1, (total_memberships + SHARDS - 1) // SHARDS)
    categories = []
    locations = {}
    values = []
    for catalogue, members in sorted(memberships.items()):
        start = len(values)
        for member in members:
            locations.setdefault(member[0], len(values) // shard_size)
            values.append(member)
        categories.append(
            {"id": catalogue, "label": catalogue, "start": start, "count": len(values) - start}
        )
    write(
        "tree-groups.json",
        {"count": len(identifiers), "categories": categories, "shardSize": shard_size},
    )
    write("tree-lookup.json", locations)
    for i in range(SHARDS):
        write(f"tree-rows-{i:02d}.json", values[i * shard_size : (i + 1) * shard_size])
