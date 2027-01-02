"""2027-01-01, #676. Restore CCAP HSM stock 3 and regenerate its affected projections.

Run from repository root with src and scripts on PYTHONPATH. Preview unless --apply.
"""

import argparse
import copy
import hashlib
import json
import tempfile
from pathlib import Path

import yaml
from adhoc.refresh_619 import indexes

from culturemech.curate.curation_event import record_curation_event
from culturemech.merge.merger import RecipeMerger
from culturemech.validation.write_validated import write_validated_recipe

RECIPE = Path("data/normalized_yaml/algae/hsm.yaml")
MERGED = Path("data/merge_yaml/merged/HSM.yaml")
PDF = "https://www.ccap.ac.uk/wp-content/uploads/MR_HSM.pdf"
DIGEST = "8160988acfb8d06ce0b7f6c7e930372d4c953b779607bcfdaf8d730b64b9613b"


def evidence(snippet, explanation):
    return [
        {"reference": PDF, "supports": "SUPPORT", "snippet": snippet, "explanation": explanation}
    ]


def repair():
    raw = RECIPE.read_bytes()
    before = yaml.safe_load(raw)
    if any(e["action"] == "RESTORED_MARMITE_STOCK" for e in before["curation_history"]):
        return {}
    if (
        hashlib.sha256(raw).hexdigest()
        != "8e23a83a001ba7d86f7e67eee0566d96d9f935ef1efaa38799c6de0b8fc33d92"
    ):
        raise ValueError("CCAP HSM changed since the review")
    doc = copy.deepcopy(before)
    if doc["id"] != "CultureMech:000073" or doc["ingredients"].pop()["preferred_term"] != "Sterile":
        raise ValueError("Unexpected HSM ingredient")
    doc["solutions"] = [
        {
            "preferred_term": "Sterile 1% Marmite solution",
            "source": PDF,
            "composition": [
                {
                    "preferred_term": "Marmite",
                    "concentration": {"value": "1", "unit": "PERCENT_W_V"},
                    "evidence": evidence(
                        '"Marmite" 1.0 g',
                        'CCAP HSM p. 1, stock (3), column heading "per 100 ml". The mass per 100 mL '
                        "supports 1% w/v in the stock only.",
                    ),
                }
            ],
            "preparation_notes": "Stock (3) contains 1.0 g Marmite per 100 mL and is sterilised by 0.22 µm filtration.",
            "concentration": {"value": "0.001", "unit": "L"},
            "notes": "CCAP specifies an aseptic addition of 1.0 mL per tube.",
        }
    ]
    doc["evidence"] = evidence(
        'Sterile 1% "Marmite" solution (3) 1.0 ml',
        'CCAP HSM p. 1, "Medium per tube". solutions[0].concentration records the absolute '
        "addition of stock (3) to each tube. 1.0 mL equals 0.001 L. Final volume is unspecified.",
    )
    event = record_curation_event(
        doc,
        curator="Codex",
        action="RESTORED_MARMITE_STOCK",
        source=PDF,
        notes='Imported token "Sterile" (1% w/v) came from the heading for stock (3). '
        f"CCAP HSM p. 1, checked 2027-01-01, PDF SHA256 {DIGEST}.",
        changes="Replaced the spurious ingredient with the Marmite stock and its per-tube addition (#676).",
    )
    merged = yaml.safe_load(MERGED.read_bytes())
    if merged["id"] != doc["id"] or merged["ingredients"] != before["ingredients"]:
        raise ValueError("HSM merge inputs changed")
    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / RECIPE.name
        write_validated_recipe(doc, target)
        updates = {RECIPE: target.read_bytes()}
        generated = RecipeMerger().merge_group([target])
        for key in ("ingredients", "solutions", "evidence", "merge_fingerprint"):
            merged[key] = generated[key]
        merged["curation_history"].append(event)
        write_validated_recipe(merged, target)
        updates[MERGED] = target.read_bytes()
    rendered = {}
    indexes(RECIPE, before, doc, rendered)
    for index, data in rendered.items():
        updates[index] = json.dumps(data, indent=2, ensure_ascii=False).encode()
    return updates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    for_apply = parser.parse_args().apply
    updates = repair()
    for path, payload in updates.items():
        if for_apply:
            path.write_bytes(payload)
    print("Applied" if for_apply else "Preview", len(updates), "files")
