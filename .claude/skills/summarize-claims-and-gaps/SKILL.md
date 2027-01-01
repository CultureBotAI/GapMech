---
name: summarize-claims-and-gaps
description: Summarize current X-Mech claims, evidence directions, open questions, daily and weekly changes, cross-Mech leads and literature priorities from the local GapMech harvest and private citation snapshots. Use for coverage and freshness reports or a dated aggregate Pages update.
---

# Summarize claims and gaps

Use the GapMech worktree containing `just claims-and-gaps`. Read-only reporting is
the default. The installed harvesters can be in different worktrees. Locate them
with `git worktree list` and inspect ignored files when looking for receipts.

## Check inputs

- Use the daily harvester's `.temp/daily-harvest/harvest.sqlite3`. Check
  `just gap-harvest status` there. A successful run reads local commits and
  can include partial or unsupported sources. Compare source pins before
  calling a snapshot current. The report uses Pacific calendar days.
- Find the completed PDF index receipt (`papers/index-result.json` or
  equivalent) and resolve its snapshot relative to the DOI worktree. Use
  the newest audited full index. Set the date from that checkpoint, separately
  from today's discussion harvest. Pair it with the native citation snapshot
  named by the corresponding queue-claim-coverage manifest's `index`.
  Check the coverage manifest's queue and ledger against the PDF index.
  The three snapshot arguments are directories named by their full digest.
  Never substitute a canary or combine unrelated ledgers.
- Optional inputs are a TraitMech Git checkout, the full cross-Mech screen
  from the same source pins and policy, and a pair of source and inventory
  receipts. For the latter, compare M1's source receipt and M5's completed
  status JSON. A manual receipt can be newer than the scheduled one.
  If an input is missing, identify the missing coverage. Do not infer a
  zero or initiate transfers, downloads or updates from a summary request.

## Run

Set the variables to verified paths. Omit optional argument pairs as needed.

```sh
just claims-and-gaps --harvest "$HARVEST" --index "$PDF_INDEX" \
  --queued "$QUEUE_INDEX" --coverage "$COVERAGE" --claims-date "$CHECKPOINT_DATE" \
  --traits "$TRAIT_REPO" --screen "$SCREEN" \
  --feed "$FEED" --inventory "$INVENTORY"
```

For an initial TraitMech scan, append `--trait-record` with one committed
record path under data/traits and `--format json`. Check the record count,
topic and number of edges against the same Git revision. Then omit the
single-record option. The full run reads only committed records.
Use `--format json` for source pins, comparison runs, separate graph scopes,
evidence labels, ranked coverage gains and private discussion keys.
Keep private output in a restricted, ignored directory.

## Interpret and prioritize

Use [the research question test](../../../docs/CURATION.md). Separate the
native total, owner issues, automated candidates, remaining leads and curated
records. Before highlighting a lead, read its pinned text, check the latest
evidence and name the uncertainty, why it matters, what could change the answer
and the priority rationale. Include important hard questions. If a task can be
settled by a lookup or representation change, flag it for the owning repository
and omit it from scientific rankings. Preserve any separate research question.
Do not open issues or edit records during a read-only summary.

1. Lead with the input dates, coverage limitations and material changes.
   Removal from an index does not establish resolution. The two windows
   compare observed runs. A policy change can invalidate the comparison.
2. Count distinct claim keys separately from citation locations. The queue
   may include claims absent from the PDF index. Missing direction, no local
   PDF and refuting evidence have different meanings. Preserve support and
   partial judgments on separate citations even for the same claim.
3. Describe the leading topics and distinguish graph assertions from indexed
   claims. Co-location only suggests a record to inspect. For a cross-Mech
   lead, read both pinned discussions. Identify one criterion that would
   resolve both before proposing a shared question. Reserve human acceptance
   and record status changes for the owner.
4. Keep paper acquisition priorities separate. Use priority ranks to look up works in the private
   index's priority.jsonl. Report incremental reach after deduplication.
   Recheck access, holds and prior attempts before recommending acquisition.

For an approved Pages change, review `--format public` output in a branch.
Only dated aggregate counts belong in docs/claims-and-gaps.md. Check links
and the built site with `just qc`. Never stage the private reports, citation
keys, local paths, excerpts, restricted titles or source ledgers.
