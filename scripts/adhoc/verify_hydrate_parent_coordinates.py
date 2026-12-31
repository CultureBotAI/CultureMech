"""Check MIM #2029 against the accepted v3 inventory and native source blobs (2026-12-11).

Emit material identifiers, counts and provenance hashes. The one-case mode
uses the same native coordinate checks as the six-case verification.
"""

import argparse
import csv
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASE = "fd895f2796a1f424f3bdedd546f6172576790e8d"
TABLE = "13fb54900815c5e490ce77f79b2f4cbc9f5d441b5ef66083e7ab014ea129ac00"
SULFITE = ("MIM:0001827", "CHEBI:86477", "mim_exact")
CITRATE = ("MIM:0002928", "CHEBI:53258", "local_fallback")
LABELS = {
    "Na2SO3 x 5 H2O": SULFITE,
    "Trisodium citrate x 3 H2O": CITRATE,
    "Trisodium citrate・3H2O": CITRATE,
}
COORDINATES = {
    ("CultureMech:000812", "ingredients", 12): "Na2SO3 x 5 H2O",
    ("CultureMech:012034", "composition", 2): "Na2SO3 x 5 H2O",
    ("CultureMech:002283", "solutions/0/composition", 1): "Trisodium citrate x 3 H2O",
    ("CultureMech:007707", "ingredients", 5): "Trisodium citrate・3H2O",
    ("CultureMech:007708", "ingredients", 5): "Trisodium citrate・3H2O",
    ("CultureMech:014104", "composition", 1): "Trisodium citrate x 3 H2O",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(root, path):
    name = Path(path)
    if name.is_absolute() or ".." in name.parts:
        raise ValueError("Invalid source path")
    return subprocess.check_output(
        ["git", "-C", str(root), "show", f"{BASE}:data/normalized_yaml/{name.as_posix()}"]
    )


def verify(source, root, canary=False):
    wanted = dict([next(iter(COORDINATES.items()))]) if canary else COORDINATES
    results = {}
    counts = Counter()
    digest = hashlib.sha256()

    def lines(stream):
        for line in stream:
            digest.update(line)
            yield line.decode()

    previous = csv.field_size_limit(1 << 30)
    try:
        with source.open("rb") as stream:
            for row in csv.DictReader(lines(stream), delimiter="\t"):
                label = row["preferred_term"]
                if label not in LABELS:
                    continue
                key = (row["recipe_id"], row["component_field"], int(row["component_index"]))
                if canary and key not in wanted:
                    continue
                if key in results or wanted.get(key) != label or row["change_action"]:
                    raise ValueError("Unexpected, duplicated or variant source coordinate")
                owner, parent, route = LABELS[label]
                if (
                    row["resolved_identifier"],
                    row["resolution_source"],
                    row["local_identifier"],
                ) != (parent, route, parent):
                    raise ValueError("Historical parent assertion changed")
                raw = git_blob(root, row["source_path"])
                record = yaml.safe_load(raw)
                if record["id"] != key[0]:
                    raise ValueError("Source owner changed")
                descriptor = record
                for part in (*key[1].split("/"), str(key[2])):
                    descriptor = (
                        descriptor[int(part)] if isinstance(descriptor, list) else descriptor[part]
                    )
                serialized = json.dumps(
                    descriptor, ensure_ascii=False, sort_keys=True, separators=(",", ":")
                )
                if (serialized, descriptor["preferred_term"]) != (row["ingredient_json"], label):
                    raise ValueError(
                        f"Source descriptor differs at {key}: "
                        f"same_json={serialized == row['ingredient_json']}, "
                        f"same_label={descriptor['preferred_term'] == label}, "
                        f"term_id={descriptor['term']['id']!r}, expected_parent={parent!r}"
                    )
                results[key] = {
                    "coordinate": list(key),
                    "owner_under_review": owner,
                    "nonexact_parent": parent,
                    "original_material_identifier": descriptor["term"]["id"],
                    "source_route": route,
                    "source_blob_sha256": sha(raw),
                    "descriptor_sha256": sha(serialized.encode()),
                }
                counts[owner] += 1
    finally:
        csv.field_size_limit(previous)
    if digest.hexdigest() != TABLE or set(results) != set(wanted):
        raise ValueError("Incomplete coordinate set or incorrect source TSV")
    return {
        "status": "VERIFIED_SOURCE_COORDINATES",
        "source_table_sha256": TABLE,
        "source_revision": BASE,
        "counts_by_mim_owner_under_review": dict(counts),
        "positions": [results[k] for k in sorted(results)],
        "replacement_endpoint_approved": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--occurrences", type=Path, required=True)
    parser.add_argument("--culturemech", type=Path, default=ROOT)
    parser.add_argument("--canary", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify(args.occurrences, args.culturemech, args.canary), indent=2))
