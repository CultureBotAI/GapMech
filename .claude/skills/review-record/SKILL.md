---
name: review-record
description: >-
  Audit one GapMech record, or a pull request that changes records,
  without editing anything. Use when asked to review, check, audit or assess
  a knowledge gap record or a curation pull request. Produces findings;
  changes nothing.
---

# Review a record

Use [the native review profile](../../../docs/record-review-profile.md) and
[the common output contract](../../../docs/record-reviews.md) for structured
findings. A read-only review returns the report without saving a bundle.

Read only. The output is a list of findings, each with a location and a
reason. Fixes belong to `curate-record`, in a separate step, when asked.

## Checks, in order

1. **Machine checks.** `just validate data/knowledge_gaps/<stem>.yaml`. Every
   error is a finding. A clean run proves the citations exist, the quotes are
   exact and the terms are real. It proves nothing else.
2. **Scope.** Apply [the research question test](../../../docs/CURATION.md).
   Would a schema change, lookup or source transcription settle it? Flag such
   tasks for the owning Mech. Check for duplicates by answer and scope. For
   mixed entries identify the independent scientific uncertainty. Assess
   clarity, consequence, evidence and tractability with a reasoned priority.
   Report omissions without requiring every strength or opening issues in a read-only review.
3. **Quote fit.** For each evidence item, read the snippet against the claim
   it is attached to. A real quote under the wrong claim passes validation and
   is still wrong. This is the check machines cannot do.
4. **Term fit.** Is each bound term the most specific accurate one? Is a
   broad binding explained in `notes`?
5. **Direction.** Does `supports` match what the quote says?
6. **Description.** Take each fact the `description` states (a date, a
   place, a use, a number). Each needs a quote: in `description_evidence`,
   or in the section that states the same fact. A fact with neither is an
   `error`, even when it is true.
7. **Gaps.** What does the record claim with no evidence? What is missing
   that the sources would support?
8. **Graph.** Does each edge say something the evidence supports? Are
   there leaps where an intermediate step is known and omitted?

## Output

A table: location (section and item), finding, severity (`error`, `warning`,
`note`), and the evidence for the finding. End with a verdict: approve,
approve with notes, or changes needed. If you were asked to record the
review, add a history record with `--event REVIEW`, and `--outcome no_change`
when you changed nothing.
