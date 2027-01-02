"""2027-01-01, #619. Regenerate only the projections of the reviewed records.

Run from repository root with src and scripts on PYTHONPATH. Supply affected merged
files as arguments. Preserve the existing groups and unrelated historical fields.
"""

import argparse
import json
from pathlib import Path

import audit_derived_artifacts as artifacts
import build_recipe_id_catalog as catalog
import yaml
from audit_soft_hyphen_successor import PLAN, records, restore_before
from generate_recipe_indexes import extract_recipe_metadata

from culturemech.merge.merger import RecipeMerger


def indexes(path, before, after, rendered):
    folder = path.parent
    old = extract_recipe_metadata(before, path)
    new = extract_recipe_metadata(after, path)
    if old == new:
        return
    for key in (folder.name, "recipe", "by_source_" + old["source"].lower()):
        index = folder.parent / f"{key}_index.json"
        if index not in rendered:
            rendered[index] = json.loads(index.read_bytes())
        doc = rendered[index]
        if key == "recipe":
            old["category_dir"] = new["category_dir"] = folder.name
        slot = doc["recipes"][after["id"]]
        if slot != old and slot != new:
            raise ValueError(f"Unexpected index entry in {index}")
        slot.update(new)


def projections(merged):
    changes = {}
    sources = {}
    rendered = {}
    rows, errors = catalog.scan_corpus(catalog.DEFAULT_CORPUS)
    if errors:
        raise ValueError(errors)
    for name, item in records().items():
        path = Path(name)
        raw = path.read_bytes()
        before = yaml.safe_load(restore_before(raw, name))
        after = yaml.safe_load(raw)
        sources[item["id"]] = path
        if before.get("preferred_term") != after.get("preferred_term"):
            indexes(path, before, after, rendered)
    for index, doc in rendered.items():
        changes[index] = json.dumps(doc, indent=2, ensure_ascii=False).encode()

    # The lineage witness and all rows outside this batch stay unchanged.
    names = catalog.render_catalog({k: rows[k] for k in sources}).splitlines()[1:]
    fresh = {line.split("\t")[0]: line for line in names}
    lines = catalog.DEFAULT_OUT.read_text().splitlines()
    changes[catalog.DEFAULT_OUT] = (
        "\n".join(fresh.get(line.split("\t")[0], line) for line in lines) + "\n"
    ).encode()

    # Include the new dated receipt in the tracked artifact inventory.
    inventory = artifacts.DEFAULT_OUT.read_bytes().splitlines(keepends=True)
    relative = PLAN.relative_to(artifacts.REPO).as_posix()
    row = "\t".join([relative, *artifacts.classify(relative, None), "", "", ""]) + "\r\n"
    changes[artifacts.DEFAULT_OUT] = inventory[0] + b"".join(
        sorted(set(inventory[1:] + [row.encode()]))
    )

    for path in merged:
        doc = yaml.safe_load(path.read_bytes())
        source = sources[doc["id"]]
        generated = RecipeMerger().merge_group([source])
        event = generated["curation_history"][-1]
        if event in doc["curation_history"]:
            continue
        old = yaml.safe_load(records()[str(source)]["before_text"])
        if doc["preparation_steps"] != old["preparation_steps"]:
            raise ValueError(f"Different preparation in {path}")
        doc["preparation_steps"] = generated["preparation_steps"]
        doc["curation_history"].append(event)
        changes[path] = yaml.dump(doc, allow_unicode=True, sort_keys=False).encode()
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    parser.add_argument("merged", type=Path, nargs="*")
    args = parser.parse_args()
    updates = projections(args.merged)
    for target, output in updates.items():
        if target.read_bytes() != output:
            print("Apply" if args.apply else "Preview", target.name)
            if args.apply:
                target.write_bytes(output)
