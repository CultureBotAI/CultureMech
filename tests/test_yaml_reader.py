"""Check parser choice at the record reader, including split PyYAML installations."""

import importlib
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml


# Same class name as PyYAML's error, different identity, as on the affected wheel.
class YAMLError(Exception):
    pass


class ParserError(YAMLError):
    pass


class SplitLoader(yaml.SafeLoader):
    def get_single_node(self):
        try:
            return super().get_single_node()
        except yaml.YAMLError as exc:
            raise ParserError(str(exc)) from exc


class NullTagLoader(yaml.SafeLoader):
    def get_single_node(self):
        node = super().get_single_node()
        node.tag = None
        return node


@pytest.mark.parametrize(
    "loader", [getattr(yaml, "CSafeLoader", None), SplitLoader, NullTagLoader, None]
)
def test_record_reader(loader, monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    if loader is None:
        monkeypatch.delattr(yaml, "CSafeLoader", raising=False)
    else:
        monkeypatch.setattr(yaml, "CSafeLoader", loader, raising=False)
    import culturemech

    monkeypatch.delattr(culturemech, "yaml_reader", raising=False)
    with patch.dict(sys.modules):
        for name in (
            "culturemech.yaml_reader",
            "recipe_yaml",
            "prioritize_deep_research_candidates",
        ):
            sys.modules.pop(name, None)
        rank = importlib.import_module("prioritize_deep_research_candidates")
    path = tmp_path / "recipe.yaml"
    path.write_text("id: [unclosed")
    assert rank.load_yaml(path) is None
    path.write_text("id: example\nitems: [a, b]\n")
    assert rank.load_yaml(path) == {"id": "example", "items": ["a", "b"]}
    if loader is SplitLoader:
        assert rank._Loader is SplitLoader
