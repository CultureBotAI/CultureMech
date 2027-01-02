"""Expose the package reader to standalone scripts run from a source checkout."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from culturemech.yaml_reader import YAML_ERRORS, YAML_LOADER  # noqa: E402

__all__ = ["YAML_ERRORS", "YAML_LOADER"]
