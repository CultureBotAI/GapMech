# Claims and gaps

The 2026-12-28 snapshot contains **1,017 research leads across 966 source records** after the January 1 reviews. Of 1,230 open discussions originally labelled as gaps or questions, 205 concern maintenance and eight are automated candidates. The wider harvest covered 4,091 discussions of all kinds.

Each lead still needs [scientific review](CURATION.md). A single question may occur in several records. The counts measure neither importance nor the number of distinct unanswered questions.

The citation index dated 2026-12-22 identifies **565 distinct source claims**. Of the 48 verified PDFs, 23 have explicit links to 433 claims. Another 132 claims appear only in the citation queue. Scientific support needs a separate review.

## Where the questions are

| Mech | Research leads | Harvest coverage | Indexed claims |
|---|---:|---|---:|
| CommunityMech | 518 | complete | 81 |
| TraitMech | 475 | complete | — |
| CellStructureMech | 19 | complete | — |
| ProteinTraitsMech | 0 | complete | — |
| NaturalProductMech | 5 | complete | — |
| MediaIngredientMech | 0 | complete | — |
| AIMech | 0 | partial | 85 |
| AntibioticMech | 0 | complete | — |
| AssayMech | 0 | complete | — |
| CofactorMech | 0 | complete | — |
| CultureMech | 0 | complete | 332 |
| DUFMech | 0 | complete | — |
| HabitatMech | 0 | complete | 3 |
| TaxonMech | 0 | complete | — |
| CMMMech | — | unsupported | 64 |
| PathwayMech | — | unsupported | — |

A dash means the index has no coverage for that cell. The columns describe separate samples. Sharing a Mech or record does not establish that a claim answers a question.

## Changes in open discussions

Applying the same review decisions to every checkpoint through December 28 leaves 1,017 leads active throughout the preceding day and week. Reclassifying maintenance did not resolve any scientific questions.

## Review of 348 possible curation tasks

The deciding question was **what would remain uncertain if the source record
were perfectly documented?** A missing relation or an uncited annotation is a
task for the source Mech. An uncertainty about what happens in the system can
survive that repair.

