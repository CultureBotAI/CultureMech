"""Regression checks for comparing recipe names with their own ChEBI terms (#278)."""

import sys

import audit_grounding_consistency as audit
import pytest
import yaml

from culturemech.ingredients.chebi_structures import Structure


@pytest.mark.parametrize(
    "name,label,formula,charge,expected",
    [
        (
            "Magnesium Sulfate Heptahydrate",
            "potassium aluminium sulfate",
            "Al.K.2O4S",
            "0",
            "element",
        ),
        ("MgSO4", "magnesium potassium sulfate", "K.Mg.O4S", "0", "element"),
        ("magnesium sulfate", "potassium magnesium sulfate", "K.Mg.O4S", "0", "element"),
        ("Na2HPO4 x 12 H2O", "disodium hydrogenphosphate", "HO4P.2Na", "0", "hydration"),
        (
            "EDTA disodium salt dihydrate",
            "EDTA disodium salt (anhydrous)",
            "C10H14N2Na2O8",
            "0",
            "hydration",
        ),
        ("KNO3", "nitrate", "NO3", "-1", "salt/ion"),
        ("ammonium nitrate", "nitrate", "NO3", "-1", "salt/ion"),
    ],
)
def test_known_contradictions(name, label, formula, charge, expected):
    assert expected in audit.contradictions(name, Structure("CHEBI:1", label, formula, "", charge))


@pytest.mark.parametrize(
    "name,label,formula,charge",
    [
        ("Na2HPO4・12H2O", "disodium hydrogenphosphate dodecahydrate", "12H2O.HO4P.2Na", "0"),
        ("Na2HPO4 × 12 H2O", "disodium hydrogenphosphate dodecahydrate", "H25Na2O16P", "0"),
        ("sodium phosphate hydrate", "disodium hydrogenphosphate", "HO4P.2Na", "0"),
        ("VOSO4·xH2O", "vanadyl sulfate", "O4S.OV", "0"),
        ("KNO3", "potassium nitrate", "K.NO3", "0"),
        ("Fe x 6 H2O", "iron(2+) hexahydrate", "6H2O.Fe", "2"),
        ("MnO4", "permanganate", "MnO4", "-1"),
        ("nitrate", "nitrate", "NO3", "-1"),
        ("Fe(III)", "iron(3+)", "Fe", "3"),
        ("NaOAc", "sodium acetate", "C2H3O2.Na", "0"),
        ("UPW", "water", "H2O", "0"),
        ("MnSO4 x xH2O", "manganese(II) sulfate", "Mn.O4S", "0"),
        (
            "Al2(SO4)3K2SO4 x 24 H2O",
            "potassium aluminium sulfate dodecahydrate",
            "12H2O.Al.K.2O4S",
            "0",
        ),
        ("Vitamin B12", "cobalamin", "C63H88CoN14O14P", "0"),
    ],
)
def test_agreement_or_insufficient_information(name, label, formula, charge):
    assert not audit.contradictions(name, Structure("CHEBI:1", label, formula, "", charge))


def test_scan_groups_nested_stock_and_standalone_copies(tmp_path):
    row = {"preferred_term": "Na2HPO4 x 12 H2O", "term": {"id": "CHEBI:34683"}}
    case = ("Na2HPO4 x 12 H2O", "CHEBI:34683", "hydration")
    path = tmp_path / "stock.yaml"
    path.write_text(
        yaml.safe_dump(
            {"composition": [row], "solutions": [{"solutions": [{"composition": [row]}]}]}
        )
    )
    assert audit.scan([tmp_path]) == {case}
    path.write_text(
        yaml.safe_dump(
            {
                "ingredients": [
                    {
                        "preferred_term": row["preferred_term"],
                        "mediaingredientmech_chebi_term": row["term"],
                    }
                ]
            }
        )
    )
    assert audit.scan([tmp_path]) == set()


