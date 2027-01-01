// 2027-01-01 GapMech research review. Load built browser assets, assert filtered results.
const assert = require("node:assert/strict");
const path = require("node:path");
const assets = process.argv[2];
const manifest = require(path.join(assets, "manifest.json"));
const rows = require(path.join(assets, manifest.index.url)).items;
const core = require(path.join(assets, "search-core.js"));
const index = core.prepare(rows);
const leads = core.search(index, {}).all;
assert.equal(leads.length, 1015);
assert.ok(leads.every(row => !row.issue_url && row.lane !== "candidate"));
assert.ok(leads.some(row => row.kind === "OPEN_QUESTION"));
assert.equal(core.search(index, {view: "all"}).all.filter(row => row.issue_url).length, 179);
assert.ok(!leads.some(row => row.discussion_id === "curator-q43415-assay-reference"));
assert.ok(leads.some(row => row.discussion_id === "nucleophagy-flux-exemplars-and-mechanism"));
assert.equal(core.search(index, {view: "candidates"}).all.length, 8);
assert.equal(core.search(index, {q: "guided_by_mreb"}).all.length, 0);
assert.ok(!leads.some(row => row.discussion_id === "fucoidan_causal_expansion_and_measurement_scope"));
assert.ok(leads.some(row => row.discussion_id === "pseudomonas-full-factorial-mechanism-unresolved"));
