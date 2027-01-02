"""Verify the full native JCM1503 inventory delta against the two reviewed snapshots.

Inputs: the CultureMech YAML corpus (or one real recipe) and public-ledger #687
v1/v3 bundles. Output: counts and SHA256 fingerprints, including the native
TSV and its base-only projection. CultureMech #806/#807, 2026-12-11.
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]

from ingredient_occurrences import (  # noqa: E402
    HELD_MENTION_FIELDS,
    HYDRATE_PARENT_HOLDS,
    JCM1503_HOLD,
    OCCURRENCE_FIELDS,
    VARIANT_CONTEXT_FIELDS,
    _write_occurrences_stream,
    _write_tsv,
    _write_variant_changes_stream,
    scan_ingredient_occurrences,
)
from ingredient_release_bundle import (  # noqa: E402
    _tsv_rows,
    dependency_inventory,
    fingerprint,
    git_state,
)

MANIFEST_V1 = "2603186e09d8af74028ff875ed8277ef5d2141a98964c6887134e504f8a61114"
MANIFEST_V3 = "ede822e6424433644ae25f363cb5bfb88b154b453c1e954185ecc2c6cb3c829f"


class Digest:
    def __init__(self):
        self.sha256 = hashlib.sha256()
        self.bytes = 0

    def write(self, record):
        raw = record.encode("utf-8")
        self.sha256.update(raw)
        self.bytes += len(raw)
        return len(record)

    def result(self):
        return {"sha256": self.sha256.hexdigest(), "bytes": self.bytes}


def verify_file(directory, manifest_pin):
    manifest = directory / "manifest.json"
    if fingerprint(manifest)["sha256"] != manifest_pin:
        raise ValueError("Historical manifest differs from the public #687 pin")
    metadata = json.loads(manifest.read_bytes())["products"]
    path = directory / "ingredient_occurrences.tsv"
    for key, value in fingerprint(path).items():
        if value != metadata[path.name][key]:
            raise ValueError("Historical occurrence TSV differs from its manifest")
    return path, metadata


def producer_identity():
    """Bind the local release inputs and this verifier using repository-relative paths."""
    dependencies = dependency_inventory()
    verifier = Path(__file__).resolve()
    dependencies[verifier.relative_to(ROOT).as_posix()] = fingerprint(verifier)
    payload = json.dumps(dependencies, sort_keys=True, separators=(",", ":")).encode()
    return {
        "producer_commit": git_state()["commit"],
        "producer_sha256": hashlib.sha256(payload).hexdigest(),
    }


def verify(input_dir, v1, v3, *, include_hydrate_parents=False):
    producer = producer_identity()
    original, _ = verify_file(v1, MANIFEST_V1)
    prior, prior_products = verify_file(v3, MANIFEST_V3)
    full = input_dir.resolve() == (ROOT / "data/normalized_yaml").resolve()
    selected = {p.relative_to(input_dir).as_posix() for p in input_dir.rglob("*.yaml")}
    scan = scan_ingredient_occurrences(input_dir)
    if scan.errors:
        raise ValueError(f"Native producer reported {len(scan.errors)} input errors")
    fields = OCCURRENCE_FIELDS[: -len(VARIANT_CONTEXT_FIELDS)]
    old_base = (r for r in _tsv_rows(original, fields) if full or r["source_path"] in selected)
    # This pinned v3 snapshot predates local_amounts_json on the live occurrence TSV.
    old_v3 = (
        r for r in _tsv_rows(prior, OCCURRENCE_FIELDS) if full or r["source_path"] in selected
    )
    base_digest, combined_digest = Digest(), Digest()
    variant_digest, hold_digest = Digest(), Digest()
    writer = csv.DictWriter(base_digest, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    base_count = variant_count = same_label_controls = 0
    expected = {JCM1503_HOLD: ("CHEBI:86360", "local_fallback")}
    if include_hydrate_parents:
        expected.update(
            {
                key: (parent, "mim_exact" if parent == "CHEBI:86477" else "local_fallback")
                for key, (_, parent) in HYDRATE_PARENT_HOLDS.items()
            }
        )
    seen = set()
    for current, historical in zip(scan.occurrences, old_v3, strict=True):
        native = {key: str(value) for key, value in current.as_dict().items()}
        if native.keys() != historical.keys():
            raise ValueError("Native v3 header differs from the reviewed source")
        differing = {key for key in native if native[key] != historical[key]}
        if current.key in expected:
            old_parent, old_route = expected[current.key]
            expected_reason = (
                "MIM #1241: normalized JCM1503 names manganese sulfate hydrate; "
                "original JCM1503 names magnesium chloride hexahydrate"
                if current.key == JCM1503_HOLD
                else f"MIM #2029: {old_parent} is an inexact parent of the source-stated hydrate"
            )
            if (
                differing != {"resolved_identifier", "resolution_source", "grounding_reason"}
                or historical["resolved_identifier"] != old_parent
                or historical["resolution_source"] != old_route
                or native["resolved_identifier"]
                or native["resolution_source"] != "source_conflict"
                or native["grounding_reason"] != expected_reason
                or current.key in seen
            ):
                raise ValueError("Unexpected change at the reviewed coordinate")
            seen.add(current.key)
        elif differing:
            raise ValueError(f"Unreviewed field differences at {current.key}: {sorted(differing)}")
        elif native["preferred_term"] == "MnSO4·xH2O":
            same_label_controls += 1
        if current.change_action:
            variant_count += 1
            continue
        if any(native[key] for key in VARIANT_CONTEXT_FIELDS):
            raise ValueError("Base row unexpectedly carries variant context")
        source = next(old_base)
        if {key: historical[key] for key in fields} != source:
            raise ValueError(f"Historical v1 and v3 base rows differ at {current.key}")
        writer.writerow({key: native[key] for key in fields})
        base_count += 1
    if next(old_base, None) is not None or not seen or (full and seen != expected.keys()):
        raise ValueError("Incomplete original corpus or missing reviewed coordinate")
    _write_occurrences_stream(combined_digest, scan.occurrences)
    _write_variant_changes_stream(variant_digest, scan.variant_changes)
    _write_tsv(hold_digest, HELD_MENTION_FIELDS, scan.variant_mentions)
    if full:
        for name, digest in (
            ("variant_ingredient_changes.tsv", variant_digest),
            ("variant_ingredient_holds.tsv", hold_digest),
        ):
            expected = prior_products[name]
            if digest.result() != {key: expected[key] for key in ("bytes", "sha256")}:
                raise ValueError("Native ledger differs from reviewed v3: " + name)
    if producer_identity() != producer:
        raise ValueError("Producer changed during verification")
    return {
        **producer,
        "corpus": "full" if full else "subset",
        "source_records": len(selected),
        "historical_manifest_v1": MANIFEST_V1,
        "historical_manifest_v3": MANIFEST_V3,
        "all_occurrences": len(scan.occurrences),
        "changed_coordinates": len(seen),
        "other_same_label_occurrences_unchanged": same_label_controls,
        "unchanged_positive_variant_rows": variant_count,
        "base_occurrences": base_count,
        "variant_ledger": variant_digest.result(),
        "held_mention_ledger": hold_digest.result(),
        "native_occurrence_tsv": combined_digest.result(),
        "projected_base_occurrence_tsv": base_digest.result(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=ROOT / "data/normalized_yaml")
    parser.add_argument("--v1", required=True, type=Path)
    parser.add_argument("--v3", required=True, type=Path)
    parser.add_argument(
        "--include-hydrate-parents",
        action="store_true",
        help="Check the separate MIM #2029 successor on the same original inventory.",
    )
    arguments = parser.parse_args()
    print(
        json.dumps(
            verify(
                arguments.input_dir,
                arguments.v1,
                arguments.v3,
                include_hydrate_parents=arguments.include_hydrate_parents,
            ),
            indent=2,
        )
    )
