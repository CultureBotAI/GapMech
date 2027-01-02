# Curation inputs

## Research questions

Use the [curation guide](../docs/CURATION.md) before proposing a record.
The [maintenance register](issue_routes.tsv) lists public discussions retired
from the gap set, with one verified owner issue for each. The explorer checks
the public ID, Mech, record, discussion and normalized question digest against
its immutable source pin. Compute the digest with `gap_policy.prompt_digest`.
The local summary also reads the [daily register](daily_issue_routes.tsv)
for reviewed discussions absent from the archive. Verify the record identifier,
repository path and discussion together. For these newer routes the summary
also checks the harvested record key against the owner and path before
excluding the discussion. If a refresh brings a daily route into
the archive, the build stops for reconciliation. Check the prompt, then move
the reviewed route into the archive register without the extra path column.
Check native wording after updates because the metadata key does not encode text.
The raw ledger and the historical vendor snapshot retain their original labels.
For a local JSON export of the raw gap list, run
`PYTHONPATH=src python -m gapmech.gap_policy < native.json` inside this checkout.
Keep exports local. A new task needs review and an explicit route. To verify
the local wording after a refresh, run
`PYTHONPATH=src python scripts/adhoc/audit_gap_routing.py native.json --repos PATH_TO_MECHS`.
Use the unfiltered source export for both commands. A changed prompt requires
review before ranking or publishing. The daily metadata alone cannot detect it.

Three early proposals also moved directly to owner issues. They were never
part of the public gap register.

