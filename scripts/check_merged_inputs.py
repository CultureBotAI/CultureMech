"""Check published inputs that the shared product validator can skip or warn about."""

from pathlib import Path

import validate_id_label_correspondence as validator
import yaml
from recipe_yaml import YAML_LOADER


def _check_shape(node, path):
    if isinstance(node, list):
        for item in node:
            _check_shape(item, path)
    if not isinstance(node, dict):
        return
    if "id" in node and (not isinstance(node["id"], str) or not node["id"].strip()):
        raise ValueError(f"{path}: invalid identifier")
    for key, value in node.items():
        if key in {"term", "chebi_term"} and (not isinstance(value, dict) or "id" not in value):
            raise ValueError(f"{path}: missing {key}.id")
        _check_shape(value, path)


def check_merged_inputs(directory: Path) -> None:
    """Require readable records and apply the shared plausibility policy to merged terms."""
    cfg = validator.load_config(validator.REPO_ROOT / "conf/id_label_targets.yaml")
    target = next(t for t in cfg["targets"] if t["name"] == "merge_yaml")
    pool = validator.AdapterPool(cfg["adapters"])
    exceptions = validator.load_exceptions(target)
    files = sorted(directory.rglob("*.yaml"))
    if not files:
        raise ValueError(f"No merged inputs in {directory}")

    # The shared reader logs bad YAML and skips it. Parse strictly here and
    # check each distinct waived label only once, using the pinned classifier.
    checked = set()
    for path in files:
        record = yaml.load(path.read_bytes(), Loader=YAML_LOADER)
        if not isinstance(record, dict) or not record.get("id"):
            raise ValueError(f"{path}: expected a merged record with an id")
        _check_shape(record, path)
        pairs = validator._walk_yaml(
            record,
            target["pairs"],
            path.name,
            frozenset(target["exclude_keys"]),
            frozenset(target["label_waived_keys"]),
        )
        for location, curie, label, waived, _ in pairs:
            key = (curie, label, waived)
            if key in checked:
                continue
            checked.add(key)
            prefix = pool.canonical_prefix(validator.prefix_of(curie))
            if not prefix:
                continue  # The shared pass distinguishes ignored and unknown prefixes.
            adapter = pool.get(prefix)
            if adapter is validator.LOAD_FAILED or adapter is validator.EMPTY_ADAPTER:
                raise ValueError(f"{path}: unavailable adapter for {curie}")
            excepted = (curie, validator.normalize(label)) in exceptions
            if not waived and not excepted:
                continue
            result = validator.classify(
                curie=curie,
                label=label,
                adapter=adapter,
                lookup_curie=prefix + ":" + curie.split(":", 1)[1],
                policy=target["policy"],
                scope=cfg["synonym_scope"],
                label_waived=waived,
                waiver_mode=target["label_waiver_mode"],
            )
            verdict = result["verdict"]
            if verdict == "ID_NOT_FOUND" or (verdict == "IMPLAUSIBLE_LABEL" and not excepted):
                raise ValueError(f"{path}: {location} {curie} {label!r}: {verdict}")


if __name__ == "__main__":
    check_merged_inputs(validator.REPO_ROOT / "data/merge_yaml/merged")
