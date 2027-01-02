"""The normalized categories contain both media and stocks."""

import sys
from pathlib import Path

import build_compound_to_chebi_mapping as basic
import build_enhanced_compound_mapping as enhanced
import build_fast_compound_mapping as fast
import enrich_solutions_with_chebi as enrichment
import generate_recipe_indexes as indexes
import import_mediadive_solutions as importer
import migrate_solutions_from_ingredients as migration
import pytest


@pytest.fixture
def records(tmp_path):
    root = tmp_path / "data/normalized_yaml"
    for name in ("archaea", "bacterial", "solutions"):
        (root / name).mkdir(parents=True)
    for index, kind in enumerate(("archaea", "bacterial")):
        (root / kind / "stock.yaml").write_text(
            f"term: {{id: 'mediadive.solution:{index}'}}\npreferred_term: Stock\ncomposition: []\n"
        )
    (root / "bacterial" / "medium.yaml").write_text("name: Stock\ningredients: []\n")
    (root / "bacterial" / "other.yaml").write_text(
        "term: {id: 'MediaIngredientMech:1'}\ncomposition: []\n"
    )
    return root


@pytest.mark.parametrize(
    "module,run",
    [
        (basic, lambda root: basic.build_compound_to_chebi_mapping(root, {}, {})),
        (enhanced, lambda root: enhanced.build_enhanced_mapping(root, {}, {}, {})),
        (fast, lambda root: fast.build_fast_mapping(root, {}, {}, {})),
        (enrichment, lambda root: enrichment.enrich_all_solutions(root, {}, {}, dry_run=True)),
    ],
)
def test_only_mediadive_stocks_reach_the_scanner(records, monkeypatch, module, run):
    seen = []

    def track(paths, **kwargs):
        for path in paths:
            seen.append(path.relative_to(records).as_posix())
            yield path

    monkeypatch.setattr(module, "tqdm", track)
    run(records)
    assert seen == ["archaea/stock.yaml", "bacterial/stock.yaml"]


@pytest.mark.parametrize("module,option", [(importer, "--output"), (migration, "--solution-index")])
def test_legacy_paths_are_never_implicit(tmp_path, monkeypatch, module, option, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["tool", "--dry-run"])
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 2
    assert option in capsys.readouterr().err


def test_enrichment_previews_current_tree_by_default(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["tool"])
    monkeypatch.setattr(enrichment, "load_compound_mapping", lambda p: {})
    monkeypatch.setattr(enrichment, "load_chebi_labels", lambda p: {})

    def check(directory, mapping, labels, dry_run):
        assert directory == Path("data/normalized_yaml")
        assert dry_run
        return {
            "files_processed": 1,
            "files_enriched": 0,
            "items_enriched": 0,
            "items_total": 0,
            "match_type_counts": {},
        }

    monkeypatch.setattr(enrichment, "enrich_all_solutions", check)
    enrichment.main()


def test_empty_legacy_directory_is_not_indexed(records, tmp_path):
    out = tmp_path / "output"
    out.mkdir()
    result = indexes.generate_category_indexes(records, out)
    assert set(result) == {"archaea", "bacterial"}
    assert not (out / "solutions_index.json").exists()
