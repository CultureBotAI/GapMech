"""GapMech #22, 2026-12-28. Check one local or live Pages URL in Chrome.

Input: base URL ending in /GapMech/, viewport width and output folder.
Output: screenshots and a JSON report. Run once per width.
"""

import argparse
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


def check(browser, base, width, folder, scheme):
    report = {"url": base, "width": width, "theme": scheme}
    errors = []
    requests = []
    viewport = {"width": width, "height": 920}
    page = browser.new_page(viewport=viewport, color_scheme=scheme)
    page.set_default_timeout(45000)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("request", lambda req: requests.append(req.url))
    loc = page.locator
    root = folder / f"{width}-{scheme}"
    root.mkdir(parents=True, exist_ok=True)

    def capture(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        page.screenshot(path=root / f"{name}.png")

    def points():
        return loc("#gap-map-plot circle").count()

    try:
        page.goto(base)
        loc("#gap-results .gap-open").first.wait_for()
        loc("#gap-term-cloud button").first.wait_for()
        loc("#gap-pairs-table tbody tr").first.wait_for()
        assert loc("#gap-breakdown-rows").inner_text().strip()
        report["scope"] = loc(".scope").inner_text()
        report["terms"] = loc("#gap-terms-count").inner_text()
        report["pairs"] = loc("#gap-pairs-table tbody tr").count()
        assert loc("#gap-vocab option").count() > 1
        capture("home")
        loc('.gap-section-nav a[href="#gap-terms-title"]').click()
        loc("#gap-terms-title").wait_for()
        loc("#gap-term-cloud").scroll_into_view_if_needed()
        capture("terms")
        loc('.gap-section-nav a[href="#gap-map-title"]').click()
        loc("#gap-map-plot circle").first.wait_for()
        report["default_points"] = points()
        loc("#gap-map-plot").scroll_into_view_if_needed()
        capture("map")
        plot = loc("#gap-map-plot svg")
        original = plot.get_attribute("viewBox")
        loc("#gap-map-zoom-in").click()
        assert plot.get_attribute("viewBox") != original
        loc("#gap-map-reset").click()
        assert plot.get_attribute("viewBox") == original
        # Choose a visible point by hit testing, even when neighbouring markers overlap.
        loc("#gap-map-plot").scroll_into_view_if_needed()
        point_id = loc("#gap-map-plot circle").evaluate_all("""nodes => {
          const pick = nodes.find(n => {
            const rect = n.getBoundingClientRect();
            const x = Math.floor(rect.x + rect.width/2);
            const y = Math.floor(rect.y + rect.height/2);
            return [-1, 0, 1].every(dx => [-1, 0, 1].every(dy =>
              document.elementFromPoint(x+dx, y+dy) === n));
          });
          return pick && pick.dataset.gapId;
        }""")
        assert point_id
        # #26. Exercise a real painted point and its question, not a native title.
        point = loc(f'#gap-map-plot circle[data-gap-id="{point_id}"]')
        tip = loc("#gap-map-plot [role=tooltip]")
        point.hover()
        tip.wait_for()
        question = tip.locator("span").text_content()
        assert question and question in point.get_attribute("aria-label")
        assert tip.evaluate("""node => {
          const r=node.getBoundingClientRect();
          return r.x>=0 && r.y>=0 && r.right<=innerWidth && r.bottom<=innerHeight;
        }""")
        capture("hover")
        page.mouse.move(1, 1)
        assert tip.is_hidden()
        point.focus()
        tip.wait_for()
        assert tip.locator("span").text_content() == question
        page.keyboard.press("Escape")
        assert tip.is_hidden()
        point.click()
        loc("#gap-detail-body").get_by_role("link", name="Pinned source record", exact=True).wait_for()
        assert point_id in page.url
        assert loc("#gap-detail-title").text_content() == question
        report["hover_matches_discussion"] = True
        loc("#gap-close-detail").click()
        loc('#gap-map-plot circle[tabindex="0"]').first.press("Enter")
        loc("#gap-detail-body").get_by_role("link", name="Pinned source record", exact=True).wait_for()
        assert loc("#gap-detail-title").inner_text().strip()
        assert loc('#gap-detail-body a[href^="https://github.com/"]').count()
        loc("#gap-close-detail").click()
        loc("#gap-term-cloud button").first.click()
        loc("#gap-term-selection").wait_for()
        page.wait_for_function(
            "n => {const k=document.querySelectorAll('#gap-map-plot circle').length;return k>0 && k<n}",
            arg=report["default_points"],
        )
        report["term_points"] = points()
        loc("#gap-term-pairs button").first.click()
        page.wait_for_function(
            "n => {const k=document.querySelectorAll('#gap-map-plot circle').length;return k>0 && k<n}",
            arg=report["term_points"],
        )
        report["pair_points"] = points()
        page.go_back()
        page.wait_for_function("n => document.querySelectorAll('#gap-map-plot circle').length===n",
                               arg=report["term_points"])
        loc("#gap-reset").click()
        loc("#gap-query").fill("ggg-nonexistent-query-qqq")
        loc("#gap-query").press("Enter")
        loc("#gap-map-empty").wait_for()
        assert loc("#gap-results .gap-open").count() == 0
        loc("#gap-reset").click()
        loc("#gap-view").select_option("all")
        loc("#gap-status").select_option("")
        total = page.request.get(base + "explorer/manifest.json").json()["counts"]["items"]
        page.wait_for_function("n => document.querySelectorAll('#gap-map-plot circle').length===n",
                               arg=total)
        report["all_points"] = points()
        assert loc("#gap-map-point option").count() == total + 1
        assert all(u.startswith(base) or u.startswith("data:") for u in requests), requests
        page.goto(base + "records/tree.html")
        loc('a[href="../index.html"]').click()
        loc("#gap-term-cloud button").first.wait_for()
        page.goto(base + "guide/")
        assert "GapMech" in page.title()
        assert loc('.md-source[href="https://github.com/CultureBotAI/GapMech"]').count() > 0
        assert not any("api.github.com" in u for u in requests)
        loc('a[href$="#gap-map-title"]').first.click()
        loc("#gap-map-plot circle").first.wait_for()
        assert page.url.startswith(base) and page.url.endswith("#gap-map-title")
        page.goto(base + "guide/")
        page.goto(base + "#download", wait_until="commit")
        page.wait_for_url(base + "guide/#download")
        loc("h2#download").wait_for()
        page.goto(urljoin(base, "records/"))
        loc('a[href="tree.html"]').first.wait_for()
        fallback = browser.new_page(java_script_enabled=False, viewport=viewport)
        fallback.goto(base)
        assert fallback.locator("#gap-load-status").is_hidden()
        assert fallback.locator("#download").get_attribute("href") == "guide/#download"
        fallback.locator("#gap-static-title").click()
        fallback.locator(".gap-static-coverage a").first.wait_for()
        fallback.close()
        assert not errors, errors
        (root / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
        print(report)
    except Exception:
        page.screenshot(path=root / "failure.png")
        print(page.url, errors, report, loc("body").inner_text()[:400])
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--output", type=Path, default=Path(".temp/checks"))
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    args = parser.parse_args()
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        check(browser, args.base, args.width, args.output, args.theme)
        browser.close()


if __name__ == "__main__":
    main()
