#!/usr/bin/env python3
"""Report ingredient names the corpus grounds more than one way (#258).

#258 was filed about glucose — `Dextrose` was split across CHEBI:17234, CHEBI:4167 and
CHEBI:17634 — but asked, correctly, whether the split was general before anyone patched
one compound. It is: 63 of 1,583 grounded names carry more than one `term.id`, across
13,657 ingredient rows. Dextrose was tenth by row count.

The useful signal is not "these disagree" but WHY, and the report separates the kinds
because they need different handling:

  HYDRATE      the competing ids are the same substance at different waters of
               crystallisation — `CoSO4 x 7 H2O` sitting on the ANHYDROUS cobalt
               sulfate. The NAME settles these: if it spells out a hydrate, the id
               must have it. Mechanically fixable.
  ION          one id is a bare ion or zwitterion where the name states a salt or the
               neutral compound (`KNO3` on CHEBI:17632, the nitrate ion). Also settled
               by the name.
  OTHER        everything else — genuinely different compounds, anomers, vitamer
               classes. `Vitamin B12` (cyanocobalamin vs the vitamer class) lives here
               and is a curation decision, not a sweep.

A minority reading is not automatically the wrong one. `CoSO4 x 7 H2O` had 1,161 rows on
the anhydrous id and 5 on the heptahydrate; the 5 were right. So the report shows the
full distribution and never picks a winner.

Read-only. Fixes live in `fix_wrong_compound_groundings.py`, which keys on the exact
name AND the id so that `Na2MoO4` can stay anhydrous while `Na2MoO4 x 2 H2O` moves.

Usage::

    just audit-grounding-consistency
    just audit-grounding-consistency --min-rows 50
    just audit-grounding-consistency --check

The check compares each direct or stock ingredient with its own linked ChEBI term,
including ingredients whose name is grounded the same way everywhere. The reviewed
cases in conf/grounding_contradictions.tsv are keyed by the exact spelling, linked
ID and contradiction kind. Use `--check --out <file>` to export the current cases
after curation. See conf/grounding_no_exact_term.tsv for unresolved chemical forms.

The required check runs offline. It uses the packaged ChEBI structures plus the
label, formula and charge in conf/grounding_chebi_terms.tsv for additional corpus
links, checked against release 258. When a recipe introduces an unindexed ID, verify its fields
against ChEBI before adding it. Empty formula and charge fields mean ChEBI omits those values.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from functools import cache
from math import gcd
from pathlib import Path

import yaml
from audit_name_term_elements import VITAMIN, name_elements
from chem_formula import hydration_states, looks_like_formula, parse_formula, parse_ontology_formula

from culturemech.ingredients.chebi_structures import Structure
from culturemech.ingredients.chebi_structures import load as load_structures
from culturemech.recipe_ingredients import explicit_chebi_term
from culturemech.yaml_reader import YAML_LOADER

REPO = Path(__file__).resolve().parent.parent
NORMALIZED = REPO / "data" / "normalized_yaml"

# Strips the whole hydration clause, prefix included: "heptahydrate" must reduce to
# nothing, not to "hepta", or the two labels never share a stem and the class never
# fires. That bug made the report show zero HYDRATE splits.
HYDRATE = re.compile(
    r"(\d\s*H2O|\bx\s*H2O|\b(mono|di|tri|tetra|penta|hexa|hepta|octa|nona|deca|semi|"
    r"sesqui)?hydrate\b|\banhydrous\b|[\u00b7\u30fb]\s*\d?\s*H2O)",
    re.I,
)
ION_HINT = re.compile(r"(zwitterion|\(\d[+-]\)|\(\d?[+-]\)|ion\b|ate\(\d)", re.I)


# The contrast is between an ingredient's own name and its own linked ChEBI ID.
# A missing formula or an unspecified hydrate supplies no negative evidence.
ROOTS = (NORMALIZED, REPO / "data" / "merge_yaml" / "merged")
BASELINE = REPO / "conf" / "grounding_contradictions.tsv"
WATER_PREFIXES = {
    "hemi": 0.5,
    "sesqui": 1.5,
    "mono": 1,
    "di": 2,
    "tri": 3,
    "tetra": 4,
    "penta": 5,
    "hexa": 6,
    "hepta": 7,
    "octa": 8,
    "nona": 9,
    "deca": 10,
    "undeca": 11,
    "dodeca": 12,
}
WATER_WORD = re.compile(r"\b(" + "|".join(WATER_PREFIXES) + r")hydrate\b", re.I)
WATER_TAIL = re.compile(r"(?:[x·.*]|\s+(?=\d))\s*(\d+(?:\.\d+)?)?\s*H2O\s*$", re.I)
METALS = set("Li Na K Rb Cs Mg Ca Sr Ba Al Fe Co Ni Cu Zn Mn Cd Ag".split())
SALT_NAME = re.compile(
    r"\b(?:di|tri|mono)?(?:sodium|potassium|ammonium|calcium|magnesium|iron|ferrous|"
    r"ferric|copper|zinc|cobalt|manganese|nickel|lithium)\b.*"
    r"\b(?:[a-z]*(?:ate|ite|ide)|salt)\b|\b(?:sodium salt|hydrochloride)\b",
    re.I,
)


def waters(text):
    """An explicit count, including a hydrate with an implied multiplier of one."""
    if re.search(r"\banhydrous\b", text, re.I):
        return 0
    if word := WATER_WORD.search(text):
        return WATER_PREFIXES[word[1].lower()]
    if re.search(r"(?:[x·.*]\s*x|\bn)\s*H2O\s*$", text, re.I):
        return None
    if tail := WATER_TAIL.search(text):
        return float(tail[1] or 1)
    return None


def core_formula(formula):
    parts = [p for p in formula.split(".") if not re.fullmatch(r"\d*H2O", p)]
    return parse_ontology_formula(".".join(parts)) or parse_ontology_formula(formula)


@cache
def named_formulas():
    """A complete named compound can establish extra elements as well as missing ones."""
    formulas = defaultdict(set)
    for term in load_structures().values():
        formulas[term.label.casefold()].add(term.formula)
    return {
        name: core_formula(next(iter(values)))
        for name, values in formulas.items()
        if len(values) == 1
    }


def ingredient_formula(name):
    """Avoid reading vitamin designations and all-capital abbreviations as elements."""
    if not looks_like_formula(name) or VITAMIN.search(name):
        return None
    if re.fullmatch(r"[A-Z]{3,}", name):
        return None
    return parse_formula(name)


def formula_unit(counts):
    """Reduce proportional formulas, e.g. two potassium alum units with 24 waters."""
    divisor = gcd(*counts.values()) or 1
    return {element: count // divisor for element, count in counts.items()}


def linked_waters(term, state):
    stated = waters(term.label)
    if stated is not None:
        return stated
    if state:
        return state[1]
    if parse_ontology_formula(term.formula) and "hydrat" not in term.label.lower():
        # The water adduct in ChEBI's 12H2O.HO4P.2Na is explicit; bare HO4P.2Na has none.
        return sum(int(p[:-3] or 1) for p in term.formula.split(".") if re.fullmatch(r"\d*H2O", p))
    return None


def contradictions(name, term):
    """Compare a recipe's independent ingredient name with its own linked ChEBI ID."""
    name = name.translate(str.maketrans("×・₀₁₂₃₄₅₆₇₈₉", "x·0123456789")).strip()
    # In a salt name OAc means acetate. UPW is ultrapure water, not three elements.
    formula_name = re.sub(r"OAc\b", "C2H3O2", name)
    complete = ingredient_formula(formula_name)
    actual = parse_ontology_formula(term.formula)
    same_unit = bool(complete and actual and formula_unit(complete) == formula_unit(actual))
    state = hydration_states(formula_name, term.formula) if complete and actual else None
    linked_core = core_formula(term.formula)
    source_core = (
        parse_formula(WATER_TAIL.sub("", formula_name).strip().rstrip("·.")) or complete
        if complete
        else named_formulas().get(name.casefold())
    )
    kinds = []
    if linked_core:
        if source_core:
            if set(source_core) != set(linked_core) and not (state or same_unit):
                kinds.append("element")
        elif name_elements(name) - linked_core.keys():
            kinds.append("element")

    count = waters(name)
    if count is not None and not same_unit:
        target = linked_waters(term, state)
        if target is not None and target != count:
            kinds.append("hydration")

    # A charged species can also be written without its charge (e.g. MnO4).
    # Require a salt name or an additional, non-water component in the recipe.
    salt_formula = (
        complete
        and linked_core
        and len(source_core) > 1
        and source_core != linked_core
        and (METALS.intersection(source_core) or "NH4" in name and len(source_core) > 2)
    )
    salt_name = SALT_NAME.search(name) or re.match(r"^(?:Na|K)\d+(?:\s|[-,])", name)
    if (
        term.charge
        and int(term.charge) != 0
        and (salt_formula or salt_name)
        and not re.search(r"[+-]\)?$|\bion\b", name, re.I)
    ):
        kinds.append("salt/ion")
    return tuple(kinds)


