"""Tests for the MIM SSSOM divergence audit (#256).

The join is the whole risk here. Matching CultureMech ingredients to MIM subjects
by name is easy to get subtly wrong in a way that manufactures disagreements —
and because this is a ratchet, a manufactured disagreement gets baked into the
baseline. So the tests concentrate on the two places the join can lie: which slot
holds our CHEBI, and which SSSOM predicates count as a grounding verdict.
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))


def _load():
    path = REPO_ROOT / "scripts" / "audit_mim_sssom_divergence.py"
    spec = importlib.util.spec_from_file_location("audit_mim_sssom_divergence", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["audit_mim_sssom_divergence"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def aud():
    return _load()


SSSOM_HEADER = """\
# curie_map:
#   CHEBI: "http://purl.obolibrary.org/obo/CHEBI_"
# mapping_set_version: "2026-08-18"
"""
COLUMNS = "subject_id\tsubject_label\tpredicate_id\tobject_id\tobject_label\n"


def _sssom(tmp_path: Path, rows: list[tuple[str, str, str, str]]) -> Path:
    path = tmp_path / "ingredient_mappings.sssom.tsv"
    body = "".join(
        f"MIM:{label.replace(' ', '_')}\t{label}\t{pred}\t{obj}\t{obj_label}\n"
        for label, pred, obj, obj_label in rows
    )
    path.write_text(SSSOM_HEADER + COLUMNS + body)
    return path


def _corpus(tmp_path: Path, docs: list[dict]) -> Path:
    root = tmp_path / "corpus"
    (root / "bacterial").mkdir(parents=True)
    for i, doc in enumerate(docs):
        (root / "bacterial" / f"r{i}.yaml").write_text(yaml.safe_dump(doc))
    return root


def _by_finding(rows):
    return {r["finding"]: r for r in rows}


# --- which slot holds our CHEBI -------------------------------------------


def test_a_mediadive_term_id_does_not_hide_the_chebi_grounding(aud, tmp_path):
    """The bug that made 24,400 rows look divergent when they are not.

    MediaDive-derived records keep the source's own id in `term.id` and the
    ontology grounding in `chebi_term.id`. Reading only `term.id` compares
    `mediadive.compound:5` against MIM's CHEBI and reports a disagreement that
    does not exist.
    """
    sssom = _sssom(tmp_path, [("Glucose", "skos:exactMatch", "CHEBI:17234", "glucose")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "Glucose",
                        "term": {"id": "mediadive.compound:5", "label": "Glucose"},
                        "chebi_term": {"id": "CHEBI:17234", "label": "glucose"},
                    }
                ]
            }
        ],
    )

    rows, version, _ = aud.audit(corpus, sssom)
    assert rows == []
    assert version == "2026-08-18"


def test_a_chebi_in_the_term_slot_is_still_found(aud, tmp_path):
    """Records without a MediaDive lineage put CHEBI directly in `term`."""
    sssom = _sssom(tmp_path, [("Glucose", "skos:exactMatch", "CHEBI:17234", "glucose")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {"preferred_term": "Glucose", "term": {"id": "CHEBI:17234", "label": "glucose"}}
                ]
            }
        ],
    )
    rows, _, _ = aud.audit(corpus, sssom)
    assert rows == []


def test_a_real_divergence_is_reported(aud, tmp_path):
    sssom = _sssom(
        tmp_path, [("EDTA", "skos:exactMatch", "CHEBI:4735", "ethylenediaminetetraacetic acid")]
    )
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "EDTA",
                        "chebi_term": {"id": "CHEBI:64755", "label": "EDTA(2-)"},
                    }
                ]
            }
        ],
    )
    rows, _, _ = aud.audit(corpus, sssom)
    finding = _by_finding(rows)["DIVERGENT"]
    assert finding["mim_id"] == "CHEBI:4735"
    assert "CHEBI:64755" in finding["our_ids"]
    assert finding["our_label_asserted"] == "CHEBI:64755=EDTA(2-)"


# --- which SSSOM predicates count -----------------------------------------


@pytest.mark.parametrize("predicate", ["skos:narrowMatch", "skos:broadMatch", "skos:closeMatch"])
def test_only_exact_matches_are_treated_as_a_grounding_verdict(aud, tmp_path, predicate):
    """A narrowMatch asserts a relationship, not an identity.

    MIM maps `Dry cow-manure` narrowMatch to `ENVO:00003031 animal manure`.
    Treating that as a grounding would manufacture a disagreement with any
    sensible CHEBI we hold.
    """
    sssom = _sssom(tmp_path, [("EDTA", predicate, "CHEBI:4735", "EDTA acid")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "EDTA",
                        "chebi_term": {"id": "CHEBI:64755", "label": "EDTA(2-)"},
                    }
                ]
            }
        ],
    )
    assert aud.audit(corpus, sssom)[0] == []


def test_a_name_mim_maps_two_ways_is_skipped_not_guessed(aud, tmp_path):
    """MIM has not settled it, so there is no verdict to compare against."""
    sssom = _sssom(
        tmp_path,
        [
            ("Citrate", "skos:exactMatch", "CHEBI:16947", "citrate(3-)"),
            ("Citrate", "skos:exactMatch", "CHEBI:30769", "citric acid"),
        ],
    )
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {"preferred_term": "Citrate", "chebi_term": {"id": "CHEBI:99999", "label": "x"}}
                ]
            }
        ],
    )
    assert aud.audit(corpus, sssom)[0] == []


def test_a_non_chebi_object_is_not_a_chebi_verdict(aud, tmp_path):
    sssom = _sssom(
        tmp_path,
        [
            (
                "Dry cow-manure",
                "skos:exactMatch",
                "kgmicrobe.ingredient:dry_cow-manure",
                "Dry cow-manure",
            )
        ],
    )
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "Dry cow-manure",
                        "chebi_term": {"id": "CHEBI:12345", "label": "x"},
                    }
                ]
            }
        ],
    )
    assert aud.audit(corpus, sssom)[0] == []


# --- the other two findings -----------------------------------------------


def test_one_name_grounded_two_ways_is_an_internal_split(aud, tmp_path):
    """Independent of MIM, and the class most often a plain mistake:
    `dipotassium phosphate` is CHEBI:131527 on 475 rows and CHEBI:63036 on 1."""
    sssom = _sssom(tmp_path, [])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "Vitamin B12",
                        "chebi_term": {"id": "CHEBI:17439", "label": "a"},
                    }
                ]
            },
            {
                "ingredients": [
                    {
                        "preferred_term": "vitamin b12",
                        "chebi_term": {"id": "CHEBI:176843", "label": "b"},
                    }
                ]
            },
        ],
    )
    finding = _by_finding(aud.audit(corpus, sssom)[0])["INTERNAL_SPLIT"]
    assert finding["rows"] == "2"
    assert "CHEBI:17439" in finding["our_ids"] and "CHEBI:176843" in finding["our_ids"]
    assert "MIM has no opinion" in finding["detail"]


def test_a_split_says_whether_mim_adjudicates_it(aud, tmp_path):
    sssom = _sssom(tmp_path, [("Citric Acid", "skos:exactMatch", "CHEBI:30769", "citric acid")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "Citric Acid",
                        "chebi_term": {"id": "CHEBI:30769", "label": "citric acid"},
                    }
                ]
            },
            {
                "ingredients": [
                    {
                        "preferred_term": "Citric acid",
                        "chebi_term": {"id": "CHEBI:53258", "label": "other"},
                    }
                ]
            },
        ],
    )
    finding = _by_finding(aud.audit(corpus, sssom)[0])["INTERNAL_SPLIT"]
    assert "MIM matches one of them" in finding["detail"]


def test_a_name_mim_grounds_and_we_do_not_is_reported(aud, tmp_path):
    sssom = _sssom(tmp_path, [("Biotin", "skos:exactMatch", "CHEBI:15956", "biotin")])
    corpus = _corpus(tmp_path, [{"ingredients": [{"preferred_term": "Biotin"}]}])
    finding = _by_finding(aud.audit(corpus, sssom)[0])["MISSING_GROUNDING"]
    assert finding["mim_id"] == "CHEBI:15956"
    assert finding["our_ids"] == ""


def test_a_partly_grounded_name_still_reports_its_bare_rows(aud, tmp_path):
    """The gap: requiring the name to be WHOLLY ungrounded hid 96 rows.

    184 names carry some grounded rows and some bare ones; MIM has an opinion on
    48 of them. `Pyrrole-2-carboxylic acid` is grounded on 1 row and bare on 18 —
    the cheapest possible fix, since MIM has decided and most rows already agree.
    """
    sssom = _sssom(tmp_path, [("Biotin", "skos:exactMatch", "CHEBI:15956", "biotin")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {
                        "preferred_term": "Biotin",
                        "chebi_term": {"id": "CHEBI:15956", "label": "biotin"},
                    }
                ]
            },
            {"ingredients": [{"preferred_term": "biotin"}]},
            {"ingredients": [{"preferred_term": "Biotin"}]},
        ],
    )
    finding = _by_finding(aud.audit(corpus, sssom)[0])["MISSING_GROUNDING"]
    assert finding["rows"] == "2"
    assert "1 are grounded" in finding["detail"]


def test_hydrates_are_not_folded_into_their_anhydrous_form(aud, tmp_path):
    """Normalization folds whitespace and hyphens only.

    `CaCl2 x 2 H2O` and `CaCl2` are different substances, and #256 records that
    the hydrate is sometimes the term we model better than MIM. Folding digits or
    punctuation would hide exactly that.
    """
    assert aud.normalize_name("CaCl2 x 2 H2O") != aud.normalize_name("CaCl2")
    assert aud.normalize_name("Sodium-acetate") == aud.normalize_name("sodium acetate")
    assert aud.normalize_name("  Yeast   extract ") == aud.normalize_name("yeast_extract")


# --- reagents live in three places ----------------------------------------


@pytest.mark.parametrize(
    "doc",
    [
        {
            "ingredients": [
                {"preferred_term": "EDTA", "chebi_term": {"id": "CHEBI:64755", "label": "EDTA(2-)"}}
            ]
        },
        {
            "composition": [
                {"preferred_term": "EDTA", "chebi_term": {"id": "CHEBI:64755", "label": "EDTA(2-)"}}
            ]
        },
        {
            "solutions": [
                {
                    "preferred_term": "S",
                    "composition": [
                        {
                            "preferred_term": "EDTA",
                            "chebi_term": {"id": "CHEBI:64755", "label": "EDTA(2-)"},
                        }
                    ],
                }
            ]
        },
    ],
)
def test_every_reagent_location_is_compared(aud, tmp_path, doc):
    """Stock-solution records keep reagents in a top-level `composition:`, so an
    ingredients-only comparison would silently exempt them from the gate."""
    sssom = _sssom(tmp_path, [("EDTA", "skos:exactMatch", "CHEBI:4735", "EDTA acid")])
    rows, _, _ = aud.audit(_corpus(tmp_path, [doc]), sssom)
    assert _by_finding(rows)["DIVERGENT"]["mim_id"] == "CHEBI:4735"


# --- the gate -------------------------------------------------------------


def test_the_gate_fails_when_a_baseline_is_exceeded(aud, tmp_path):
    sssom = _sssom(tmp_path, [("EDTA", "skos:exactMatch", "CHEBI:4735", "EDTA acid")])
    corpus = _corpus(
        tmp_path,
        [
            {
                "ingredients": [
                    {"preferred_term": "EDTA", "chebi_term": {"id": "CHEBI:64755", "label": "x"}}
                ]
            }
        ],
    )
    argv = [
        "--normalized-dir",
        str(corpus),
        "--sssom",
        str(sssom),
        "--out",
        str(tmp_path / "r.tsv"),
    ]
    assert aud.main([*argv, "--max-divergent", "1"]) == 0
    assert aud.main([*argv, "--max-divergent", "0"]) == 1


def test_a_missing_sssom_fails_with_a_usable_message(aud, tmp_path):
    with pytest.raises(SystemExit, match="MIM SSSOM not found"):
        aud.audit(tmp_path, tmp_path / "absent.tsv")


# --- synonym matching, opt-in (#304) --------------------------------------


def _sssom_with_other(tmp_path: Path, rows):
    """SSSOM fixture carrying the `other` alias column."""
    path = tmp_path / "ingredient_mappings.sssom.tsv"
    header = SSSOM_HEADER + (
        "subject_id\tsubject_label\tpredicate_id\tobject_id\tobject_label\tother\n"
    )
    body = "".join(
        f"MIM:{label.replace(' ', '_')}\t{label}\tskos:exactMatch\t{obj}\t{obj_label}\t{other}\n"
        for label, obj, obj_label, other in rows
    )
    path.write_text(header + body)
    return path


def test_synonyms_are_ignored_unless_asked_for(aud, tmp_path):
    sssom = _sssom_with_other(
        tmp_path, [("KH2PO4", "CHEBI:63036", "potassium dihydrogen phosphate", "MKP")]
    )
    index, _ = aud.load_sssom(sssom)
    assert "mkp" not in index
    index, _ = aud.load_sssom(sssom, match_synonyms=True)
    assert index["mkp"][0] == "CHEBI:63036"


def test_cas_numbers_are_not_synonyms(aud, tmp_path):
    """`other` mixes aliases with CAS registry ids; an id is not a name."""
    sssom = _sssom_with_other(
        tmp_path, [("D-lyxose", "CHEBI:62318", "D-lyxose", "CAS:1114-34-7|D-Lyx")]
    )
    index, _ = aud.load_sssom(sssom, match_synonyms=True)
    assert "d lyx" in index
    assert not any(k.startswith("cas") for k in index)


def test_trait_annotations_in_other_are_not_synonyms(aud, tmp_path):
    """MIM's `other` also carries organism traits that leaked in — `carbon
    source: acetate` is not another name for the ingredient."""
    sssom = _sssom_with_other(
        tmp_path,
        [("Acetate", "CHEBI:30089", "acetate", "carbon source: acetate|produces: alanosine|AcOH")],
    )
    index, _ = aud.load_sssom(sssom, match_synonyms=True)
    assert "acoh" in index
    assert not any("carbon source" in k or "produces" in k for k in index)


def test_an_alias_mapping_two_ways_is_dropped(aud, tmp_path):
    """Same rule as an ambiguous label: MIM has not settled it."""
    sssom = _sssom_with_other(
        tmp_path,
        [("A", "CHEBI:1", "a", "shared"), ("B", "CHEBI:2", "b", "shared")],
    )
    index, _ = aud.load_sssom(sssom, match_synonyms=True)
    assert "shared" not in index


def test_a_label_beats_an_alias(aud, tmp_path):
    """56 aliases contradict some row's label — `threonine` is MIM's label for
    CHEBI:26986 and an alias of CHEBI:16857. The label is the primary assertion."""
    sssom = _sssom_with_other(
        tmp_path,
        [
            ("threonine", "CHEBI:26986", "threonine", ""),
            ("L-threonine", "CHEBI:16857", "L-threonine", "threonine"),
        ],
    )
    index, _ = aud.load_sssom(sssom, match_synonyms=True)
    assert index["threonine"][0] == "CHEBI:26986"


def test_alias_filters_are_a_guard_not_a_filter(aud, tmp_path):
    """Pin the measured claim in `_CAS_TOKEN`'s comment (#359).

    Both filters drop tokens, and today neither can change a finding: a dropped
    token keeps its prefix, so `carbon source: acetate` normalizes to
    `carbon source acetate`, which cannot collide with an ingredient name. The
    two tests above prove the tokens are dropped; this one proves that dropping
    them is what makes NO difference — so nobody reads the blocklist as the
    thing protecting the index. What protects it is the ambiguity rule and
    label-beats-alias, both of which have their own tests.

    If this ever fails, the filters have become load-bearing: say so in the
    comment rather than deleting the test.
    """
    sssom = _sssom_with_other(
        tmp_path,
        [("Acetate", "CHEBI:30089", "acetate", "CAS:64-19-7|carbon source: acetate|AcOH")],
    )
    guarded, _ = aud.load_sssom(sssom, match_synonyms=True)

    never = re.compile(r"^(?!)")
    cas, trait = aud._CAS_TOKEN, aud._TRAIT_TOKEN
    aud._CAS_TOKEN, aud._TRAIT_TOKEN = never, never
    try:
        unguarded, _ = aud.load_sssom(sssom, match_synonyms=True)
    finally:
        aud._CAS_TOKEN, aud._TRAIT_TOKEN = cas, trait

    # The filters do drop the tokens...
    assert set(unguarded) - set(guarded) == {"cas:64 19 7", "carbon source: acetate"}
    # The colon survives normalization, which is why these keys are unreachable:
    # no ingredient name in this corpus carries one.
    assert all(":" in key for key in set(unguarded) - set(guarded))
    # ...and every key an ingredient name could ever reach is identical.
    assert guarded == {k: v for k, v in unguarded.items() if k in guarded}


def test_the_filter_yield_is_reported_so_a_rotted_blocklist_is_visible(aud, tmp_path):
    """The counts existed only in a one-off script before #359."""
    sssom = _sssom_with_other(
        tmp_path,
        [("Acetate", "CHEBI:30089", "acetate", "CAS:64-19-7|produces: alanosine|AcOH|HOAc")],
    )
    counts: Counter = Counter()
    aud.load_sssom(sssom, match_synonyms=True, yield_counts=counts)
    assert counts["kept"] == 2
    assert counts["dropped_cas"] == 1
    assert counts["dropped_trait"] == 1

    corpus = _corpus(tmp_path, [{"ingredients": [{"preferred_term": "AcOH"}]}])
    _, _, coverage = aud.audit(corpus, sssom, match_synonyms=True)
    assert coverage["alias_kept"] == 2
    assert coverage["alias_dropped_cas"] == 1


def test_a_gated_run_refuses_synonym_matching_instead_of_misreporting(aud, tmp_path, capsys):
    """#361: the baselines are calibrated for label-only matching.

    Gated + `--match-synonyms` fails on visibility, not on any corpus change,
    and the FAIL message blames "a new grounding" that was never made — which
    invites the one repair that must never happen, raising the baseline. Refuse
    instead. Refusing is also why this must not silently DROP the gate: that
    would let a real regression through unnoticed.
    """
    sssom = _sssom(tmp_path, [("Glucose", "skos:exactMatch", "CHEBI:17234", "glucose")])
    corpus = _corpus(tmp_path, [{"ingredients": [{"preferred_term": "Glucose"}]}])
    argv = [
        "--normalized-dir",
        str(corpus),
        "--sssom",
        str(sssom),
        "--out",
        str(tmp_path / "out.tsv"),
    ]

    # Ungated, the flag is fine.
    assert aud.main([*argv, "--match-synonyms"]) == 0
    # Gated, it refuses — distinctly from the 1 a real breach returns.
    assert aud.main([*argv, "--match-synonyms", "--max-divergent", "5"]) == 2
    assert aud.main([*argv, "--match-synonyms", "--max-split", "44"]) == 2
    assert "cannot be combined" in capsys.readouterr().err
    # The gate alone still works.
    assert aud.main([*argv, "--max-divergent", "5"]) == 0


def test_inclusive_disagreement_counts_only_mismatched_rows_without_changing_gate(
    aud, tmp_path, capsys
):
    sssom = _sssom(
        tmp_path,
        [(name, "skos:exactMatch", "CHEBI:1", name) for name in ("Single", "Split", "Neither")],
    )
    rows = [
        {"preferred_term": name, "term": {"id": f"CHEBI:{cid}"}}
        for name, ids in [("Single", "22"), ("Split", "112"), ("Neither", "23"), ("Other", "23")]
        for cid in ids
    ]
    rows.append({"preferred_term": "Split"})
    corpus = _corpus(tmp_path, [{"ingredients": rows}])
    args = ["--normalized-dir", str(corpus), "--sssom", str(sssom), "--out", str(tmp_path / "out")]
    assert aud.main([*args, "--max-divergent", "1", "--max-split", "3"]) == 0
    output = capsys.readouterr().out
    assert re.search(r"DIVERGENT\s+1 names \(2 rows\)", output)
    assert "Disagreement including splits: 3 names (5 rows)" in output
    assert aud.main([*args, "--max-divergent", "0"]) == 1


def test_report_is_written_only_when_requested(aud, tmp_path, monkeypatch):
    sssom = _sssom(tmp_path, [("Example", "skos:exactMatch", "CHEBI:1", "Example")])
    corpus = _corpus(tmp_path, [{"ingredients": [{"preferred_term": "Example"}]}])
    report = tmp_path / "report.tsv"
    report.write_text("previous report\n")
    monkeypatch.setattr(aud, "DEFAULT_OUT", report)
    args = ["--normalized-dir", str(corpus), "--sssom", str(sssom)]
    assert aud.main(args) == 0
    assert report.read_text() == "previous report\n"
    separate = tmp_path / "copy.tsv"
    assert aud.main([*args, "--out", str(separate)]) == 0
    assert "MISSING_GROUNDING" in separate.read_text()
    assert report.read_text() == "previous report\n"
    assert aud.main([*args, "--out"]) == 0
    assert report.read_bytes() == separate.read_bytes()


def test_default_reads_pinned_git_object_even_with_a_different_working_file(
    aud, tmp_path, monkeypatch, capsys
):
    import subprocess

    from culturemech.ingredients.mim_label_index import get_default_mim_label_index

    corpus = _corpus(tmp_path, [{"ingredients": [{"preferred_term": "Example"}]}])
    live = _sssom(tmp_path, [("Elsewhere", "skos:exactMatch", "CHEBI:2", "Elsewhere")])
    monkeypatch.setattr(aud, "DEFAULT_SSSOM", live)
    monkeypatch.setattr(aud, "DEFAULT_OUT", tmp_path / "report.tsv")
    commit = get_default_mim_label_index().metadata["source_commit"]

    def pinned(command, **kwargs):
        assert command[-1] == f"{commit}:mappings/ingredient_mappings.sssom.tsv"
        return SSSOM_HEADER + COLUMNS + "MIM:1\tExample\tskos:exactMatch\tCHEBI:1\tExample\n"

    monkeypatch.setattr(subprocess, "check_output", pinned)
    assert aud.main(["--normalized-dir", str(corpus)]) == 0
    out = capsys.readouterr().out
    assert commit in out
    assert re.search(r"MISSING_GROUNDING\s+1 names", out)
    assert not (tmp_path / "report.tsv").exists()


def test_missing_pin_does_not_fall_back_to_the_working_file(aud, tmp_path, monkeypatch):
    live = _sssom(tmp_path, [("Example", "skos:exactMatch", "CHEBI:1", "Example")])
    monkeypatch.setattr(aud, "DEFAULT_SSSOM", live)
    monkeypatch.setattr(aud, "DEFAULT_OUT", tmp_path / "report.tsv")
    with pytest.raises(SystemExit, match="pinned MIM SSSOM"):
        aud.main(["--mim-repo", str(tmp_path / "absent")])
    assert not (tmp_path / "report.tsv").exists()


@pytest.mark.parametrize(
    "problem", ["missing", "empty", "denied", "unreadable", "invalid", "scalar"]
)
def test_incomplete_corpus_preserves_report(aud, tmp_path, monkeypatch, capsys, problem):
    corpus = tmp_path / "corpus"
    expected = str(corpus)
    if problem == "empty":
        corpus.mkdir()
    elif problem != "missing":
        _corpus(tmp_path, [{"ingredients": []}])
        category = corpus / "other"
        category.mkdir()
        damaged = category / "bad.yaml"
        expected = str(damaged)
        if problem == "denied":
            expected = str(category)
            list_dir = Path.iterdir

            def deny_category(path):
                if path == category:
                    raise PermissionError(f"Cannot list {path}")
                return list_dir(path)

            monkeypatch.setattr(Path, "iterdir", deny_category)
        elif problem == "unreadable":
            damaged.symlink_to(category / "missing-target")
        else:
            damaged.write_text("notes: [" if problem == "invalid" else "unparsed record")
    report = tmp_path / "report.tsv"
    report.write_bytes(b"last good report\n")
    table = _sssom(tmp_path, [])
    status = aud.main(
        ["--normalized-dir", str(corpus), "--sssom", str(table), "--out", str(report)]
    )
    assert status != 0
    assert expected in capsys.readouterr().err
    assert report.read_bytes() == b"last good report\n"


@pytest.mark.parametrize("missing", ["predicate_id", "subject_label", "object_id", "object_label"])
def test_incomplete_table_preserves_report(aud, tmp_path, capsys, missing):
    table = _sssom(tmp_path, [])
    fields = [field for field in COLUMNS.strip().split("\t") if field != missing]
    table.write_text(SSSOM_HEADER + "\t".join(fields) + "\n")
    corpus = _corpus(tmp_path, [{"ingredients": []}])
    report = tmp_path / "report.tsv"
    report.write_bytes(b"last good report\n")
    assert (
        aud.main(["--normalized-dir", str(corpus), "--sssom", str(table), "--out", str(report)])
        != 0
    )
    assert missing in capsys.readouterr().err
    assert report.read_bytes() == b"last good report\n"


@pytest.mark.parametrize(
    "extra",
    [[], ["--sssom", "source tables/MIM.tsv", "--out", "private reports/my comparison.tsv"]],
)
def test_just_recipe_forwards_each_argument(tmp_path, extra):
    # Capture the actual argv from just without accessing the corpus or a sibling checkout.
    uv = tmp_path / "uv"
    uv.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\n")
    uv.chmod(0o755)
    run = subprocess.run(
        ["just", "--no-dotenv", "audit-mim-sssom", *extra],
        cwd=REPO_ROOT,
        env={**os.environ, "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"]},
        capture_output=True,
        text=True,
        check=True,
    )
    assert run.stdout.splitlines() == [
        "run",
        "--extra",
        "dev",
        "python",
        "scripts/audit_mim_sssom_divergence.py",
        "--max-divergent",
        "5",
        "--max-split",
        "44",
        *extra,
    ]
