# Curating GapMech

## Decide what belongs here

Ask **what would we still want to know if the schema could express every
relation, the identifiers were correct and every cited document was in hand?**
A GapMech record asks one unresolved question about the world. A useful answer
would change what someone believes, predicts or decides. State the question
in the name or description. For a proposed or reviewed record, write it as a
direct question ending in `?`. Validation catches some obvious task phrasing.
Evidence and priority still require judgment.

| What is missing? | Where it goes |
|---|---|
| A relation, field, mapping, synonym, identifier, graph edge or record boundary | Issue in the Mech that owns the representation |
| A citation, PDF, supplement, extraction, reported value or evidence annotation | Source verification task in the owning Mech |
| A method instruction or general warning | Guidance in the owning Mech |
| A finding that distinguishes competing explanations, establishes the scope of a result or resolves conflicting observations | Research lead for evidence review |
| Both a technical fix and a testable uncertainty | Split them. Link the issue and keep the scientific question independently answerable. |

**Example.** “The schema has no relation for guidance” goes to
[CellStructureMech #3175](https://github.com/CultureBotAI/CellStructureMech/issues/3175).
Adding the inverse relation would finish that task. It provides no evidence of
an unknown mechanism. Never invent a new question to replace a retired task.

**Illustrative mixed case.** A map lacks a field for shade. Open a mapping issue.
If two observations also disagree about cooling, ask “On comparable streets,
does canopy cover reduce afternoon pavement temperature independently of
building shade?” Existing measurements confound the two sources of shade.
Contrasts at similar building shade could change which streets a planner
prioritizes. This example illustrates wording and makes no empirical claim.

## Write and prioritize a research question

1. **Check the uncertainty.** Read the pinned discussion, current record and
   relevant primary evidence, including contrary results. Record scope, date,
   source and the strongest supported conclusion. Explain why existing evidence
   falls short. Distinguish sparse or imprecise estimates, bias, disagreement
   and indirect evidence, following [Robinson and colleagues](https://pubmed.ncbi.nlm.nih.gov/21937195/).
   A failed search or paywall only establishes a limit of this review.
2. **Specify the unknown.** Name the subject, context, alternatives or comparator
   and observable outcome where useful. Ask how outcomes differ without
   assuming a benefit or ruling out a null result. Describe one observation, reanalysis or
   result that would change the answer. Say what would still be uncertain.
   If the evidence is too thin to distinguish research from missing paperwork,
   park the lead for review.
3. **Check identity.** Merge only when one answer would settle both questions
   under the same conditions. Keep each source, scope and evidence direction.
   A shared term, paper, molecule or topic is insufficient. Two open Mechs
   require two independently open discussions at their cited revisions.
4. **Explain priority.** Who needs the answer and what could change? Weigh
   consequence, strength of the uncertainty, clarity, feasibility, expected
   information gain and whether multiple decisions depend on it. Check priorities
   with people affected by the decision when possible. The
   [James Lind Alliance process](https://www.jla.nihr.ac.uk/about-the-james-lind-alliance/downloads/JLA%20PSP%20process%20complete_final2.pdf#page=1)
   informs this evidence check and prioritization.

Use judgment. A consequential question with a difficult measurement can outrank
an easy low-impact lookup. Explain the trade-off in a sentence. Count, age,
number of Mechs, citation volume and ease of access alone cannot establish
importance. No point score or minimum number of strengths is required.

A short write-up can use this sequence in the existing description and notes.

> In [scope], does [alternative] explain [outcome]? [Evidence] supports [known
> finding] but leaves [specific uncertainty] because [limitation]. [Observation]
> would distinguish [answers]. This matters for [decision or dependent claim].
> Priority rests on [reason], with [key limitation].

## Route maintenance safely

Check open and closed owner issues first. Reuse an exact match. Otherwise file
an issue when authorized, giving the record and discussion IDs, source revision,
needed change and acceptance condition. Related tasks with the same owner and
resolution test can share a checklist. Verify the issue and its scope before
removing a gap. If filing is blocked, hold the task out of scientific rankings
and report the blocker.

For an imported discussion, add its exact public identity, reason and owner
issue to `curation/issue_routes.tsv`. Review changed text, moved or reused
IDs and closed issues on refresh. Remove a route if the source now poses a
distinct scientific question. Never suppress a whole record, match on a
keyword or silently change the source history. For a mixed discussion, keep
the research lead and link the technical issue separately. A ticket closure,
a reclassification and a scientific resolution are three different events.

The explorer keeps maintenance history under **All discussions**. Its default
view and the summary show research leads. Automated candidates stay separate.
Only a curator reading the evidence can promote a lead to a proposed record.
Only a human can approve it.

## The loop

1. Screen one lead using the research question test above.
2. Scaffold or open the record. `just new-record [--id ...] --name ... --apply`.
   Each slot the schema requires is a required flag (`just new-record --help`).
3. Research. Fetch every source you cite: `just fetch-reference PMID:NNN`.
   Read what came back. A cache hit marked `content_type: excerpt` contains
   only selected passages. Follow [the excerpt check](#checking-a-cached-excerpt)
   before interpreting a new claim.
4. Write. Terms through `just search-term` and `just term-info`. Quotes
   copied from the fetched text and added with `just add-evidence`, which
   checks each quote against its source before writing it.
5. Validate. `just fill-titles data/knowledge_gaps/<stem>.yaml --apply` fills
   any missing `reference_title` from the cache. Then
   `just validate data/knowledge_gaps/<stem>.yaml` until clean. Then set
   `status: PROPOSED`, never `REVIEWED`.
6. Record. Append a `curation_history` event to the record. Add a history
   record with `just new-history ... --apply`.
7. Open a pull request. A person reviews it.

## Evidence

Every claim that could be wrong carries evidence:

```yaml
evidence:
  - reference: PMID:<number>
    reference_title: <title, as fetched>
    supports: SUPPORT        # SUPPORT, REFUTE, PARTIAL, NO_EVIDENCE, WRONG_STATEMENT
    evidence_source: IN_VITRO
    snippet: <exact text from the abstract or full text>
    explanation: <how the quote bears on the claim, in your words>
```

- The description is a claim too. Each fact in it is quoted in
  `description_evidence` (`just add-evidence FILE --at description ...`), or
  stated with evidence in a section. `just compliance` flags a description
  with no `description_evidence`, and review checks each fact.
- The snippet is checked verbatim against the cached source. `...` marks
  omitted text between two exact spans. `[...]` marks an editorial note.
  Nothing else may differ from the source.
- Cite the source that states the claim, not a review that cites a review.
- `REFUTE` evidence is kept. A record that shows disagreement is better
  than one that hides it. Open a `CONTROVERSY` discussion.
- If a source is missing, report the search limits and track source recovery separately.

## Terms

- Search, then inspect. Read the definition and the parents before you bind.
- The label is copied from the ontology. `preferred_term` says it your way.
- A term that is not under the enum root fails validation. That usually
  means the wrong term, not the wrong root.
- Track missing terms in the owning Mech’s issue tracker.

## Checking a cached excerpt

Use an excerpt to check the cited words. Repeating a cache lookup may
return those same words. Absence from an excerpt says nothing about the
rest of the paper. Check the original study, relevant tables, version and
corrections before changing a conclusion.

Look up the verified identifier in the shared literature catalog and use
its `get` command if necessary. For a fresh, permitted public lookup in
the project environment, use a new private cache under the ignored
`.temp/` directory. Run the following from the repository root with
the project environment active.

```sh
mkdir -p .temp &&
private_cache=$(mktemp -d .temp/source-review.XXXXXXXX) &&
linkml-reference-validator lookup PMID:42513902 --cache-dir "$private_cache" --no-cache
```

Check the returned content type and identifier again. Keep the full lookup
private. Validate any new quotation against that source, then regenerate
the short public excerpt with provenance. Preserve the prior excerpt
until the new one passes validation. When only a fragment is available,
state that limitation and leave unsupported claims out.

## Status

`DRAFT`, then `PROPOSED` when complete and valid, then `REVIEWED` when a
person accepts it. Agents never set `REVIEWED`. `DEPRECATED` keeps a record
for provenance.