def linked_ingredients(doc):
    for field in ("ingredients", "composition"):
        for row in doc.get(field) or ():
            term = explicit_chebi_term(row)
            if term and row.get("preferred_term"):
                yield str(row["preferred_term"]), term["id"]
    for stock in doc.get("solutions") or ():
        yield from linked_ingredients(stock)


def chebi_terms(ids):
    """Look up the requested terms using only versioned ChEBI metadata."""
    ids = set(ids)
    terms = load_structures().copy()
    with (REPO / "conf" / "grounding_chebi_terms.tsv").open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            curie = row["linked_id"]
            terms.setdefault(
                curie, Structure(curie, row["label"], row["formula"], "", row["charge"])
            )
    missing = ids - terms.keys()
    if missing:
        raise ValueError(
            "Supply reviewed ChEBI metadata in conf/grounding_chebi_terms.tsv for "
            + ", ".join(sorted(missing))
        )
    return {curie: terms[curie] for curie in ids}


def scan(roots, *, cached_doc=None):
    """Compare each distinct ingredient spelling and link once across all recipes."""
    pairs = set()
    for root in roots:
        if not root.is_dir():
            raise FileNotFoundError(root)
        paths = sorted(root.rglob("*.yaml"))
        if not paths:
            raise ValueError(f"No recipe YAML under {root}")
        for path in paths:
            doc = cached_doc(path) if cached_doc is not None else None
            if doc is None:
                doc = yaml.load(
                    path.read_bytes(), Loader=YAML_LOADER
                )
            pairs.update(linked_ingredients(doc))
    terms = chebi_terms(curie for _, curie in pairs)
    return {
        (name, curie, kind) for name, curie in pairs for kind in contradictions(name, terms[curie])
    }


