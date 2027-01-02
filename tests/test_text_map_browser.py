"""Keyboard and browser history on the rendered text map, without a web server."""

import os
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import embedding_pipeline as pipeline
import pytest


@pytest.mark.integration
@pytest.mark.parametrize("width", [390, 1280])
def test_text_map_keyboard_back(width):
    playwright = pytest.importorskip("playwright.sync_api")
    root = Path(__file__).resolve().parents[1]
    viewer = pipeline.current_bundle(root / "data/text_map") / "index.html"

    def serve(route):
        url = urlsplit(route.request.url)
        if url.hostname == "map.invalid":
            if url.path == "/text-map/index.html":
                return route.fulfill(path=viewer)
            if url.path.startswith("/normalized/"):
                # Recipe pages are built only for publication. Exercise real browser history.
                return route.fulfill(content_type="text/html", body="<title>Recipe</title>")
        route.abort()

    with (
        playwright.sync_playwright() as engine,
        engine.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE")) as browser,
    ):
        page = browser.new_page(viewport={"width": width, "height": 844})
        page.route("**/*", serve)
        page.goto("https://map.invalid/text-map/index.html")
        search = page.locator("#search")
        links = page.locator("#matches a")
        count = page.locator("#count")
        search.press_sequentially("agar")
        # Take the total from the current map so new recipes do not invalidate the test.
        total = count.inner_text().split(" of ")[1]
        assert count.inner_text() == f"1–6 of {total}"
        for _ in range(7):
            page.keyboard.press("Tab")
        assert page.locator("#next:focus").count()
        page.keyboard.press("Enter")
        assert count.inner_text() == f"7–12 of {total}"
        assert links.first.evaluate("a => a === document.activeElement")

        # Returning to result 8 as well rules out always focusing result 7.
        for index in (0, 1):
            if index:
                page.keyboard.press("Tab")
            link = links.nth(index)
            target = urljoin(page.url, link.get_attribute("href"))
            page.keyboard.press("Enter")
            page.wait_for_url(target)
            page.go_back()
            playwright.expect(link).to_be_focused()
            assert page.locator("#detail a").get_attribute("href") == link.get_attribute("href")
            assert search.input_value() == "agar"
            assert count.inner_text() == f"7–12 of {total}"
            assert urljoin(page.url, link.get_attribute("href")) == target

        page.locator("#prev").press("Space")
        assert links.first.evaluate("a => a === document.activeElement")
        assert count.inner_text() == f"1–6 of {total}"
        page.locator("#next").press("Enter")
        # Without a selected link the history entry still remembers the page.
        page.reload()
        assert count.inner_text() == f"7–12 of {total}"
        search.fill("agar")
        assert count.inner_text() == f"7–12 of {total}"
        search.fill("broth")
        assert count.inner_text().startswith("1–6 of ")