The [discussion decisions](https://github.com/CultureBotAI/GapMech/blob/main/curation/curation-review-2027-01-01.tsv)
cover 236 TraitMech, 107 CommunityMech, three NaturalProductMech and two
CellStructureMech discussions. The review used the source prompts and rationales.
It did not establish that the literature leaves every retained question open.

| Decision | Count | Follow-up |
|---|---:|---|
| Route to owner | 26 | Verify [one source attribution](https://github.com/CultureBotAI/CommunityMech/issues/1509), [three assay identities](https://github.com/CultureBotAI/NaturalProductMech/issues/1305), [seven mappings or annotations](https://github.com/CultureBotAI/TraitMech/issues/2218) and [15 source checks](https://github.com/CultureBotAI/TraitMech/issues/2219) |
| Split before proposing | 221 | Keep the lead. Separate the empirical uncertainty from annotation, reporting or source work before drafting a question |
| Retain for evidence review | 101 | Check the interpretation, scope, membership or mechanism against the evidence |

The [rewrite queue](mixed-review.md) ranks eight of the 221 mixed discussions
for evidence review, drafts twelve more questions and identifies what to
check first for each remaining discussion.
The [primary literature review](mixed-evidence.md) explains which three
drafts to take to a curator and why five need a narrower scope or further checks.

For example, [CommunityMech #3032](https://github.com/CultureBotAI/CommunityMech/issues/3032)
tracks a taxon label and a missing data citation. Correcting them would still
leave a question about which organisms were present in the final community.
On TraitMech records 000731 through 000734 the source already separates
provenance from mechanism. Only the provenance discussions moved to the issue.

Two CommunityMech rationales mentioned the schema. One asked about the
direction of transfer, the other about feedback on the donor. Adding a
relation would answer neither question. In cases like these, state the
observable uncertainty first and check which measurements the source
actually reports before proposing a gap.

The January 1 partial harvest contains 1,214 open discussions. Removing
189 maintenance tasks and separating eight automated candidates leaves
1,017 leads. The earlier [public explorer](index.html) has 991 leads and
[203 routed discussions](https://github.com/CultureBotAI/GapMech/blob/main/curation/issue_routes.tsv).
Two [newer TraitMech tasks](https://github.com/CultureBotAI/GapMech/blob/main/curation/daily_issue_routes.tsv)
appear only in the harvests. These snapshots overlap and should never be added.

## What the 56 disagreement flags meant

The [first review](research-priorities.md) screened 1,055 leads. I read the
56 flagged discussions and their rationales, then checked them against the
public source text. The flags identified 35 CommunityMech discussions,
19 from TraitMech and two from NaturalProductMech. They did not establish
56 scientific controversies.

| Decision | Discussions | Consequence |
|---|---:|---|
| Route to owner | 12 | Remove ten [TraitMech documentation checks](https://github.com/CultureBotAI/TraitMech/issues/2216) and two [NaturalProductMech identity checks](https://github.com/CultureBotAI/NaturalProductMech/issues/1304) from active gaps |
| Separate source work | 36 | Retain the scientific lead and distinguish it from the reporting problem |
| Check comparability | 6 | Align populations, time windows or outcomes before inferring disagreement |
| Check a published correction | 2 | Review the affected claim before carrying any interpretation forward |

Three examples show how to read the remaining flags.

- **Different outcomes.** The [2008 yeast study](https://pubmed.ncbi.nlm.nih.gov/18701704/)
  distinguishes the appearance of a nuclear protrusion from completed
  turnover. A visible early stage and a failure to complete the process
  can coexist. Compare the same stage before declaring opposing results.
- **A specific correction.** The [proteasome erratum](https://doi.org/10.1016/j.celrep.2022.110552)
  concerns duplicated controls in Figure S3. Check the replacement panel
  against claims that depend on it. A separate caption discrepancy in
  Figure 6D still needs its own evidence check.
- **Correction scope unverified.** The [KZ notice](https://pubmed.ncbi.nlm.nih.gov/41456976/)
  identifies the affected paper. The notice metadata alone cannot settle
  which findings changed. [CommunityMech #1541](https://github.com/CultureBotAI/CommunityMech/issues/1541)
  tracks that task.

The 44 retained entries are leads for individual evidence review. The
review assigned a next step to each discussion. Only selected cases were
checked against primary literature.

## Evidence and review priorities

The 687 distinct claim citations carry the following native judgments. An unspecified direction leaves the source judgment unknown.

| Direction | Citations |
|---|---:|
| Support | 489 |
| Partial | 85 |
| Refute | 1 |
| Context only | 24 |
| Unspecified | 88 |

One claim received a refuting citation. No claim in this sample received both supporting and refuting citations. Check the claim, evidence scope and edition before drawing a conclusion.

## TraitMech by topic

A separate count of 1,162 native records found 5,221 graph edge assertions. Every assertion has an evidence reference. 370 records contain both an assertion and a research lead. These revision-specific counts stay separate from the citation index.

Graphs marked mechanistic account for 1,628 assertions, nonmechanistic graphs for 3,587 and graphs awaiting scope review for 6. Evidence direction was unspecified for 6,717 entries.

| Trait category | Assertions |
|---|---:|
| Genomics | 1,524 |
| Environment | 1,188 |
| Morphology | 881 |
| Physiology | 706 |
| Metabolism | 627 |
| Ecology | 264 |
| Upper | 26 |
| Other | 5 |

## Cross-Mech review

Check the exact question and scope in both sources. A shared topic or a resolved identifier in another Mech cannot establish that two Mechs independently ask the same open question.

## Reading this snapshot

These dated aggregate counts come from separate local harvests. The [discussion explorer](index.html) uses an earlier public snapshot. Only the [curated registry](records/index.html) counts GapMech records. Neither a discussion nor a citation creates a curated record automatically.
