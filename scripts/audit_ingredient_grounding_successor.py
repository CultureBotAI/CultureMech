"""Replay only the six ingredient mapping corrections in PR #892."""

from collections import Counter
from copy import deepcopy


def check(before, after, item):
    """Reconstruct the entire recipe, including quantities in inline stocks."""
    recipe_id = item["id"]
    assert before["id"] == after["id"] == recipe_id
    expected = deepcopy(before)
    action = "WITHDREW_INCOMPATIBLE_GROUNDING"
    issue = 681
    fields = ("term", "mediaingredientmech_chebi_term")

    if recipe_id in {"CultureMech:000714", "CultureMech:004016"}:
        row = expected["ingredients"][8]
        assert row["preferred_term"] == "FeSO4"
        for field in fields:
            assert row[field]["id"] == "CHEBI:75832"
            row[field]["label"] = "iron(2+) sulfate (anhydrous)"
        action = "CORRECTED_INGREDIENT_LABEL"
    elif recipe_id in {"CultureMech:003033", "CultureMech:003049"}:
        row = expected["solutions"][0]["composition"][10]
        assert row["preferred_term"] == "MnSO4 x n H2O"
        for field in fields:
            assert row[field]["id"] == "CHEBI:86360"
            del row[field]
    elif recipe_id == "CultureMech:006272":
        row = expected["ingredients"][28]
        assert row["preferred_term"] == "Yeast extract"
        for field in fields:
            assert row[field]["id"] == "CHEBI:86075"
            del row[field]
    elif recipe_id == "CultureMech:003059":
        issue = 672
        row = expected["ingredients"][3]
        assert row["preferred_term"] == "Magnesium citrate"
        assert row["term"]["id"] == "CHEBI:6637"
        assert row["curation_metadata"]["ontology_source"] == "CHEBI"
        del row["term"], row["curation_metadata"]
    else:
        raise AssertionError(f"Unknown grounding successor: {recipe_id}")

    event = after["curation_history"][-1]
    assert event["curator"] == "Codex" and event["action"] == action
    assert event["source"] == f"https://github.com/CultureBotAI/CultureMech/issues/{issue}"
    expected["curation_history"].append(event)
    assert after == expected, f"Unexpected change outside the reviewed mapping in {item['path']}"
    return Counter(new_curation_history=1)
