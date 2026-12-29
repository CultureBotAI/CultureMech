"""CultureMech #835, 2026-12-28. Reapply the current media template to retained plots.

Input and output: one app/umap*.html. Keep its historical title, source
notice and both literal data arrays unchanged. No new layout computation.
"""

import argparse
import json
import re
from pathlib import Path

from jinja2 import Environment, StrictUndefined


def once(pattern, text):
    (match,) = re.findall(pattern, text, re.MULTILINE)
    return match


def refresh(path):
    original = path.read_text()
    template = Path("src/culturemech/templates/media_umap.html").read_text()
    title = once(r"<title>(.+?)</title>", original)
    template = template.replace("CultureMech Media Embedding Map", title)
    note = r"^ +<p>Retained media and stock-solution maps</p>.*$"
    template = template.replace(once(note, template), once(note, original))
    counts = {}
    rows = {}
    for kind in ("derived", "direct"):
        line = once(r"^ +const " + kind + r"Data = .+;$", original)
        data = json.loads(line.split(" = ", 1)[1][:-1])
        if not data or "</script" in line.lower():
            raise ValueError("Invalid retained data")
        counts[kind + "_count"] = len(data)
        token = "{{ " + kind + "_data | tojson }}"
        if template.count(token) != 1:
            raise ValueError("Check the updated map template")
        rows[kind] = line
        template = template.replace(token, "__" + kind + "__")
    html = Environment(undefined=StrictUndefined).from_string(template).render(**counts)
    for kind, line in rows.items():
        placeholder = "        const " + kind + "Data = __" + kind + "__;"
        if html.count(placeholder) != 1:
            raise ValueError(f"Cannot place {kind} data")
        html = html.replace(placeholder, line)
    if not all(html.count(line) == 1 for line in rows.values()):
        raise ValueError("Retained coordinates changed")
    return html, counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", choices=["umap.html", "umap_graph.html"])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = Path("app") / args.page
    output, counts = refresh(path)
    if args.write:
        path.write_text(output)
        assert path.read_text() == output
    print(path, counts, "verified" if output == path.read_text() else "would refresh")
