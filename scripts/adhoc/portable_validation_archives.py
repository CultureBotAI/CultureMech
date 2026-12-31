"""CultureMech queue 13, 2026-12-31. Make portable March validation archives.

Read only the eight pinned Git blobs and their corresponding checkout files.
Default to verification. Use --plan for a dry run and --apply to remove only
the prefix before data/normalized_yaml/. Run 'initial' before 'remaining'.
Diagnostics contain counts and archive names only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "e061356adc3f5681c1786643df2f79058c6ad9af"
DIRECTORY = Path("reports/archive")
STEMS = ("validation_20260316", "validation_corrected_20260316", "validation_final_20260316")
START = "data/normalized_yaml/"
ROWS = 15_449


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def original(path: Path) -> bytes:
    return subprocess.check_output(["git", "show", f"{BASE}:{path.as_posix()}"], cwd=ROOT)


def paths(data: bytes, suffix: str) -> list[str]:
    if suffix == ".json":
        return [item["path"] for item in json.loads(data)]
    reader = csv.reader(io.StringIO(data.decode()), delimiter="\t", quoting=csv.QUOTE_NONE)
    require(next(reader)[-1] == "File Path", "Unexpected TSV header")
    return [row[-1] for row in reader]


def check_set(stem: str, mode: str) -> None:
    extensions = (".json", ".tsv") if stem == STEMS[-1] else (".json", ".tsv", ".md")
    expected = {}
    changes = []
    prefix = None
    for ext in extensions:
        path = DIRECTORY / (stem + ext)
        target = ROOT / path
        require(target.is_file() and not target.is_symlink(), "Expected regular file")
        source = original(path)
        if prefix is None:
            first = json.loads(source)[0]["path"]
            directory, separator, _ = first.partition(START)
            require(
                directory.startswith("/Users/") and directory.endswith("/") and bool(separator),
                "Unexpected path layout",
            )
            prefix = directory.encode()
        marker = prefix + START.encode()
        count = 20 if ext == ".md" else ROWS
        require(
            source.count(marker) == source.count(b"/Users/") == count, "Unexpected prefix count"
        )
        cleaned = source.replace(marker, START.encode())
        require(len(source) - len(cleaned) == count * len(prefix), "Unexpected byte count")
        require(b"/Users/" not in cleaned, "Residual home prefix")
        if ext == ".md":
            require(len(cleaned.splitlines()) == len(source.splitlines()), "Line count changed")
        else:
            before, after = paths(source, ext), paths(cleaned, ext)
            require(
                len(after) == len(set(after)) == len(before) == ROWS, "Row or unique path count"
            )
            require(
                all(
                    n.startswith(START) and o == prefix.decode() + n
                    for o, n in zip(before, after, strict=True)
                ),
                "Unexpected path edit",
            )
            expected[ext] = set(after)
            if ext == ".json":
                for row, old in zip(json.loads(cleaned), json.loads(source), strict=True):
                    require(old == dict(row, path=old["path"]), "Non-path JSON data changed")
            else:
                for old, new in zip(source.splitlines(), cleaned.splitlines(), strict=True):
                    require(
                        old.rpartition(b"\t")[0] == new.rpartition(b"\t")[0],
                        "Non-path TSV data changed",
                    )
        changes.append((target, source, cleaned, count))
    require(expected[".json"] == expected[".tsv"], "JSON and TSV path sets differ")
    for target, source, cleaned, _ in changes:
        wanted = cleaned if mode == "verify" else source
        require(target.read_bytes() == wanted, "Unexpected checkout bytes for " + target.name)
    for target, source, cleaned, count in changes:
        if mode == "apply":
            target.write_bytes(cleaned)
        if mode != "plan":
            require(target.read_bytes() == cleaned, "Byte mismatch for " + target.name)
        print(mode, target.name, count, hashlib.sha256(source).hexdigest())
    print(stem, ROWS, "unique paths agree in both formats")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sets", choices=("initial", "remaining", "all"))
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--plan", action="store_true")
    actions.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.apply and args.sets == "all":
        parser.error("Apply initial and remaining separately")
    mode = "apply" if args.apply else "plan" if args.plan else "verify"
    if args.sets == "remaining" and args.apply:
        check_set(STEMS[0], "verify")
    selected = {"initial": STEMS[:1], "remaining": STEMS[1:], "all": STEMS}
    for stem in selected[args.sets]:
        check_set(stem, mode)


if __name__ == "__main__":
    main()
