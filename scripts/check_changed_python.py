#!/usr/bin/env python3
"""Run Ruff and Black on changed hand-written Python files."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Generated files, and every Python file vendored from claw. A vendored file
# is byte-identical to claw's canonical copy by contract -- check_vendored_sync
# fails if it is not -- so it cannot be reformatted or lint-fixed here. Only
# check_vendored_sync.py was listed, which held only while no other vendored
# file changed; re-vendoring validate_id_label_correspondence.py made this
# gate and the vendored-sync gate demand opposite things of the same bytes.
# Keep local lint offline. The vendored-sync job checks this set against
# the pinned manifest with --check-vendored.
VENDORED_FROM_CLAW = {
    "scripts/record_review.py",
    "tests/test_record_review_contract.py",
    "scripts/_edison_capture.py",
    "scripts/auto_merge_ready_prs.py",
    "scripts/verify_merge_integrity.py",
    "scripts/check_vendored_sync.py",
    "scripts/chem_formula.py",
    "scripts/deep_research_contract.py",
    "scripts/validate_id_label_correspondence.py",
    "tests/test_curation_timestamp_schema.py",
    "tests/test_id_label_empty_adapter.py",
    "tests/test_id_label_plausibility.py",
    "tests/test_id_label_unknown_prefix.py",
    "tests/test_provider_triage_contract.py",
    "tests/test_skill_frontmatter.py",
}
EXCLUDED = {
    # The shared viewer has its own pin and checksums (docs/record-content-facets.md).
    "src/culturemech/claw_facets/facets.py",
    "src/culturemech/schema/culturemech_dataclasses.py",
} | VENDORED_FROM_CLAW


def check_vendored_exclusions() -> int:
    """Run one sync attempt and compare exclusions using its verified manifest."""
    if sys.flags.isolated:
        # CI uses -I. Find the sibling checker after the standard library.
        sys.path.append(str(ROOT / "scripts"))
    import check_vendored_sync as sync

    manifest_bytes = None

    def fetch(url: str) -> bytes:
        nonlocal manifest_bytes
        data = sync.fetch_url(url)
        if url == manifest_url:
            manifest_bytes = data
        return data

    try:
        pin = sync.read_pin(ROOT)
        manifest_url = sync.raw_url(pin, sync.CANONICAL_MANIFEST_PATH)
        checked, problems = sync.check_repository(ROOT, fetch=fetch)
        if problems:
            for problem in problems:
                print(problem, file=sys.stderr)
            return 1
        if manifest_bytes is None:
            raise sync.GovernanceError("Checker did not read the expected pinned manifest")
        manifest = sync.parse_manifest(manifest_bytes)
        consumer = manifest.consumer_for("CultureBotAI/CultureMech")
        targets = {sync.expand_target(a, consumer) for a in manifest.artifacts_for(consumer)}
    except sync.CanonicalFetchError as error:
        print(f"FETCH ERROR: {error}", file=sys.stderr)
        return 1
    except sync.GovernanceError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    expected = {path for path in targets if path.endswith(".py")}
    if expected != VENDORED_FROM_CLAW:
        print(
            f"Vendored Python exclusions differ from {pin}. "
            f"Missing: {sorted(expected - VENDORED_FROM_CLAW)}. "
            f"Stale: {sorted(VENDORED_FROM_CLAW - expected)}.",
            file=sys.stderr,
        )
        return 1
    print(
        f"Verified {checked} governed artifacts and {len(expected)} Python exclusions against {pin}."
    )
    return 0


def select_python_files(paths: Sequence[str]) -> list[str]:
    """Keep existing, hand-written Python files in deterministic order."""
    return sorted(
        {
            path
            for path in paths
            if path.endswith(".py") and path not in EXCLUDED and (ROOT / path).is_file()
        }
    )


def default_base() -> str:
    base_ref = os.environ.get("GITHUB_BASE_REF")
    if base_ref:
        return f"origin/{base_ref}"
    before = os.environ.get("GITHUB_EVENT_BEFORE", "")
    if before and set(before) != {"0"}:
        return before
    return "HEAD^"


def changed_paths(base: str) -> list[str]:
    result = subprocess.run(
        [
            "git",
            "diff",
            "--no-renames",
            "--name-only",
            "--diff-filter=ACMR",
            f"{base}...HEAD",
            "--",
            "*.py",
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"could not diff against {base}")
    return result.stdout.splitlines()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=default_base())
    parser.add_argument(
        "--check-vendored",
        action="store_true",
        help="Verify governed files and Python exclusions against the same pinned CLAW manifest",
    )
    args = parser.parse_args(argv)
    if args.check_vendored:
        return check_vendored_exclusions()
    try:
        files = select_python_files(changed_paths(args.base))
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if not files:
        print("No changed hand-written Python files.")
        return 0
    print(f"Checking {len(files)} changed Python file(s).")
    ruff = subprocess.run([sys.executable, "-m", "ruff", "check", *files], cwd=ROOT).returncode
    black = subprocess.run([sys.executable, "-m", "black", "--check", *files], cwd=ROOT).returncode
    return 1 if ruff or black else 0


if __name__ == "__main__":
    raise SystemExit(main())
