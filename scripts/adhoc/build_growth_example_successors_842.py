"""Build the pinned successor plan for the growth examples of 28 December 2026 (#842).

Inputs: argv 1 is the revision before the growth examples; the after side is the work tree.
Selects the changed records whose earlier bytes a sealed concentration plan names as a
result. Output: reports/ingredient_concentration_curation/20261228-growth-examples/plan.json
and its SHA-256, to be copied into scripts/audit_growth_example_successor.py after review.
"""

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_growth_example_successor import (  # noqa: E402
    ACTION,
    PLAN,
    check_semantics,
    sha,
)

SOURCES = {
    "a": "eef91fc109bc52e2ff44d9cfebdac9b434bad88a",
    "b": "1ac926e0744f836be998cca4fd23df8026432146",
    "c": "b89bc634d7d08d4485b757783fb7a91ef91908aa",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    base = git("rev-parse", sys.argv[1]).decode().strip()
    sealed = set()
    for path in (ROOT / "reports/ingredient_concentration_curation").glob("*/*plan*.json"):
        if path == PLAN:
            continue
        document = json.loads(path.read_text())
        for record in document.get("records", []) if isinstance(document, dict) else []:
            sealed.add((record.get("path"), record.get("after_sha256")))
    paths = git("diff", "--name-only", base, "--", "data/normalized_yaml").decode().split()
    records = []
    for path in sorted(paths):
        before, after = git("show", f"{base}:{path}"), (ROOT / path).read_bytes()
        if (path, sha(before)) not in sealed:
            continue
        old, new = (yaml.load(raw, Loader=yaml.CSafeLoader) for raw in (before, after))
        item = {"path": path, "id": old["id"], "action": ACTION}
        for label, raw in (("before", before), ("after", after)):
            item[label + "_sha256"], item[label + "_text"] = sha(raw), raw.decode("utf-8")
        check_semantics(old, new, item)
        records.append(item)
    PLAN.parent.mkdir(parents=True, exist_ok=True)
    plan = {
        "scope": "Growth examples added to records under sealed concentration audits (#842)",
        "base_commit": base,
        "source_revisions": SOURCES,
        "records": records,
    }
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(paths)} changed records, {len(records)} registered, {sha(PLAN.read_bytes())}")


if __name__ == "__main__":
    main()
