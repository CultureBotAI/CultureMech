"""Locate MediaDive stock records in a normalized root or a flat import directory."""

from pathlib import Path

import yaml
from recipe_yaml import YAML_LOADER
from record_kinds import is_solution_record


def mediadive_solution_files(root: Path) -> list[Path]:
    paths = []
    for path in sorted([*root.glob("*.yaml"), *root.glob("*/*.yaml")]):
        record = yaml.load(path.read_bytes(), Loader=YAML_LOADER)
        if not is_solution_record(record):
            continue
        term = record.get("term") or {}
        if str(term.get("id")).startswith("mediadive.solution:"):
            paths.append(path)
    if not paths:
        raise ValueError(f"No MediaDive solution records found in {root}")
    return paths
