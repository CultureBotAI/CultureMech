"""Compare CultureMech catalogue content strips with every normalized detail, 2026-12-12.

Input: Pages artifacts from browser_export/render_media_pages. Output: cohort totals and
optional Chrome acceptance. Fleet record-content rollout, release 13c710de.
"""

import argparse
import json
import re
import threading
from collections import Counter
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

FEATURES = ("identifier", "original", "citations")
TAG = re.compile(r"\bPMID:[1-9]\d*\b|\bDOI:10\.\d{4,9}/[^\s<>]+", re.I)
ROOT = Path(__file__).resolve().parents[2]


def source_vectors(source):
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    vectors = {}
    for path in sorted(source.rglob("*.yaml")):
        record = yaml.load(path.read_bytes(), Loader=loader)
        external = record.get("media_term") or {}
        term = external.get("term") or {} if isinstance(external, dict) else {}
        source_name = record.get("original_name")
        events = record.get("curation_history") or []
        flags = (
            isinstance(term, dict) and bool(str(term.get("id") or "").strip()),
            bool(source_name and source_name != record.get("name")),
            any(TAG.search(event.get("notes") or "") for event in events),
        )
        vectors[path.relative_to(source).as_posix()] = "".join(
            "+" if flag else "-" for flag in flags
        )
    assert vectors, source
    return vectors


class StaticIndex(HTMLParser):
    def __init__(self):
        super().__init__()
        self.vectors = {}
        self.href = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "li":
            self.href = None
        if tag == "a" and "href" in attrs:
            self.href = attrs["href"]
        if self.href and "data-feature" in attrs:
            cells = self.vectors.setdefault(self.href, {})
            cells[attrs["data-feature"]] = attrs["data-state"]


def compare(site, sources):
    recipes = json.loads((site / "app/recipes.json").read_text())
    index = StaticIndex()
    index.feed((site / "pages/normalized/index.html").read_text())
    totals = Counter()
    vectors = {}
    for row in recipes:
        page = site / "pages" / row["html_page"]
        html = page.read_text()
        external = re.search(r"<dt>External ontology</dt>\s*<dd>(.*?)</dd>", html, re.S)
        table = re.search(r'<table class="curation">(.*?)</table>', html, re.S)
        notes = re.findall(r'<td class="small prewrap">(.*?)</td>', table[1], re.S) if table else []
        # An identifier printed before a missing-resolver notice still counts.
        identifier = (
            external[1].split("&mdash;")[0].split('<span class="muted">')[0] if external else ""
        )
        visible = (
            bool(re.sub(r"<[^>]+>", "", identifier).strip()),
            "Original name: <em>" in html,
            any(TAG.search(re.sub(r"<[^>]+>", "", note)) for note in notes),
        )
        expected = "".join("+" if value else "-" for value in visible)
        assert sources[row["source_file"]] == expected, row["source_file"]
        assert row["content_vector"] == expected, (row["id"], expected, row["content_vector"])
        cells = index.vectors[page.name]
        assert [cells[key] for key in FEATURES] == [
            "present" if value else "missing" for value in visible
        ]
        assert page.name not in vectors, page.name
        vectors[page.name] = expected
        totals.update(key for key, value in zip(FEATURES, visible, strict=True) if value)
    assert len(vectors) == len(index.vectors) == len(recipes) == len(sources)
    print(len(vectors), "matching public records", dict(totals))
    return vectors