| Maintenance task | Owner issue |
|---|---|
| Holdfast assembly identifier | [CellStructureMech 3176](https://github.com/CultureBotAI/CellStructureMech/issues/3176) |
| COMA synonym spelling | [CellStructureMech 3177](https://github.com/CultureBotAI/CellStructureMech/issues/3177) |
| Phagotrophy ontology parent | [TraitMech 2213](https://github.com/CultureBotAI/TraitMech/issues/2213) |

## Source queue

`source_queue.tsv` ranks the sources that feed curation. One row per source.

| Column | Meaning |
|---|---|
| `rank` | Integer. 1 is next. |
| `source` | Name. |
| `url` | Landing page or API. |
| `kind` | `literature`, `database`, `knowledge_base`, `ontology`, `dataset`. |
| `license` | SPDX id or a short phrase. Unknown is written `UNKNOWN`, never guessed. |
| `status` | `CANDIDATE`, `EVALUATING`, `ADOPTED`, `REJECTED`. |
| `notes` | What it gives, what it costs, why the rank. |

A source is `ADOPTED` when code or a documented procedure that uses it is
merged, not when the row is edited. The `source-queue` skill triages the list.

## Research priorities

The [January 1 review](../docs/research-priorities.md) explains the choices in
[`research-priorities-2027-01-01.tsv`](../docs/research-priorities-2027-01-01.tsv).
Numeric ranks refer to evidence review. The eight entries marked `next`
still need a better-defined comparison or an evidence check. Neither state
promotes a lead into the registry.

The one-time audit reads a private, maintenance-filtered `gap-harvest gaps`
export and the four source repositories. Its comparison uses locally fetched
`origin/main` commits. Keep the export, screen and full review queue in
an ignored directory. Run in the project environment.

```sh
screen=scripts/adhoc/triage_research_leads.py
python "$screen" "$EXPORT" "$MECHS" --plan
python "$screen" "$EXPORT" "$MECHS" --only kb/communities/Stordalen_Mire_Methylotrophic_Methanogenesis_Community.yaml --out sample
```

Verify the saved sample in `.temp/sample.jsonl` against the source before
running the full screen. Use a fresh output stem on each repeat.

```sh
python "$screen" "$EXPORT" "$MECHS" --out january
python "$screen" "$EXPORT" "$MECHS" --out january --queue
```

The private `.temp/january.tsv` carries one next action per discussion.
The script uses editorial selections from the dated file. It cannot choose
scientific priorities. If a question changed, read it again and prepare a
new dated review before reusing a ranking.

## Follow-up on disagreement flags

The [dated register](disagreement-review-2027-01-01.tsv) records the
editorial decision on each of the 56 flags. The discussion IDs are unique
within this subset. The audit checks them against the full source identities
in the archived January screen, its original queue and the public index.
The [review summary](../docs/claims-and-gaps.md) explains the four decisions.
Only the twelve verified owner routes remove discussions from the gap view.

```sh
PYTHONPATH=src python scripts/adhoc/check_disagreement_leads.py \
  .temp/january.jsonl .temp/january.tsv \
  --decisions curation/disagreement-review-2027-01-01.tsv
```

Use the original 1,055-lead screen for this historical audit. A new harvest
needs its own review. Use `--passages` only in a private working directory.

## January 1 review of 348 possible curation tasks

The [decisions](curation-review-2027-01-01.tsv) apply to individual discussions.
Only `owner` removes one from the gap view. For `split`, isolate the empirical
question from the documentation task before proposing it. A ticket on a mixed
entry covers only the documentation. For `retain`, review the evidence for the
named uncertainty. A dash indicates no ticket assigned in this pass.

Reproduce the historical review from the same private screen, ordered queue
and source heads. The helper checks input hashes before applying the decisions.
Run without `--out` first. Keep `--inspect` output private.

```sh
PYTHONPATH=src python scripts/adhoc/review_curation_flags.py \
  .temp/january.jsonl .temp/january.tsv PATH_TO_MECHS
```

To verify issue references, give `--receipts` a private folder with the
CommunityMech issue exports `1509.json` and `3032.json` (url and body), plus
the URL and body pairs (`.url` and `.md`) for `historical-identity` (1305),
`term-mappings` (2218) and `trait-docs` (2219). Use `--only 110 --out .temp/one`
to check a single discussion, then `--out .temp/full` for a fresh comparison.
The 24 lines of `append.tsv` are already in the archive register. Compare the
remaining two tables directly to the tracked files. Never apply historical
row numbers to a different queue.

### Reading order for the 221 mixed discussions

The [draft questions](../docs/mixed-review.md) link to the exact discussions
in the [review queue](../docs/mixed-review-2027-01-01.tsv). Only the first
eight have numerical ranks. Within each subsequent group the order is by
record ID. These are editorial assignments for the January review. They do
not change the maintenance routes, native labels or GapMech records.

To verify the queue, use local CommunityMech and TraitMech checkouts with
current `origin/main` refs. From the GapMech root in its project environment,
run the plan, compare one row against the source line, then check all rows.
The helper reads committed snapshots and writes only new output paths.

```sh
mkdir -p .temp
python -m scripts.adhoc.prioritize_mixed "$MECHS"
python -m scripts.adhoc.prioritize_mixed "$MECHS" --only CommunityMech:000362 --out .temp/one.tsv
python -m scripts.adhoc.prioritize_mixed "$MECHS" --out .temp/mixed-review-2027-01-01.tsv
diff docs/mixed-review-2027-01-01.tsv .temp/mixed-review-2027-01-01.tsv
```

Check any changed or missing discussion against the current source before
carrying its priority forward. A fixed identifier does not guarantee that
the scientific uncertainty is unchanged.

### Primary review of the eight mixed drafts

The [review](../docs/mixed-evidence.md) keeps the original draft numbers.
The [source index](../docs/mixed-sources-2027-01-01.tsv) links those numbers
to the DOI and PMID pairs checked in Europe PMC. Match a claim to the
specific passage or figure before proposing a record. A study limitation
alone cannot establish that the wider literature leaves a question open.

For a PDF availability check, first inspect `literature status` and the
catalog for versions. Run from this worktree with the project interpreter.
Use a fresh private output folder for each new snapshot. An interrupted
run can reuse its own folder. A saved miss describes the earlier check
and must be refreshed for a later review.

```sh
sources=docs/mixed-sources-2027-01-01.tsv
python scripts/adhoc/check_mixed_sources.py "$sources"
python scripts/adhoc/check_mixed_sources.py "$sources" --only 10.1038/s41564-021-00941-9 --out .temp/receipts
# Verify the single receipt and any returned object before proceeding.
python scripts/adhoc/check_mixed_sources.py "$sources" --out .temp/receipts
```

The helper stops on unresolved requests or ambiguity. Follow the shared
library workflow to select a version explicitly. Keep receipts and source
material private. PDF availability is independent of the evidence decision.

## Evidence behind the first eight proposals

Review the source before drafting. Validate the quoted passages against
the original validator cache before publishing a short excerpt. Keep the
full lookups private. The dated helper reads only those exact originals,
checks their hashes and extracts reviewed byte ranges independently of
the proposed records. It uses the locked validator to write new entries
marked `excerpt`. A different retrieval requires a new comparison.

```sh
python scripts/adhoc/priority_excerpts.py "$ORIGINALS"
python scripts/adhoc/priority_excerpts.py "$ORIGINALS" --only PMID:42513902 --output .temp/one-excerpt
```

Validate both wheat passages with the new cache first. Then repeat without
`--only` into a new directory and validate every quotation again. These
extracts support reproducible quotation checks. Read the full sources to
judge scientific interpretation or to add new evidence.

## Evidence behind mixed drafts 3, 6 and 7

Use the original Europe PMC fullTextXML files in a private directory.
The helper verifies each file's SHA-256, identifiers and license before
reading the article. A different export requires fresh review. The excerpt
positions count characters in the extracted text. The helper never reads
the proposed records. It uses the locked validator's XML extractor for
drafts 3 and 7. For draft 6 it reads paragraphs outside tables directly
from JATS and checks both passages against the original XML.

| Draft | PMID | File |
|---|---|---|
| 3 | 28524870 | PMC5563956.xml |
| 6 | 38273328 | PMC10811913.xml |
| 7 | 39251596 | PMC11385223.xml |

Check draft 3 first in the project environment from the checkout root.
Set `ORIGINALS` to the directory of private XML files. This step only
needs the helper and the source index. Stop on any error.

```sh
mkdir -p .temp &&
stage=$(mktemp -d .temp/mixed-28524870.XXXXXXXX) &&
helper=scripts/adhoc/mixed_excerpts.py &&
python "$helper" "$ORIGINALS" 28524870 &&
python "$helper" "$ORIGINALS" 28524870 --out "$stage/check" &&
test -s "$stage/check/article.txt" &&
test -s "$stage/check/full/PMID_28524870.md" &&
test -s "$stage/check/excerpt/PMID_28524870.md"
```

Inspect both passages in the reading copy. The comparison below requires
the [proposals](https://github.com/CultureBotAI/GapMech/pull/56) as well.
On a helper-only checkout, stop here. In a checkout with the proposals,
run the extraction above, then use the same shell and directory.

```sh
cmp "$stage/check/excerpt/PMID_28524870.md" references_cache/PMID_28524870.md &&
linkml-reference-validator validate data data/knowledge_gaps/recycling_of_prey_carbon_in_ochromonas_bg_1.yaml \
  --target-class KnowledgeGap --schema src/gapmech/schema/gapmech.yaml --cache-dir "$stage/check/full"
```

Confirm one quotation checked and none skipped. Read the surrounding
discussion before repeating for drafts 6 and 7 with the corresponding
record and PMID. Keep the XML, reading copy and full cache private.
Only the short, attributed excerpts belong in `references_cache`.