CASE_FIELDS = ("name", "linked_id", "kind")


def baseline_differences(findings):
    """Report new cases and the reviewed lines for cases the scan has lost."""
    with BASELINE.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != list(CASE_FIELDS):
            raise ValueError(f"Expected {CASE_FIELDS} in {BASELINE}")
        reviewed = {(row["name"], row["linked_id"], row["kind"]): reader.line_num for row in reader}

    messages = ["New case: " + "\t".join(case) for case in sorted(findings - reviewed.keys())]
    for case in sorted(reviewed.keys() - findings):
        description = "\t".join(case)
        messages.append(
            f"Missing case: {description}. If corrected, remove {BASELINE}:{reviewed[case]}."
        )
    return messages


def write_baseline(path, findings):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(CASE_FIELDS)
        writer.writerows(sorted(findings))


def groundings(root: Path) -> dict[str, Counter]:
    out: dict[str, Counter] = defaultdict(Counter)
    for path in root.rglob("*.yaml"):
        try:
            doc = yaml.safe_load(path.read_text(errors="replace"))
        except (yaml.YAMLError, OSError):
            continue
        if not isinstance(doc, dict):
            continue
        groups = [doc.get("ingredients")] + [
            s.get("composition") for s in (doc.get("solutions") or []) if isinstance(s, dict)
        ]
        for items in groups:
            for ing in items or []:
                if not isinstance(ing, dict):
                    continue
                name = str(ing.get("preferred_term") or "").strip()
                term = (ing.get("term") or {}).get("id")
                if name and term:
                    out[name][str(term)] += 1
    return out


