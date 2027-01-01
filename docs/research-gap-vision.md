# GapMech research gaps

*Initial plan and vision · 1 January 2027*

GapMech should help a researcher decide **which unanswered question is worth
pursuing, why it matters and what evidence could change the answer**. The
unit of work is one unresolved research question, with its context and links
back to the Mechs that raised it.

## The boundary

Imagine that the schema can express every relation, each identifier is
correct and all the cited material is available. What would we still want
to know about the world?

“The schema has no relation for this” belongs in the issue tracker of the
Mech that owns the schema. A missing mapping, a broken citation and a
request to recover a paper belong with their owners too. Phrasing one as
a question does not make it a research problem.

A single discussion can contain two kinds of work. For example, checking
which control a field study used is a [source correction](https://github.com/CultureBotAI/CommunityMech/issues/3026).
Whether wheat yields differ with and without the microbial component of
the same coating is a [research question](research-priorities.md#1-wheat-yield-and-the-coating).
Keep them separate. Revisit the question if the correction settles it.

## What makes a question worth reporting?

| Consider | What a useful entry tells the reader |
|---|---|
| Importance | Who needs the answer and which explanation, prediction or decision could change |
| Evidence | What is established, where the evidence ends and which contrary findings matter |
| Clarity | The subject, context, outcome and comparison that distinguish this question from nearby ones |
| Addressability | An observation, analysis or result that would change confidence in an answer |
| Value | Which other claims depend on the answer and what we would learn even from a negative result |

Use judgment. A consequential question can deserve attention even when
it is difficult to answer. A precise question can matter for a single
decision. Explain the trade-off behind a priority. Avoid a points threshold
or a requirement to satisfy every consideration.

## Initial plan

1. **Separate work at intake.** Preserve the original source and revision.
   Keep harvested leads distinct from proposed and human-reviewed records.
   Treat automated flags as prompts to read the source.
2. **Move technical tasks to their owners.** Search open and closed issues.
   Reuse or file an issue with the record, discussion and acceptance test.
   Verify the link, then remove the technical gap from the active collection
   and rankings. Preserve the audit trail. If filing is blocked, hold the
   task aside. Split mixed discussions before removing anything.
3. **Read for a possible answer.** Check primary evidence, later work and
   corrections. Distinguish conflicting results from different conditions,
   imprecision or a transcription error. An inaccessible source puts a
   limit on the review.
4. **Describe one uncertainty per record.** Ask a direct question. State
   the strongest supported finding, the remaining alternatives and why the
   distinction matters. Leave room for an effect in either direction or
   no detectable difference. Link evidence to the claim it supports or challenges.
   Combine questions only if the same answer would settle both in the same
   setting. Retain every independent source.
5. **Review and revisit.** Ask a human curator to assess the evidence and
   priority. Recheck changed sources on later harvests. Record what resolved
   a question or why its scope changed. Closing an engineering ticket
   alone establishes no scientific result.

Success means a reader can trace a priority to the evidence, explain what
remains uncertain and see how an answer would be useful. Audit recurring
maintenance items, unsupported questions and missed contrary evidence
alongside the number of questions collected.

The [curation guide](CURATION.md) defines the working rules. The
[first ranked review](research-priorities.md) shows how they apply.
