#!/usr/bin/env python3
"""Stage the saved text map with current labels after the normalized pages have been rendered."""

import sys
from pathlib import Path

import embedding_pipeline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from culturemech.text_map_site import stage_text_map  # noqa: E402

if __name__ == "__main__":
    result = stage_text_map(ROOT, embedding_pipeline)
    coverage = result["coverage"]
    print(
        f"Staged {coverage['displayed']:,} of {coverage['total']:,} records at pages/text-map/ "
        f"({coverage['added']:,} added, {coverage['changed']:,} changed, "
        f"{coverage['removed']:,} removed since projection)"
    )
