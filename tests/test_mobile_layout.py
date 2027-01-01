"""Narrow-screen layout contracts for the generated pages."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_mobile_index_leaves_multicolumn_layout():
    # Even a single CSS column can spill the last item of a tall list into
    # an off-screen column. Ordinary flow avoids fragmentation entirely.
    css = (ROOT / "src/culturemech/templates/style.css").read_text()
    mobile = css.split("@media (max-width: 600px) {", 1)[1].split("\n}", 1)[0]
    assert re.search(r"ul\.medium-index\s*\{[^}]*\bcolumns:\s*auto\s*;", mobile)
    assert re.search(r"ul\.medium-index\s*\{[^}]*\bcolumns:\s*2\s*;", css)
