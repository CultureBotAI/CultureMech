"""CultureMech #835, #838–840, 2026-12-28. Verify both panels in Chrome.

Input is a served umap or umap_graph URL. Output is a screenshot per panel.
"""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check_panel(page, kind, output):
    panel = page.locator("#umap-" + kind)
    tip = page.locator("#tooltip")
    panel.scroll_into_view_if_needed()
    point = panel.evaluate("""svg => {
          for (const n of svg.querySelectorAll('circle')) {
            const b = n.getBoundingClientRect();
            const x = b.left + b.width / 2, y = b.top + b.height / 2;
            if (x > 20 && y > 60 && y < innerHeight - 40 && x < innerWidth - 20 &&
                document.elementFromPoint(x, y) === n) return [x, y, n.__data__.name];
          }
        }""")
    x, y, name = point
    page.mouse.move(x, y)
    expect(tip).to_be_visible()
    expect(tip.locator("strong")).to_have_text(name)
    page.screenshot(path=output / (kind + ".png"))
    page.mouse.move(1, 1)
    expect(tip).to_be_hidden()
    # Keep touch activation local so we can examine the resulting focus state.
    page.evaluate("window.openMapRecord = () => { window.tapped = true; }; window.tapped = false;")
    page.touchscreen.tap(x, y)
    page.wait_for_function("window.tapped", timeout=5000)
    expect(tip).to_be_hidden()

    # Tab to the first circle after scrolling the controls out of view.
    first = panel.locator("circle").first
    first.evaluate("""el => {
          const controls = [...document.querySelectorAll('input,button,a[href],select,[tabindex="0"]')];
          const prev = controls.slice(0, controls.indexOf(el)).reverse().find(n =>
            !n.disabled && n.tabIndex >= 0 && n.getClientRects().length);
          prev.focus();
          window.scrollTo(0,0);
        }""")
    page.keyboard.press("Tab")
    expect(first).to_be_focused()
    expect(tip).to_be_visible()
    expect(tip.locator("strong")).to_have_text(first.evaluate("n => n.__data__.name"))
    # #841. Resize with a stale right-edge offset and keep the focus preview in view.
    tip.evaluate("el => { el.style.left = '1279px'; }")
    page.set_viewport_size({"width": 1200, "height": 660})
    page.evaluate("() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
    expect(tip).to_be_visible()
    assert tip.evaluate("""el => { const b = el.getBoundingClientRect();
          return b.left>=0 && b.top>=0 && b.right<=document.documentElement.clientWidth &&
            b.bottom<=innerHeight; }""")
    page.keyboard.press("Escape")
    expect(tip).to_be_hidden()
    print(kind, name, "pointer, keyboard scroll, bounds, Escape and touch passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for kind in ("derived", "direct"):
            page = browser.new_page(viewport={"width": 1280, "height": 660}, has_touch=True)
            page.goto(args.url)
            check_panel(page, kind, args.output)
            page.close()
        browser.close()
