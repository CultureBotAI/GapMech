// Verify the GapMech tree rollout, 2026-12-15. Inputs: built site and test fixture.
// Outputs: checks for the published tree and a real rendered fixture link.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const { chromium } = require("playwright");

async function checkSkip(page) {
  const address = page.url();
  const skip = page.getByRole("link", {name: "Skip to main content", exact: true});
  assert.equal(await skip.count(), 1);
  await skip.press("Enter");
  assert.equal(page.url(), address, "Skipping navigation must preserve the tree selection");
  assert.equal(await page.locator("main:focus").count(), 1);
}

async function check() {
  const root = path.resolve(__dirname, "../..");
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "gap-tree-fixture-"));
  let browser;
  try {
    browser = await chromium.launch({channel: "chrome"});
    fs.mkdirSync(path.join(scratch, "data/knowledge_gaps"), {recursive: true});
    fs.cpSync(path.join(root, "conf"), path.join(scratch, "conf"), {recursive: true});
    fs.copyFileSync(path.join(root, "tests/data/example_record.yaml"),
      path.join(scratch, "data/knowledge_gaps/example_record.yaml"));
    execFileSync(process.env.PYTHON || "python", ["-m", "gapmech.render"], {
      cwd: root, env: {...process.env, PYTHONPATH: path.join(root, "src"), GAPMECH_ROOT: scratch},
    });
    const page = await browser.newPage({viewport: {width: 320, height: 800}});
    for (const [base, directory] of [["native", path.join(root, "site/records")],
                                      ["fixture", path.join(scratch, "pages")]]) {
      for (const name of ["mech-tree.js", "mech-tree.css", "portable-adapter.js", "LICENSE-CODE"]) {
        assert.deepEqual(fs.readFileSync(path.join(directory, "mech-tree", name)),
          fs.readFileSync(path.join(root, "src/gapmech/templates/mech_tree", name)), name);
      }
      await page.route("http://" + base + ".test/records/**", async route => {
        const relative = decodeURIComponent(new URL(route.request().url()).pathname.slice("/records/".length));
        const file = path.resolve(directory, relative || "index.html");
        assert.ok(file.startsWith(directory + path.sep));
        await route.fulfill({path: file});
      });
    }
    await page.goto("http://native.test/records/index.html");
    await page.getByRole("link", {name: "Curation status tree"}).click();
    if (await page.locator("#gap-records").count()) {
      await page.locator(".mt-category").first().click();
      await page.locator(".mt-record").first().waitFor();
      await checkSkip(page);
    } else {
      assert.match(await page.locator("main").innerText(), /0 curated records/);
      assert.equal(await page.getByRole("link", {name: "X-Mech knowledge-gap browser"}).getAttribute("href"),
        "https://culturebotai.github.io/knowledge-gaps/");
    }
    await page.goto("http://fixture.test/records/tree.html");
    await page.locator(".mt-category").first().click();
    await page.locator(".mt-record").first().click();
    assert.equal(await page.locator(".mt-primary-id").innerText(), "gapmech:example");
    await checkSkip(page);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.getByRole("link", {name: "Open full record"}).click();
    assert.equal(await page.locator("h1").innerText(), "Example knowledge gap");
    await page.goBack();
    await page.getByRole("link", {name: "Open full record"}).waitFor();
    assert.equal(await page.locator(".mt-primary-id").innerText(), "gapmech:example");
    console.log("Native tree and fixture curation status → record → Back passed at 320 px.");
  } finally {
    try {
      if (browser) await browser.close();
    } finally {
      fs.rmSync(scratch, {recursive: true, force: true});
    }
  }
}
check().catch(error => { console.error(error); process.exitCode = 1; });
