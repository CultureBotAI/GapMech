# Reviewing a knowledge gap

Use the `review-record` skill to assess one
native question. Apply [the domain rules](DOMAIN.md) and [the curation
rubric](CURATION.md). Check the question, cited evidence, scope, proposed
answers and the resolution criteria independently. A question listed in the
cross-project browser is not by itself a native question record.

Run `just validate data/knowledge_gaps/<stem>.yaml` on each reviewed file.
Report the checks actually performed, including unavailable evidence. Follow
[the common output contract](record-reviews.md) for structured findings.
Keep reviews read-only. A separate authorized step can save a review.
Only a person can approve a record or advance it beyond proposed status.
