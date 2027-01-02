// Run after just render, or pass the URL of the published record list.
const assert = require("node:assert/strict");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function check() {
  const browser = await chromium.launch({channel: "chrome"});
  const url = process.argv[2] || pathToFileURL(path.resolve("pages/index.html")).href;
  try {
    for (const width of [390, 1280]) {
      const page = await browser.newPage({viewport: {width, height: 850}});
      await page.goto(url);
      const rows = page.locator("#records tbody tr");
      const chosen = rows.nth(1);
      const name = await chosen.getByRole("link").innerText();
      await page.getByRole("searchbox").fill(name);
      const visible = page.locator("#records tbody tr:visible");
      assert.deepEqual(await visible.getByRole("link").allTextContents(), [name], `filter at ${width}px`);
      await visible.getByRole("link").press("Enter");
      await page.getByRole("heading", {name, exact: true}).waitFor();
      await page.goBack();
      assert.equal(await page.getByRole("searchbox").inputValue(), name);
      assert.deepEqual(await visible.getByRole("link").allTextContents(), [name], `Back at ${width}px`);
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
check().catch(error => {console.error(error); process.exitCode = 1;});
