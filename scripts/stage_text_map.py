#!/usr/bin/env python3
"""Stage the full text map after the normalized pages have been rendered."""

import sys
from pathlib import Path

import embedding_pipeline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from culturemech.text_map_site import stage_text_map  # noqa: E402

if __name__ == "__main__":
    result = stage_text_map(ROOT, embedding_pipeline)
    print(f"Staged {result['coverage']['displayed']:,} records at pages/text-map/")
