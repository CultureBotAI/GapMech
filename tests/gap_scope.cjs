// 2027-01-01 GapMech research review. Load built browser assets, assert filtered results.
const assert = require("node:assert/strict");
const path = require("node:path");
const assets = process.argv[2];
const manifest = require(path.join(assets, "manifest.json"));
const rows = require(path.join(assets, manifest.index.url)).items;
const core = require(path.join(assets, "search-core.js"));
const index = core.prepare(rows);
const leads = core.search(index, {}).all;
assert.equal(leads.length, 991);
assert.ok(leads.every(row => !row.issue_url && row.lane !== "candidate"));
assert.ok(leads.some(row => row.kind === "OPEN_QUESTION"));
const linked = core.search(index, {view: "all"}).all.filter(row => row.issue_url);
assert.equal(linked.length, 203);
assert.ok(leads.some(row => row.discussion_id === "benzene_mfc_bioanode_species_resolution"));
for (const suffix of ["731", "732", "733", "734"]) {
    const record = "traitmech:000" + suffix;
    assert.ok(leads.some(r => r.record_id === record && r.discussion_id.endsWith("-mechanism")));
    assert.ok(linked.some(r => r.record_id === record && r.discussion_id.endsWith("-provenance")
        && r.issue_url.endsWith("/TraitMech/issues/2219")));
}
assert.ok(!leads.some(row => row.discussion_id === "curator-q43415-assay-reference"));
assert.ok(leads.some(row => row.discussion_id === "nucleophagy-flux-exemplars-and-mechanism"));
assert.equal(core.search(index, {view: "candidates"}).all.length, 8);
assert.equal(core.search(index, {q: "guided_by_mreb"}).all.length, 0);
assert.ok(!leads.some(row => row.discussion_id === "fucoidan_causal_expansion_and_measurement_scope"));
assert.ok(leads.some(row => row.discussion_id === "pseudomonas-full-factorial-mechanism-unresolved"));
