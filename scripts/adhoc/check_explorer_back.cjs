// Pass the URL of a served GapMech docs build.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function check(url) {
  const browser = await chromium.launch({channel: "chrome"});
  try {
    for (const width of [390, 1280]) {
      const page = await browser.newPage({viewport: {width, height: 850}});
      await page.goto(url);
      const result = page.locator("#gap-results .gap-open").first();
      const discussion = await result.getAttribute("data-gap-id");
      const start = page.url();
      await result.press("Enter");
      await page.locator("#gap-detail-body a").first().waitFor();
      assert.equal(new URL(page.url()).searchParams.get("gap"), discussion);
      // Reopening the same discussion from results or its map point is one visit.
      await result.press("Enter");
      await page.goBack();
      assert.equal(page.url(), start);
      await page.locator("#gap-detail").waitFor({state: "hidden"});
      await page.close();
    }
  } finally {
    await browser.close();
  }
}
module.exports = check;
if (require.main === module) check(process.argv[2]).catch(error => {console.error(error); process.exitCode = 1;});