def browser_check(url, vectors):
    from playwright.sync_api import expect, sync_playwright

    def serve_script(data, route):
        route.fulfill(content_type="application/javascript", body=data)

    with sync_playwright() as runner:
        browser = runner.chromium.launch(channel="chrome")
        for width in (1280, 320):
            page = browser.new_page(viewport={"width": width, "height": 850})
            errors = []
            page.on("pageerror", lambda err, sink=errors: sink.append(str(err)))
            # Start with a valid empty cohort and broaden via the same native controls.
            page.goto(url + "?content-identifier=unassessed&from=test", timeout=120000)
            expect(page.locator("#resultsCount")).to_have_text("0 recipes")
            panel = page.locator("#facetsContainer")
            if not panel.evaluate("node => node.open"):
                panel.locator("summary").click()
            control = page.locator('[data-content-filter="identifier"]')
            expect(control).to_have_value("unassessed")
            cohorts = Counter(vectors.values())
            target = min(cohorts, key=cohorts.get)
            expected = {path for path, value in vectors.items() if value == target}
            for i in (1, 2, 0):
                state = "present" if target[i] == "+" else "missing"
                page.select_option(f'[data-content-filter="{FEATURES[i]}"]', state)
            rows = page.locator(".result-item")
            expect(rows).to_have_count(len(expected), timeout=120000)
            paths = rows.locator(".result-title").evaluate_all(
                "links => links.map(a=>a.pathname.split('/').pop())"
            )
            assert set(paths) == expected
            first = rows.first
            assert first.locator(".mech-content-strip [data-feature]").count() == len(FEATURES)
            if width == 320:
                panel.locator("summary").click()
            bookmark = page.url
            first.locator(".result-title").click()
            page.go_back(timeout=120000)
            expect(page).to_have_url(bookmark)
            expect(rows).to_have_count(len(expected), timeout=120000)
            if width == 1280:
                config = page.evaluate(
                    "() => [window.culturemechContentProfile, window.culturemechContentStates]"
                )
                page.locator(".clear-filters").click(timeout=120000)
                expect(rows).to_have_count(len(vectors), timeout=120000)
                assert rows.locator(".mech-content-strip[aria-label]").count() == len(vectors)
            assert not errors, errors
            page.close()
        for mode in ("unassessed", "missing", "malformed", "unavailable"):
            test = browser.new_page()
            record = {
                "id": "catalogue:1",
                "name": "Example",
                "category": "other",
                "html_page": "normalized/example.html",
            }
            if mode != "missing":
                record["content_vector"] = {
                    "unassessed": "?--",
                    "malformed": "x--",
                    "unavailable": "+--",
                }[mode]
            js = (
                f"window.culturemechData={json.dumps([record])};"
                f"window.culturemechContentProfile={json.dumps(config[0])};"
                f"window.culturemechContentStates={json.dumps(config[1])};"
            )
            test.route("**/data.js", partial(serve_script, js))
            if mode == "unavailable":
                test.route("**/record-facets.js", lambda route: route.abort())
            test.goto(url + "?content-identifier=unassessed&content-future=keep&from=test")
            expect(test.locator(".result-item")).to_have_count(1)
            if mode == "unassessed":
                expect(test.locator("#contentUnavailable")).to_be_hidden()
                expect(
                    test.locator('.mech-content-strip [data-feature="identifier"]')
                ).to_have_attribute("data-state", "unassessed")
            else:
                expect(test.locator("#contentUnavailable")).to_be_visible()
                expect(test.locator("#contentControls")).to_be_hidden()
                test.fill("#searchInput", "no matching record")
                expect(test.locator("#resultsCount")).to_have_text("0 recipes")
                assert "content-identifier=unassessed" in test.url
                test.locator(".clear-filters").click()
                expect(test.locator("#resultsCount")).to_have_text("1 recipe")
                assert "content-identifier=" not in test.url
                assert "content-future=keep" in test.url and "from=test" in test.url
            test.close()
        offline = browser.new_page(java_script_enabled=False)
        offline.goto(url)
        offline.locator("noscript a").click(timeout=120000)
        offline.wait_for_url(
            "**/pages/normalized/index.html", wait_until="domcontentloaded", timeout=120000
        )
        expect(offline.locator(".mech-content-strip[aria-label]")).to_have_count(
            len(vectors), timeout=120000
        )
        browser.close()
    print("Chrome 1280/320, bookmarks and static fallback passed.")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--site", type=Path, default=ROOT)
    args.add_argument("--source", type=Path, default=ROOT / "data/normalized_yaml")
    args.add_argument("--source-only", action="store_true")
    args.add_argument("--browser", action="store_true")
    options = args.parse_args()
    sources = source_vectors(options.source)
    if options.source_only:
        print(f"{len(sources)} source records")
        for i, key in enumerate(FEATURES):
            print(key, sum(vector[i] == "+" for vector in sources.values()))
        raise SystemExit(0)
    vectors = compare(options.site, sources)
    if options.browser:
        handler = partial(SimpleHTTPRequestHandler, directory=str(options.site))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                browser_check(f"http://127.0.0.1:{server.server_port}/app/browser.html", vectors)
            finally:
                server.shutdown()
                thread.join()