def classify(name: str, labels: dict[str, str]) -> str:
    """Why do these ids compete? HYDRATE / ION / OTHER."""
    vals = list(labels.values())
    if HYDRATE.search(name) or any(HYDRATE.search(v) for v in vals):
        # ...but only if the ids differ by hydration rather than by substance.
        stems = {HYDRATE.sub("", v).strip().lower() for v in vals}
        if len(stems) == 1:
            return "HYDRATE"
    if any(ION_HINT.search(v) for v in vals):
        return "ION"
    return "OTHER"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--yaml-dir", type=Path, default=NORMALIZED)
    ap.add_argument("--out", type=Path, help="Output TSV; optional for --check.")
    ap.add_argument(
        "--min-rows", type=int, default=0, help="Only report names with at least this many rows."
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="Fail when the scan adds or loses a reviewed contradiction case.",
    )
    args = ap.parse_args(argv)
    if args.check:
        roots = ROOTS if args.yaml_dir == NORMALIZED else (args.yaml_dir.resolve(),)
        findings = scan(roots)
        differences = baseline_differences(findings)
        if args.out:
            write_baseline(args.out, findings)
        counts = Counter(kind for _, _, kind in findings)
        print(f"{len(findings)} distinct contradiction cases: {dict(sorted(counts.items()))}")
        for message in differences:
            print(message)
        return int(bool(differences))

    output = args.out or REPO / "data" / "import_tracking" / "reports" / "grounding_consistency.tsv"
    all_names = groundings(args.yaml_dir.resolve())
    split = {n: c for n, c in all_names.items() if len(c) > 1}

    labels: dict[str, str] = {}
    try:
        from oaklib import get_adapter

        adapter = get_adapter("sqlite:obo:chebi")
    except Exception:  # noqa: BLE001 - offline is fine
        adapter = None

    def label_of(term_id: str) -> str:
        if term_id not in labels:
            try:
                labels[term_id] = (adapter.label(term_id) or "") if adapter else ""
            except Exception:  # noqa: BLE001
                labels[term_id] = ""
        return labels[term_id]

    rows = []
    for name, dist in split.items():
        total = sum(dist.values())
        if total < args.min_rows:
            continue
        lab = {t: label_of(t) for t in dist}
        rows.append(
            {
                "ingredient": name,
                "rows": total,
                "distinct_ids": len(dist),
                "kind": classify(name, lab),
                "distribution": "; ".join(
                    f"{t} ({lab[t] or '?'}) x{n}" for t, n in dist.most_common()
                ),
            }
        )
    rows.sort(key=lambda r: (-r["rows"], r["ingredient"]))

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            delimiter="\t",
            fieldnames=["ingredient", "rows", "distinct_ids", "kind", "distribution"],
        )
        w.writeheader()
        w.writerows(rows)

    by_kind = Counter(r["kind"] for r in rows)
    print(f"Grounded ingredient names: {len(all_names)}")
    print(
        f"Names grounded MORE THAN ONE way: {len(split)} "
        f"({sum(sum(c.values()) for c in split.values())} rows)\n"
    )
    print(f"  {'kind':10s} {'names':>6s} {'rows':>8s}")
    for kind in ("HYDRATE", "ION", "OTHER"):
        n = [r for r in rows if r["kind"] == kind]
        print(f"  {kind:10s} {len(n):6d} {sum(r['rows'] for r in n):8d}")
    print(f"\n  {'rows':>6s}  {'kind':8s} ingredient")
    for r in rows[:20]:
        print(f"  {r['rows']:6d}  {r['kind']:8s} {r['ingredient'][:56]}")
    if by_kind.get("HYDRATE") or by_kind.get("ION"):
        print(
            "\nHYDRATE and ION splits are settled by the ingredient NAME and are "
            "mechanically fixable; see fix_wrong_compound_groundings.py."
        )
    try:
        shown = output.relative_to(REPO)
    except ValueError:
        shown = output
    print(f"\nWrote {shown} — read-only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
