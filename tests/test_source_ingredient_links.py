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
    row, = [item for item in rows if item["preferred_term"] == name]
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
        for suffix in ("", "_no_iron", "_no_p", "_novitamin", "_ph4", "_ph4_5", "_ph5", "_ph6", "_ph7", "_ph8")
    ] + [
        MERGED / f"NLDM_defined{suffix}.yaml"
        for suffix in ("", "_no_P", "_novitamin", "_pH5", "_pH8")
    ],
    ids=lambda path: path.name,
)
def test_nldm_carnitine_keeps_source_cas(path, tmp_path):
    row, html = check_withdrawn(path, "Carnitine Hydrochloride", "CHEBI:91318", tmp_path)
    assert "CAS: 461-05-2" in row["notes"] and "461-05-2" in html
    assert "MW: 197.66" in row["notes"]
    assert "ols_exact" not in row["notes"]
