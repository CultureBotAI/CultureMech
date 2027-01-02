"""No ingredient may be grounded to a term lacking an element its NAME demands (#276, #278).

Since #275 refilled `term.label` from the ontology, a wrong id no longer looks wrong — the
label agrees with it. The ingredient's own `preferred_term` is the last independent signal,
and this is the check that uses it.

Comparing names does not work: `MgSO4 x 7 H2O` and `potassium aluminium sulfate` share the
word "sulfate", so word overlap passes the exact CHEBI:86463 error #257 fixed. The cation
is the discriminator, so this compares ELEMENTS against ChEBI's own formula.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from audit_grounding_consistency import chebi_terms  # noqa: E402
from audit_name_term_elements import formula_elements, name_elements  # noqa: E402

ROOTS = [REPO / "data" / "normalized_yaml", REPO / "data" / "merge_yaml" / "merged"]

# Share the reviewed chemical exceptions with the three-way check.
with (REPO / "conf" / "grounding_no_exact_term.tsv").open() as handle:
    KNOWN_NO_SALT_TERM = {
        (name.casefold(), row["linked_id"])
        for row in csv.DictReader(handle, delimiter="\t")
        if row["class"] == "salt"
        for name in row["waters_or_names"].split(" | ")
        if name_elements(name)
    }


# #279 is CLOSED. These two were grounded to the wrong SUBSTANCE -- selenate read as
# sulfate, silicate as sulfite -- the same Se/Si -> S collapse that put `H2SeO3` on
# sulfurous acid. The issue recorded that ChEBI had no term for either correct compound;
# it does: `sodium selenate` (CHEBI:77775) and `sodium silicate` (CHEBI:60720), the
# anhydrous parents. Both were re-grounded there, so the wrong-pending set is gone rather
# than emptied -- which is what its own test asked for.


def formula_map(curies):
    """A missing offline table or entirely empty formula selection must fail the gate."""
    terms = chebi_terms(curies)
    assert terms, "No element-bearing ChEBI terms were selected"
    formulas = {curie: term.formula for curie, term in terms.items()}
    assert any(formulas.values()), "No ChEBI formula metadata was returned"
    return formulas


@pytest.fixture(scope="module")
def mismatches():
    # Line-based, not yaml.safe_load: parsing both corpora costs ~4 minutes, past this
    # suite's budget. Only preferred_term and the CHEBI id under it are needed, and
    # distinct (name, id) pairs are checked once rather than per row.
    import re as _re

    PREF = _re.compile(r"^\s*-?\s*preferred_term:\s*(.+?)\s*$")
    IDL = _re.compile(r"^\s*id:\s*(CHEBI:\d+)\s*$")
    pairs = set()
    for root in ROOTS:
        if not root.is_dir():
            continue
        for path in root.rglob("*.yaml"):
            text = path.read_text(errors="replace")
            if "CHEBI:" not in text:
                continue
            name = ""
            for line in text.splitlines():
                m = PREF.match(line)
                if m:
                    name = m.group(1).strip().strip("'\"")
                    continue
                mi = IDL.match(line)
                if mi and name:
                    pairs.add((name, mi.group(1)))
                    name = ""
    formulas = formula_map(
        {
            tid
            for name, tid in pairs
            if (name.casefold(), tid) not in KNOWN_NO_SALT_TERM and name_elements(name)
        },
    )
    bad = []
    for name, tid in pairs:
        if (name.casefold(), tid) in KNOWN_NO_SALT_TERM:
            continue
        want = name_elements(name)
        if not want:
            continue
        formula = formulas.get(tid, "")
        if not formula:
            continue
        missing = want - formula_elements(formula)
        if missing:
            bad.append((name, tid, "".join(sorted(missing))))
    return sorted(set(bad))


def test_formula_lookup_uses_only_selected_offline_terms():
    curies = ["CHEBI:39745", "CHEBI:2509", "CHEBI:39745"]
    assert formula_map(curies) == {"CHEBI:39745": "H2O4P", "CHEBI:2509": ""}


def test_missing_term_cannot_disable_the_gate():
    with pytest.raises(ValueError, match="CHEBI:99999999"):
        formula_map(["CHEBI:39745", "CHEBI:99999999"])


def test_empty_formula_coverage_cannot_pass():
    with pytest.raises(AssertionError, match="No ChEBI formula metadata"):
        formula_map(["CHEBI:2509"])


def test_empty_formula_selection_cannot_pass():
    with pytest.raises(AssertionError, match="No element-bearing ChEBI terms"):
        formula_map([])


def test_no_grounding_lacks_an_element_its_name_demands(mismatches):
    assert not mismatches, (
        f"{len(mismatches)} grounding(s) name an element the term's ChEBI formula lacks "
        f"(#276/#278):\n  " + "\n  ".join(f"{n!r} -> {t} lacks {m}" for n, t, m in mismatches[:15])
    )


def test_the_detector_actually_detects():
    """Anti-vacuous. Every one of these was a real corpus error, or a real false positive
    the parser had to learn to ignore."""
    # real errors it must catch
    assert name_elements("Magnesium Sulfate Heptahydrate") - formula_elements("Al.K.2O4S")
    assert name_elements("Sodium sulfide") - formula_elements("C9H10O4")
    # correct groundings it must NOT flag
    assert not name_elements("MgSO4 x 7 H2O") - formula_elements("7H2O.Mg.O4S")
    assert not name_elements("KNO3") - formula_elements("K.NO3")
    assert not name_elements("VOSO4 x 2 H2O") - formula_elements(
        "2H2O.O4S.OV"
    ), "V inside the token OV must be found"
    # designations that are not formulae
    assert name_elements("Vitamin B12") == set()
    assert name_elements("Thiamine (Vitamin B1)") == set()
    assert name_elements("Biotin (B8)") == set()
    assert name_elements("Hygromycin B solution (50 mg/ml)") == set()
    assert name_elements("PABA") == set(), "an all-letter acronym is not a formula"
    assert "I" not in name_elements("Fe(III) citrate"), "(III) is not iodine"


def test_the_allowlist_stays_small():
    assert len(KNOWN_NO_SALT_TERM) <= 7, "allowlist growing — investigate before adding"


def test_the_se_si_collapse_is_gone_from_the_corpus():
    """#279's two wrong SUBSTANCE groundings, pinned by id rather than by a set.

    `KNOWN_WRONG_PENDING_279` used to hold them, with a test asserting it stayed at
    exactly 2 and a docstring saying to delete it if it emptied. It did: the issue
    recorded that ChEBI had no term for either correct compound, and it does --
    `sodium selenate` (CHEBI:77775) and `sodium silicate` (CHEBI:60720), the
    anhydrous parents, the same tolerance `KNOWN_NO_SALT_TERM` grants elsewhere.

    Asserting the wrong ids are ABSENT, rather than deleting the coverage along
    with the set, is what stops a future import quietly reintroducing them.

    Same line scan as the fixture above, and for the same reason: parsing both
    corpora costs ~4 minutes.
    """
    import re as _re

    PREF = _re.compile(r"^\s*-?\s*preferred_term:\s*(.+?)\s*$")
    IDL = _re.compile(r"^\s*id:\s*(CHEBI:\d+)\s*$")
    wrong = {
        "CHEBI:32586": _re.compile(r"na2seo4|selenate|seo4", _re.I),  # sodium sulfate decahydrate
        "CHEBI:86477": _re.compile(r"na2sio3|silicate|sio3", _re.I),  # sodium sulfite
        "CHEBI:140435": _re.compile(r"cholesterol", _re.I),  # deuterated standard (#305)
    }
    offenders = []
    for root in ROOTS:
        if not root.is_dir():
            continue
        for path in root.rglob("*.yaml"):
            text = path.read_text(errors="replace")
            if "CHEBI:" not in text:
                continue
            name = ""
            for line in text.splitlines():
                m = PREF.match(line)
                if m:
                    name = m.group(1).strip().strip("'\"")
                    continue
                mi = IDL.match(line)
                if mi and name:
                    pattern = wrong.get(mi.group(1))
                    if pattern and pattern.search(name):
                        offenders.append((path.name, name, mi.group(1)))
                    name = ""
    assert not offenders, f"the Se/Si -> S collapse is back: {offenders[:5]}"
