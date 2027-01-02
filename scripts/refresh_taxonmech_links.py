"""Rebuild the CultureMech destination list from a local TaxonMech checkout.

Run python scripts/refresh_taxonmech_links.py path/to/TaxonMech after updating
target organisms or changing the TaxonMech revision. Site builds use the saved list.
"""

import argparse
import gzip
import json
import re
import subprocess
from pathlib import Path

import yaml
from recipe_yaml import YAML_LOADER

ROOT = Path(__file__).resolve().parents[1]
REVISION = "92dfe9ce59df371f4a8025d0752f65c3038da5d6"
OUTPUT = ROOT / "src/culturemech/data/taxonmech_published_ids.txt"


def target_ids(roots: tuple[Path, ...]) -> set[str]:
    candidates = set()
    for root in roots:
        if not root.is_dir():
            raise FileNotFoundError(root)
        for path in root.rglob("*.yaml"):
            recipe = yaml.load(
                path.read_bytes(), Loader=YAML_LOADER
            )
            for organism in recipe.get("target_organisms") or []:
                identifier = (organism.get("term") or {}).get("id")
                if isinstance(identifier, str) and re.fullmatch(
                    r"NCBITaxon:[1-9][0-9]*", identifier
                ):
                    candidates.add(identifier)
    return candidates


def published_ids(repository: Path, revision: str, candidates: set[str]) -> set[str]:
    """Read the same detail buckets and record keys used by the TaxonMech viewer."""

    def read(filename: str) -> bytes:
        return subprocess.check_output(
            [
                "git",
                "--no-lazy-fetch",
                "-C",
                str(repository),
                "show",
                f"{revision}:pages/taxon-details/{filename}",
            ]
        )

    buckets = set(json.loads(read("index.json"))["buckets"])
    needed: dict[str, set[str]] = {}
    for identifier in candidates:
        bucket = f"{int(identifier.split(':')[1]) // 1000:04d}"
        if bucket in buckets:
            needed.setdefault(bucket, set()).add(identifier)
    published = set()
    for bucket, identifiers in sorted(needed.items()):
        records = json.loads(gzip.decompress(read(f"{bucket}.json.gz")))
        published.update(identifiers.intersection(records))
    return published


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "taxonmech", type=Path, help="local TaxonMech repository containing the pinned revision"
    )
    args = parser.parse_args()
    candidates = target_ids((ROOT / "data/normalized_yaml", ROOT / "data/merge_yaml/merged"))
    published = published_ids(args.taxonmech, REVISION, candidates)
    OUTPUT.write_text(
        f"# Published CultureMech target IDs from CultureBotAI/TaxonMech {REVISION}\n"
        "# Source: pages/taxon-details/ (viewer inventory and detail shards)\n"
        + "".join(f"{identifier}\n" for identifier in sorted(published)),
        encoding="utf-8",
    )
    print(f"{len(published)} published IDs among {len(candidates)} target IDs")


if __name__ == "__main__":
    main()
