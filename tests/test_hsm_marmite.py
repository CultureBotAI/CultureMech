"""The CCAP HSM heading describes stock 3, not an ingredient called Sterile (#676)."""

from pathlib import Path

import pytest
import yaml

from culturemech.merge.fingerprint import RecipeFingerprinter

DATA = Path(__file__).resolve().parents[1] / "data"
PDF = "https://www.ccap.ac.uk/wp-content/uploads/MR_HSM.pdf"


@pytest.mark.parametrize("path", ["normalized_yaml/algae/hsm.yaml", "merge_yaml/merged/HSM.yaml"])
def test_hsm_marmite_is_a_stock_added_per_tube(path):
    recipe = yaml.safe_load((DATA / path).read_bytes())
    assert recipe["id"] == "CultureMech:000073"
    assert all(row["preferred_term"] not in {"Sterile", "Marmite"} for row in recipe["ingredients"])
    (stock,) = [s for s in recipe["solutions"] if "Marmite" in s["preferred_term"]]
    (ingredient,) = stock["composition"]
    assert ingredient["preferred_term"] == "Marmite"
    assert ingredient["concentration"] == {"value": "1", "unit": "PERCENT_W_V"}
    assert "1.0 g" in stock["preparation_notes"] and "100 mL" in stock["preparation_notes"]
    assert "0.22 µm" in stock["preparation_notes"]
    assert stock["concentration"] == {"value": "0.001", "unit": "L"}
    assert "1.0 mL per tube" in stock["notes"]
    for context, snippet in (
        (ingredient, '"Marmite" 1.0 g'),
        (recipe, 'Sterile 1% "Marmite" solution (3) 1.0 ml'),
    ):
        (claim,) = [e for e in context["evidence"] if e["reference"] == PDF]
        assert claim["supports"] == "SUPPORT" and claim["snippet"] == snippet
    events = [e for e in recipe["curation_history"] if e["action"] == "RESTORED_MARMITE_STOCK"]
    assert len(events) == 1 and "Sterile" in events[0]["notes"]
    if "merge_fingerprint" in recipe:
        assert recipe["merge_fingerprint"] == RecipeFingerprinter().fingerprint(recipe)
