"""Regressions for source names and the chemical links readers actually see."""

from pathlib import Path

import pytest
import yaml

from culturemech.ingredients import resolve_ingredient
from culturemech.render_media_pages import curie_to_url, make_env, render_one

pytestmark = pytest.mark.corpus

DATA = Path(__file__).resolve().parents[1] / "data"
NORMALIZED = DATA / "normalized_yaml"
MERGED = DATA / "merge_yaml/merged"
TERMS = ("term", "mediaingredientmech_chebi_term")


def check_withdrawn(path, name, wrong_id, tmp_path, *, stock=None):
    status, record, slug = render_one(make_env(), path, tmp_path, tmp_path, "test", force=True)
    assert status == "rendered"
    rows = record["ingredients"] if stock is None else record["solutions"][stock]["composition"]
    (row,) = [item for item in rows if item["preferred_term"] == name]
    for field in TERMS:
        assert row.get(field, {}).get("id") != wrong_id
    assert resolve_ingredient(row).identifier != wrong_id
    html = (tmp_path / f"{slug}.html").read_text()
    assert name in html
    assert curie_to_url(wrong_id) not in html
    return row, html


@pytest.mark.parametrize(
    "path",
    [
        NORMALIZED / "specialized" / f"nldm_defined{suffix}.yaml"
        for suffix in (
            "",
            "_no_iron",
            "_no_p",
            "_novitamin",
            "_ph4",
            "_ph4_5",
            "_ph5",
            "_ph6",
            "_ph7",
            "_ph8",
        )
    ]
    + [
        MERGED / f"NLDM_defined{suffix}.yaml"
        for suffix in ("", "_no_P", "_novitamin", "_pH5", "_pH8")
    ]
    + [
        NORMALIZED / "specialized" / f"sgw_northen_exometabolite_mix_{suffix}.yaml"
        for suffix in ("1", "2x", "5x")
    ]
    + [
        NORMALIZED / "specialized/soil_defined_media_sdm.yaml",
        MERGED / "SGW_Northen_Exometabolite_mix_5x.yaml",
        MERGED / "Soil_Defined_Media_(SDM).yaml",
    ],
    ids=lambda path: path.name,
)
def test_carnitine_keeps_source_cas(path, tmp_path):
    row, html = check_withdrawn(path, "Carnitine Hydrochloride", "CHEBI:91318", tmp_path)
    assert "CAS: 461-05-2" in row["notes"] and "461-05-2" in html
    assert "MW: 197.66" in row["notes"]
    assert "ols_exact" not in row["notes"]


def test_carnitine_is_unmapped_across_sources(monkeypatch):
    from unittest.mock import Mock

    import generate_sssom_mappings as sssom
    from extract_unique_ingredients import extract_unique_ingredients

    sources = Mock()
    sources.rglob.return_value = [
        NORMALIZED / "specialized/nldm_defined.yaml",
        *sorted((NORMALIZED / "specialized").glob("sgw_northen_exometabolite_mix_*.yaml")),
        NORMALIZED / "specialized/soil_defined_media_sdm.yaml",
    ]
    monkeypatch.setattr(sssom, "canonical_label", lambda _, label: label)
    name = "Carnitine Hydrochloride"
    unique = extract_unique_ingredients([sources]).set_index("ingredient_name")
    assert unique.at[name, "frequency"] == 5
    assert unique.at[name, "chebi_id"] == ""
    assert not unique.at[name, "has_chebi_mapping"]
    mappings = sssom.generate_sssom_mappings(sources, include_unmapped=True)
    matches = mappings.loc[mappings["subject_label"] == name]
    assert list(matches["predicate_id"]) == ["semapv:Unmapped"]
    assert list(matches["object_id"]) == [""]


IRON_SULFATE = {"id": "CHEBI:75832", "label": "iron(2+) sulfate (anhydrous)"}
HEPTAHYDRATE = {"id": "CHEBI:75836", "label": "iron(2+) sulfate heptahydrate"}


