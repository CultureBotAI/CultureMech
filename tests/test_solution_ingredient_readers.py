"""The SolutionRecipe instruction is never an ingredient (#444)."""

from pathlib import Path
from unittest.mock import Mock

import audit_ungrounded_ingredients as audit
import pytest
import yaml
from extract_unique_ingredients import extract_ingredients_from_recipe
from generate_hierarchy_report import HierarchyReporter
from generate_recipe_indexes import extract_recipe_metadata
from generate_sssom_mappings import generate_sssom_mappings
from generate_stats import RecipeStatisticsCollector
from render_media_role_graph import _iter_recipe_ingredients

from culturemech import render_media_pages as pages
from culturemech.export.browser_export import BrowserExporter
from culturemech.export.kgx_export import transform
from culturemech.ingredients import resolve_ingredient

MARKER = "See source for composition"
STOCK = (
    Path(__file__).resolve().parents[1]
    / "data/normalized_yaml/bacterial/mediadive_3507_Vitamin_Mix_solution.yaml"
)


def test_stock_page_and_graph_share_the_six_named_rows(tmp_path, monkeypatch):
    graph = Mock(return_value="")
    monkeypatch.setattr(pages, "build_ingredient_composition_graph", graph)
    status, record, slug = pages.render_one(pages.make_env(), STOCK, tmp_path, tmp_path, "test")
    assert (status, slug) == ("rendered", "012616")
    assert record["ingredients"][0]["preferred_term"] == MARKER
    assert graph.call_args.args[0]["ingredients"] == record["composition"]
    html = (tmp_path / "012616.html").read_text()
    assert 'Stock composition <small class="muted">(6)' in html
    assert MARKER not in html and "See%20source%20for%20composition" not in html
    for row in record["composition"]:
        assert f'<strong>{row["preferred_term"]}</strong>' in html


@pytest.mark.parametrize(
    ("record", "names"),
    [
        (None, None),
        ({"ingredients": [{"preferred_term": MARKER}]}, []),
        ({"ingredients": [{"preferred_term": "Agar"}]}, ["Agar"]),
    ],
    ids=["stock", "marker-only", "single-ingredient"],
)
def test_browser_counts_and_exports(record, names):
    if record is None:
        record = yaml.safe_load(STOCK.read_text())
        names = [row["preferred_term"] for row in record["composition"]]
        assert len(names) == 6
    browser = BrowserExporter(STOCK.parent)
    browser.recipes = [record]
    item = browser.extract_browser_data()[0]
    assert item["ingredient_names"] == names
    assert item["num_ingredients"] == len(names)
    assert extract_recipe_metadata(record, STOCK)["ingredient_count"] == len(names)
    assert extract_ingredients_from_recipe(record) == set(names)
    assert [row["preferred_term"] for _, row, _ in _iter_recipe_ingredients(record)] == names


def test_kgx_never_resolves_the_marker():
    record = yaml.safe_load(STOCK.read_text())
    resolver = Mock(wraps=resolve_ingredient)
    assert len(list(transform(record, ingredient_resolver=resolver))) == 6
    assert [call.args[0] for call in resolver.call_args_list] == record["composition"]


def test_statistics_count_real_components():
    stats = RecipeStatisticsCollector(STOCK.parent, Mock())
    stats._process_recipe(STOCK)
    assert stats.stats["ingredient_mapping"]["total_ingredients"] == 6
    report = HierarchyReporter()
    report.analyze_recipe(STOCK)
    assert report.stats["ingredients_analyzed"] == 6


def test_audit_and_mapping_export_keep_unresolved_components(tmp_path):
    path = tmp_path / "stocks" / "example.yaml"
    path.parent.mkdir()
    path.write_text(
        yaml.safe_dump(
            {
                "id": "CultureMech:000001",
                "ingredients": [{"preferred_term": MARKER}],
                "composition": [{"preferred_term": "Unresolved example"}],
            }
        )
    )
    rows, stats = audit.scan(tmp_path)
    assert stats["rows_total"] == 1
    assert [(row["ingredient"], row["section"]) for row in rows] == [
        ("Unresolved example", "composition")
    ]
    mappings = generate_sssom_mappings(tmp_path, include_unmapped=True)
    assert list(mappings["subject_label"]) == ["Unresolved example"]


def test_yaml_embedding_inputs_use_the_stock_component():
    from culturemech.embedding.aggregator import MediaVectorAggregator
    from culturemech.embedding.aggregator_yaml_source import MediaVectorAggregatorYAML

    stock = {
        "ingredients": [{"preferred_term": MARKER}],
        "composition": [{"preferred_term": "Agar", "term": {"id": "CHEBI:2509"}}],
    }
    assert MediaVectorAggregator({})._extract_ingredient_ids(stock) == ["CHEBI:2509"]
    ids, _ = MediaVectorAggregatorYAML({})._extract_ingredient_ids_yaml_source(stock)
    assert ids == ["CHEBI:2509"]


def test_similarity_uses_the_actual_ingredient_sets():
    from culturemech.taxonomy.similarity import SimilarityCalculator

    agar = yaml.safe_load(STOCK.with_name("mediadive_1136_Main_sol_514b.yaml").read_text())
    vitamins = yaml.safe_load(STOCK.read_text())
    calc = SimilarityCalculator(metric="jaccard")
    assert calc.calculate_similarity(agar, vitamins) == 0.0
    assert calc.calculate_similarity(agar, agar) == 1.0
    assert calc.get_concentration_vector_stats(vitamins)["total_ingredients"] == 6
    assert calc.get_concentration_vector_stats(agar)["total_ingredients"] == 1


def test_ingredient_map_collects_the_five_explicit_stock_ids():
    from culturemech.visualization.ingredient_umap_generator import IngredientUMAPGenerator

    directory = Mock()
    directory.rglob.return_value = [STOCK]
    found = IngredientUMAPGenerator().collect_ingredients(directory)
    expected = {"CHEBI:30753", "CHEBI:15956", "CHEBI:15940", "CHEBI:31345", "CHEBI:30961"}
    assert set(found) == expected
    assert all(item.example_media == ["CultureMech:012616"] for item in found.values())


def test_text_map_describes_the_named_composition():
    from embed_records import extract_record

    record = extract_record(STOCK)
    names = [row["preferred_term"] for row in yaml.safe_load(STOCK.read_text())["composition"]]
    assert record["facets"]["top_ingredients"] == names
    assert record["facets"]["num_ingredients"] == len(names)
    assert "Ingredients: " + ", ".join(names) in record["passage"]
    assert MARKER not in record["passage"]
