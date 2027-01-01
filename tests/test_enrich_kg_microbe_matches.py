"""An ingredient-set hit alone does not establish a medium's identity."""

import pytest
import yaml
from enrich_with_kg_microbe_matches import enrich_recipe_with_kg_match

from culturemech.match import KGMediaMatcher


@pytest.fixture
def matcher():
    matcher = KGMediaMatcher.__new__(KGMediaMatcher)
    matcher.medium_ingredients = {"1": {"CHEBI:1", "CHEBI:2"}}
    matcher.medium_names = {"1": "Sample medium"}
    return matcher


@pytest.fixture
def record():
    return {
        "name": "sample_medium",
        "ingredients": [{"term": {"id": "CHEBI:1"}}, {"term": {"id": "CHEBI:2"}}],
    }


@pytest.mark.parametrize(
    "reason",
    [
        "wrong name",
        "name missing",
        "ambiguous",
        "partial",
        "stock",
        "different source",
        "existing link",
    ],
)
def test_unsafe_match_does_not_write(tmp_path, matcher, record, reason):
    if reason == "wrong name":
        matcher.medium_names["1"] = "Unrelated medium"
    elif reason == "name missing":
        matcher.medium_names.clear()
    elif reason == "ambiguous":
        matcher.medium_ingredients["2"] = matcher.medium_ingredients["1"]
        matcher.medium_names["2"] = "Sample medium"
    elif reason == "partial":
        record["ingredients"].append({"preferred_term": "Unmapped"})
    elif reason == "stock":
        record["solutions"] = [{"preferred_term": "Additional stock"}]
    elif reason == "different source":
        record["media_term"] = {"term": {"id": "mediadive.medium:77"}}
    else:
        record["kg_microbe_match"] = "mediadive.medium:77"
    path = tmp_path / "recipe.yaml"
    original = yaml.safe_dump(record)
    path.write_text(original)
    result = enrich_recipe_with_kg_match(path, matcher)
    assert path.read_text() == original
    assert not result["updated"] and not result["exact_match_found"]


def test_unique_complete_named_match_can_be_previewed_and_written(tmp_path, matcher, record):
    path = tmp_path / "recipe.yaml"
    path.write_text(yaml.safe_dump(record))
    assert (
        enrich_recipe_with_kg_match(path, matcher, dry_run=True)["match_id"] == "mediadive.medium:1"
    )
    assert yaml.safe_load(path.read_text()) == record
    assert enrich_recipe_with_kg_match(path, matcher)["updated"]
    assert yaml.safe_load(path.read_text())["kg_microbe_match"] == "mediadive.medium:1"
