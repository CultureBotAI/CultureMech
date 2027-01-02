"""Verify #619 against the retained before-images and exact reviewed results (2027-01-01)."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

PLAN = (
    Path(__file__).resolve().parents[1]
    / "reports/ingredient_concentration_curation/20270101-soft-hyphens/plan.json"
)
PLAN_SHA256 = "a55404a3e2fe70c96b57ea4cfe038fac66d1a4f7a12fea8bb2390ca51293bb4c"


@lru_cache(maxsize=1)
def records():
    raw = PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PLAN_SHA256, "Soft hyphen plan changed"
    rows = json.loads(raw)["records"]
    return {row["path"]: row for row in rows}


def restore_before(raw, path):
    item = records()[path]
    assert hashlib.sha256(raw).hexdigest() == item["after_sha256"], "Text successor hash mismatch"
    original = item["before_text"].encode()
    assert hashlib.sha256(original).hexdigest() == item["before_sha256"]
    return original