def test_cli_checks_distinct_cases_across_files(tmp_path, monkeypatch):
    root = tmp_path / "data"
    root.mkdir()
    original = root / "first.yaml"
    doc = {"ingredients": [{"preferred_term": "KNO3", "term": {"id": "CHEBI:17632"}}]}
    original.write_text(yaml.safe_dump(doc))
    baseline = tmp_path / "baseline.tsv"
    output = tmp_path / "actual.tsv"
    monkeypatch.setattr(audit, "BASELINE", baseline)
    header = "name\tlinked_id\tkind\n"
    baseline.write_text(header)
    args = ["--check", "--yaml-dir", str(root), "--out", str(output)]
    assert audit.main(args) == 1
    assert output.read_text().splitlines() == [
        header.rstrip(),
        "KNO3\tCHEBI:17632\telement",
        "KNO3\tCHEBI:17632\tsalt/ion",
    ]
    baseline.write_bytes(output.read_bytes())
    assert audit.main(args) == 0
    original.rename(root / "renamed.yaml")
    (root / "regenerated.yaml").write_text(yaml.safe_dump({"composition": doc["ingredients"] * 2}))
    assert audit.main(args) == 0
    # Removing a reviewed kind reactivates just that case.
    baseline.write_text(header + "KNO3\tCHEBI:17632\telement\n")
    assert audit.main(args) == 1
    assert audit.baseline_differences(audit.scan([root])) == [
        "New case: KNO3\tCHEBI:17632\tsalt/ion"
    ]
    baseline.write_bytes(output.read_bytes())
    (root / "new.yaml").write_text(
        yaml.safe_dump(
            {"ingredients": [{"preferred_term": "Na2HPO4 x 12 H2O", "term": {"id": "CHEBI:34683"}}]}
        )
    )
    assert audit.main(args) == 1


@pytest.mark.parametrize("replace_case", [False, True])
def test_lost_case_reports_its_reviewed_line(tmp_path, monkeypatch, capsys, replace_case):
    baseline = tmp_path / "grounding_contradictions.tsv"
    baseline.write_text("name\tlinked_id\tkind\n\nNa2HPO4 x 12 H2O\tCHEBI:34683\thydration\n")
    monkeypatch.setattr(audit, "BASELINE", baseline)
    name = "Na2HPO4 x 2 H2O" if replace_case else "Na2HPO4"
    (tmp_path / "recipe.yaml").write_text(
        yaml.safe_dump({"ingredients": [{"preferred_term": name, "term": {"id": "CHEBI:34683"}}]})
    )
    assert audit.main(["--check", "--yaml-dir", str(tmp_path)]) == 1
    message = capsys.readouterr().out
    assert "grounding_contradictions.tsv:3" in message
    assert "Na2HPO4 x 12 H2O\tCHEBI:34683\thydration" in message
    if replace_case:
        assert "Na2HPO4 x 2 H2O\tCHEBI:34683\thydration" in message


def test_corpus_links_resolve_without_an_ontology_service(monkeypatch):
    # This term is used by the corpus but absent from the website's original structure index.
    monkeypatch.setitem(sys.modules, "oaklib", None)
    terms = audit.chebi_terms({"CHEBI:39745"})
    phosphate = terms["CHEBI:39745"]
    assert (phosphate.label, phosphate.formula, phosphate.charge) == (
        "dihydrogenphosphate",
        "H2O4P",
        "-1",
    )
    with pytest.raises(ValueError, match="CHEBI:99999999"):
        audit.chebi_terms({"CHEBI:99999999"})


def test_salt_can_have_the_same_elements_as_the_ion():
    # Ammonium carbamate and carbamate both contain only C, H, N and O.
    term = Structure("CHEBI:1", "carbamate", "CH2NO2", "", "-1")
    assert audit.contradictions("ammonium carbamate", term) == ("salt/ion",)


def test_water_alone_is_not_a_salt_counterion():
    term = Structure("CHEBI:1", "iron(2+)", "Fe", "", "2")
    assert audit.contradictions("Fe x 6 H2O", term) == ("hydration",)


def test_empty_corpus_cannot_pass(tmp_path):
    with pytest.raises(ValueError, match="No recipe YAML"):
        audit.scan([tmp_path])


def test_current_recipe_groundings(corpus_yaml_loader):
    findings = audit.scan(audit.ROOTS, cached_doc=corpus_yaml_loader)
    differences = audit.baseline_differences(findings)
    assert not differences, "\n".join(differences)
