"""2027-01-01, #619. Repair the reviewed MediaDive fields and retain reversible edges.

Pass the affected normalized bacterial YAML paths. Preview unless --apply is given.
Run from the repository root with src and scripts on PYTHONPATH.
"""

import argparse
import json
import re
import tempfile
from hashlib import sha256
from pathlib import Path

import yaml

from culturemech.curate.curation_event import record_curation_event
from culturemech.validation.write_validated import write_validated_recipe

PLAN = Path("reports/ingredient_concentration_curation/20270101-soft-hyphens/plan.json")
ACTION = "REMOVED_INVISIBLE_CHARACTERS"


def repair(path, original, staging):
    doc = yaml.safe_load(original)
    changed = []

    def clean(node, key, field):
        text = node.get(key) or ""
        if "\u00ad" in text:
            node[key] = text.replace("-\u00ad", "-").replace("\u00ad-", "-").replace("\u00ad", "-")
            changed.append(field)

    if (doc.get("term") or {}).get("id", "").startswith("mediadive.solution:"):
        clean(doc, "preferred_term", "preferred_term")
        clean(doc["term"], "label", "term.label")
        clean(doc, "preparation_notes", "preparation_notes")
    for i, step in enumerate(doc.get("preparation_steps", [])):
        clean(step, "description", f"preparation_steps[{i}].description")
    if not changed:
        raise ValueError(f"No reviewed field in {path}")
    event = record_curation_event(
        doc,
        curator="Codex",
        action=ACTION,
        source="CultureMech issue #619",
        changes="Kept one visible hyphen at each soft hyphen in " + ", ".join(changed) + ".",
    )
    write_validated_recipe(doc, staging)
    # Preserve the original scalar wrapping, including embedded CRLF escapes.
    text = original.decode().replace("-\u00ad", "-").replace("\u00ad-", "-").replace("\u00ad", "-")
    history = re.search(r"(?m)^curation_history:\n(?:^(?:- |  ).*\n)+", text)
    if not history:
        raise ValueError(f"Unexpected history layout in {path}")
    addition = yaml.safe_dump([event], sort_keys=False)
    result = (text[: history.end()] + addition + text[history.end() :]).encode()
    if yaml.safe_load(result) != doc or yaml.safe_load(staging.read_bytes()) != doc:
        raise ValueError(f"Unreviewed change in {path}")
    return result, {
        "action": ACTION,
        "id": doc["id"],
        "path": str(path),
        "before_sha256": sha256(original).hexdigest(),
        "after_sha256": sha256(result).hexdigest(),
        "before_text": original.decode(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    records = json.loads(PLAN.read_bytes())["records"] if PLAN.exists() else []
    known = {row["path"]: row for row in records}
    pending = {}
    paths = sorted(set(args.paths))
    with tempfile.TemporaryDirectory() as tmp:
        for path in paths:
            if path.parent != Path("data/normalized_yaml/bacterial") or path.suffix != ".yaml":
                raise ValueError(path)
            raw = path.read_bytes()
            if str(path) in known:
                if sha256(raw).hexdigest() != known[str(path)]["after_sha256"]:
                    raise ValueError(f"Unexpected drift in {path}")
                continue
            output, edge = repair(path, raw, Path(tmp) / path.name)
            pending[path] = output
            records.append(edge)
    if args.apply and pending:
        for path, output in pending.items():
            path.write_bytes(output)
        PLAN.parent.mkdir(exist_ok=True)
        records.sort(key=lambda row: row["path"])
        PLAN.write_text(json.dumps({"records": records}, indent=2) + "\n")
    print(
        "Applied" if args.apply else "Preview", len(pending), "skipped", len(paths) - len(pending)
    )


if __name__ == "__main__":
    main()
