"""CultureMech #687, #865 and #866, 2026-12-31. Compare packaged and proposed MIM label indexes.

Reads an unsigned CSV and the exact historical MIM mention and case ledgers.
Outputs private diagnostics only. Never refresh the package or assign graph IDs here.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

from culturemech.ingredients import mim_label_index
from culturemech.ingredients.mim_label_index import (
    INDEX_HEADER,
    LabelIndexError,
    MIMLabelIndex,
)

CANDIDATE = "67b00f367594c4ad5c113915ca0148b821740c3bcb61e501614a9a3681f7ab69"
PACKAGED = "4765c45d026f7f8e83e056043efb16f8f736e1a871eb168b151092ca2c934ae5"
REFERENCES = "4b91d88ea16e508469599209bcf01d072c968d05e4d5cd289666d6522a283669"
MENTIONS = "836e0b9e4cc13f6f3cbd997fe081830f5236c90002e72327cd8a5c299a1dc9f7"
PILOT = "d52cefd9b3919a1fc69f49d6a9470d9c5751f457d881d179776bb56bd63d39e7"
RESOLVER = "7f6355e755ac37d591f0ee1c4f98d388afb132d4edfe727f7699f571870d7648"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, expected):
    require(path.is_file() and not path.is_symlink(), f"Bad input: {path.name}")
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f"Changed input: {path.name}")
    return raw


def preview(data):
    """Retain every owner in row order. Reuse all native v1 checks and decisions."""
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    header = (*INDEX_HEADER, "mim_id")
    require(tuple(next(reader, ())) == header, "Expected the stable-ID preview header")
    projection = io.StringIO(newline="")
    writer = csv.writer(projection)
    writer.writerow(INDEX_HEADER)
    owners = []
    records = {}
    for number, row in enumerate(reader, 2):
        require(len(row) == len(header), f"Bad field count at row {number}")
        owner = row[-1]
        require(
            re.fullmatch(r"MIM:[0-9]{7}", owner) and owner != "MIM:0000000",
            f"Invalid MIM ID at row {number}",
        )
        fields = dict(zip(header, row, strict=True))
        record = tuple(
            fields[k] for k in ("identifier", "preferred_term", "ontology_id", "mapping_status")
        )
        require(records.setdefault(owner, record) == record, f"Conflicting record for {owner}")
        owners.append(owner)
        writer.writerow(row[:-1])
    index = MIMLabelIndex.from_csv_bytes(projection.getvalue().encode())
    require(len(index.rows) == len(owners), "Lost label rows")
    return index, owners


def read_tsv(data):
    return csv.DictReader(
        io.TextIOWrapper(io.BytesIO(data), encoding="utf-8", newline=""), delimiter="\t"
    )


def old_answer(decision):
    """Match all grounding columns written by ingredient_occurrences.py."""
    return {
        "preferred_term": decision.query_label,
        "resolved_identifier": decision.identifier,
        "resolution_source": decision.resolution_source.value,
        "local_identifier": decision.local_identifier,
        "source_compound_id": decision.source_compound_id,
        "mim_preferred_term": decision.mim_preferred_term,
        "mim_matched_label": decision.matched_label,
        "mim_match_type": decision.match_type,
        "mim_mapping_status": decision.mapping_status,
        "mim_ambiguity": decision.ambiguity,
        "mim_ontology_id_diagnostic": decision.ontology_id,
        "grounding_reason": decision.reason,
    }


def transition(before, after):
    """A missing target is a loss only if the old answer selected one (#866)."""
    if not before:
        return "gained" if after else "unresolved"
    if not after:
        return "lost"
    return "same" if before == after else "changed"


def compare(mentions, cases, old, trial, pilot):
    """Count every result by historical source case, preserving non-presence."""
    answers = Counter()
    totals = Counter()
    for row in mentions:
        key = row["case_id"]
        if pilot and key != PILOT:
            continue
        case = cases[key]
        require(row["counts_as_presence"] in ("true", "false"), "Missing presence")
        positive = row["counts_as_presence"] == "true"
        descriptor = json.loads(row["ingredient_json"])
        before = old.resolve(descriptor)
        after = trial.resolve(descriptor)
        for field, value in old_answer(before).items():
            require(row[field] == (value or ""), f"Baseline {field} changed for {key}")
        require(
            case["label"] == row["preferred_term"]
            and case["producer_target"] == row["resolved_identifier"],
            f"Different source case for {key}",
        )
        totals[key, positive] += 1
        answers[
            key,
            "positive" if positive else "context",
            before.resolution_source.value,
            after.resolution_source.value,
            after.identifier or "",
            transition(before.identifier, after.identifier),
            after.reason,
        ] += 1
    for key, case in cases.items():
        if pilot and key != PILOT:
            continue
        require(
            totals[key, True] == int(case["positive_occurrences"])
            and totals[key, False] == int(case["context_only_mentions"]),
            f"Wrong counts for {key}",
        )
    require(answers, "No source observations")
    return answers


def replay(args, old, trial, owners):
    references = read_tsv(pinned(args.references, REFERENCES))
    cases = {row["case_id"]: row for row in references}
    require(len(cases) == 5007 and PILOT in cases, "Different source scope")
    mentions = read_tsv(pinned(args.mentions, MENTIONS))
    answers = compare(mentions, cases, old, trial, args.pilot)
    output = args.output
    output.mkdir(exist_ok=False)
    with (output / "index-rows.tsv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(("data_row", "record_id", "mapping_status", "assignment_authorized"))
        for number, (row, owner) in enumerate(zip(trial.rows, owners, strict=True), 1):
            writer.writerow((number, owner, row.mapping_status, "false"))
    keys = ("case_id", "label", "historical_decision", "review_basis", "producer_target")
    with (output / "effects.tsv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(
            (
                *keys,
                "role",
                "before_source",
                "after_source",
                "after_target",
                "target_change",
                "reason",
                "mentions",
                "assignment_authorized",
            )
        )
        for (key, *effect), count in sorted(answers.items()):
            writer.writerow((*(cases[key][k] for k in keys), *effect, count, "false"))
    by_role = {"positive": Counter(), "context": Counter()}
    for (_, role, _, _, _, change, _), count in answers.items():
        by_role[role][change] += count
    summary = {
        "mode": "pilot" if args.pilot else "full",
        "candidate": CANDIDATE,
        "packaged": PACKAGED,
        "resolver": RESOLVER,
        "references": REFERENCES,
        "mentions": MENTIONS,
        "total_compared": answers.total(),
        "target_transitions": by_role,
        "output_sha256": {
            name: hashlib.sha256((output / name).read_bytes()).hexdigest()
            for name in ("effects.tsv", "index-rows.tsv")
        },
        "label_rows": len(owners),
        "referenced_record_ids": len(set(owners)),
        "source_assignment_authorized": False,
        "installed": False,
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Compared {answers.total()} observations without assignments")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--full", action="store_true")
    parser.add_argument("--references", type=Path)
    parser.add_argument("--mentions", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pinned(Path(mim_label_index.__file__), RESOLVER)
    raw = pinned(args.candidate, CANDIDATE)
    old = MIMLabelIndex.from_package()
    require(old.metadata.get("sha256") == PACKAGED, "Different packaged pin")
    try:
        MIMLabelIndex.from_csv_bytes(raw)
    except LabelIndexError as exc:
        require("unexpected MIM label-index header" in str(exc), str(exc))
        print(f"Packaged reader: {exc}", flush=True)
    else:
        raise ValueError("Native reader changed. Reassess this preview.")
    trial, owners = preview(raw)
    print(f"Preview: {len(owners)} rows, {len(set(owners))} referenced IDs")
    if not args.check:
        if not all((args.references, args.mentions, args.output)):
            parser.error("Replay requires --references, --mentions and --output")
        replay(args, old, trial, owners)


if __name__ == "__main__":
    main()
