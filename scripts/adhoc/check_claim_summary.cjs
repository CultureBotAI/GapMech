// GapMech claims and gaps PR, 2026-12-28. Read site/ in Chromium at two
// viewport sizes, report navigation and overflow checks. No external requests.
const { chromium } = require("playwright");
const { readFile } = require("node:fs/promises");
const { resolve, sep, extname } = require("node:path");
const assert = require("node:assert/strict");

async function check() {
  const browser = await chromium.launch({headless: true});
  const root = resolve("site");
  const home = "https://example.invalid/GapMech/";
  const types = {".html": "text/html", ".css": "text/css", ".js": "application/javascript",
                 ".json": "application/json"};
  try {
    for (const width of [390, 1280]) {
      const page = await browser.newPage({viewport: {width, height: 900}});
      await page.route("**/*", async route => {
        const url = route.request().url().split(/[?#]/)[0];
        if (!url.startsWith(home)) return route.abort();
        const file = resolve(root, url.slice(home.length) + (url.endsWith("/") ? "index.html" : ""));
        if (!file.startsWith(root + sep)) return route.abort();
        const body = await readFile(file).catch(() => null);
        return body ? route.fulfill({body, contentType: types[extname(file)]}) : route.abort();
      });
      await page.goto(home);
      const summary = page.locator('header a[href="claims-and-gaps/"]');
      assert(await summary.isVisible());
      await summary.click({timeout: 5000});
      await page.waitForURL(home + "claims-and-gaps/");
      const article = page.locator("article");
      assert.equal((await article.locator("h1").innerText()).replace("¶", "").trim(), "Claims and gaps");
      assert((await article.locator("table tbody tr").count()) > 0);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      for (const text of ["discussion explorer", "curated registry"]) {
        const link = article.getByRole("link", {name: text});
        assert(await link.isVisible());
        await link.click({timeout: 5000});
        assert((await page.locator("h1").count()) > 0);
        await page.goBack();
      }
      await page.goto(home + "404.html");
      const top = page.locator('button[data-md-component="top"][hidden]');
      assert.equal(await top.count(), 1);
      assert.equal(await top.isVisible(), false, "An inactive Back to top must stay outside the Tab order");
      console.log(width, "summary, tables, local links and viewport passed");
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
check().catch(error => { console.error(error); process.exitCode = 1; });