@pytest.mark.parametrize(
    ("path", "name", "expected"),
    [
        (NORMALIZED / "bacterial/thermovenabulum_medium.yaml", "FeSO4", IRON_SULFATE),
        (NORMALIZED / "bacterial/KOMODO_1255_THERMOVENABULUM_medium.yaml", "FeSO4", IRON_SULFATE),
        (MERGED / "thermovenabulum_medium__41e13ba4.yaml", "FeSO4", IRON_SULFATE),
        (
            NORMALIZED / "fungal/yeast_optimized_defined_medium_glucose.yaml",
            "Ferrous sulfate",
            IRON_SULFATE,
        ),
        (NORMALIZED / "archaea/caldococcus_medium.yaml", "FeSO4 x 7 H2O", HEPTAHYDRATE),
    ],
)
def test_iron_labels_match_the_existing_identifier(path, name, expected, tmp_path):
    status, record, slug = render_one(make_env(), path, tmp_path, tmp_path, "test")
    assert status == "rendered"
    (row,) = [item for item in record["ingredients"] if item["preferred_term"] == name]
    for field in TERMS:
        assert row[field] == expected
    html = (tmp_path / f"{slug}.html").read_text()
    assert expected["label"] in html and curie_to_url(expected["id"]) in html
    assert "iron(II) sulfate heptahydrate" not in html


def test_b12_label_has_the_specificity_of_the_source():
    path = NORMALIZED / "bacterial/TOGO_M403_Modified_HNW_Medium.yaml"
    row = yaml.safe_load(path.read_text())["solutions"][2]["composition"][7]
    assert row["preferred_term"] == "Vitamin B12"
    for field in TERMS:
        assert row[field] == {"id": "CHEBI:176843", "label": "vitamin B12"}


@pytest.mark.parametrize(
    ("source", "name", "wrong_id", "stock"),
    [
        ("bacterial/mab1_medium", "Yeast extract", "CHEBI:86075", None),
        ("archaea/methanobacterium_medium_ii_with_formae", "MnSO4 x n H2O", "CHEBI:86360", 0),
        ("bacterial/TOGO_M1070_Acidithrix_Ferrooydans_Medium", "MnSO4 x n H2O", "CHEBI:86360", 1),
        ("bacterial/mb_medium_with_formate", "MnSO4 x n H2O", "CHEBI:86360", 0),
        ("algae/2x_erdschreibers_medium", "Na2HPO4 x 7 H2O", "CHEBI:34683", None),
        ("algae/erdschreibers_medium", "Na2HPO4 x 7 H2O", "CHEBI:34683", None),
    ],
)
def test_yeast_and_hydrates_keep_the_source_name(source, name, wrong_id, stock, tmp_path):
    check_withdrawn(NORMALIZED / f"{source}.yaml", name, wrong_id, tmp_path, stock=stock)


@pytest.mark.parametrize(
    ("path", "name", "wrong_id"),
    [
        (NORMALIZED / "algae/pe.yaml", "Disodium hydrogen phosphate dodecahydrate", "CHEBI:86416"),
        (MERGED / "PE.yaml", "Disodium hydrogen phosphate dodecahydrate", "CHEBI:86416"),
        (NORMALIZED / "bacterial/lowenstein_jensen_medium.yaml", "Magnesium citrate", "CHEBI:6637"),
        (MERGED / "lowenstein_jensen_medium__f8a67c53.yaml", "Magnesium citrate", "CHEBI:6637"),
    ],
)
def test_phosphate_or_citrate_has_no_unrelated_manual_mapping(path, name, wrong_id, tmp_path):
    row, _ = check_withdrawn(path, name, wrong_id, tmp_path)
    assert "curation_metadata" not in row or row.get("term")


@pytest.mark.parametrize(
    ("path", "stock"),
    [
        (NORMALIZED / "bacterial/TOGO_M969_Peat_Medium_1_For_Methanoregura_Boonei.yaml", None),
        (MERGED / "PEAT_MEDIUM_1_FOR_METHANOREGURA_BOONEI.yaml", None),
        (NORMALIZED / "archaea/TOGO_M970_Peat_Medium_2_For_Methanobacteria.yaml", 2),
    ],
)
def test_disodium_nitrilotriacetic_stock_keeps_its_qualifier(path, stock, tmp_path):
    name = "0.5 M Nitrilotriacetic acid, disodium salt"
    check_withdrawn(path, name, "CHEBI:132766", tmp_path, stock=stock)


def test_trisodium_nitrilotriacetic_entry_keeps_its_link(tmp_path):
    path = NORMALIZED / "bacterial/TOGO_M513_A1_Medium.yaml"
    status, record, slug = render_one(make_env(), path, tmp_path, tmp_path, "test")
    assert status == "rendered"
    (row,) = [
        item
        for item in record["ingredients"]
        if item["preferred_term"] == "Nitrilotriacetic acid, trisodium salt"
    ]
    for field in TERMS:
        assert row[field]["id"] == "CHEBI:132766"
    assert curie_to_url("CHEBI:132766") in (tmp_path / f"{slug}.html").read_text()
