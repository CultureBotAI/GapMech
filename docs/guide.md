# GapMech guide { #gapmech }

The [initial plan and vision](research-gap-vision.md) explains which
questions belong in GapMech and how to choose priorities.

Use the [research question guide](CURATION.md) to judge whether a lead is
scientifically open, why it matters and what evidence could settle it.
The explorer keeps maintenance under **All discussions** with links to
owner issues. The default view excludes those tasks and automated candidates.

GapMech provides the schema and tools for curating knowledge gaps across the
X-Mech suite. The [gap explorer](index.html) searches discussions in a dated
snapshot of individual Mechs. Open the [text embedding map](index.html#gap-map-title)
or [Mech term analysis](index.html#gap-terms-title) to explore that snapshot.
The [curated registry](records/index.html) and its [counts](corpus.md) cover
only the records maintained here.

GapMech is a **Mech**: a knowledge base where AI agents do most of
the curation and people review their work. It keeps one record per
knowledge gap, and every record follows the same rules.

- **One file per knowledge gap**, validated against a
  [LinkML schema](elements/index.md).
- **Standard vocabulary.** Records bind terms from established ontologies,
  and each term's identifier and label are checked against the ontology.
- **Every claim has a source.** Each claim cites a paper and quotes it word
  for word, and a program checks that the quote is really in the paper.
- **A full history.** Every change records who made it, human or AI, and why.
- **People review.** Changes arrive as pull requests, and people accept them.

## Explore

See the [ranked research questions](research-priorities.md) for the evidence
behind each priority and the findings that could change the answer.

| | |
|---|---|
| [Records](records/index.html) | Browse every knowledge gap record |
| [Curation status tree](records/tree.html) | Browse GapMech records by their recorded review state |
| [The domain](DOMAIN.md) | What a record is, how records are keyed, what they contain |
| [Curation](CURATION.md) | How records are written and checked |
| [Schema](elements/index.md) | Every class, slot and enum, with diagrams |
| [Record structure](structure.md) | Everything a record can contain, in one diagram |
| [Corpus](corpus.md) | How many records there are, and in what state |
| [Downloads](downloads.md) | The records in every format this Mech exports |
| [Workflows](WORKFLOWS.md) | The automation that checks and curates the records |

## Download

- Records: the [repository](https://github.com/CultureBotAI/GapMech/tree/main/data/knowledge_gaps), or [downloads](downloads.md) in every format GapMech exports.
- Schema: [gapmech.yaml](schema/gapmech.yaml) with its imports merged, and [JSON Schema](schema/gapmech.schema.json).

## What the checks do not check

Validation checks that citations exist, quotes are exact, and ontology
terms are real. It does not check that the science is right. Treat
GapMech as a curated draft reviewed by people, not as an authority.

## Contribute and cite

Issues and reviews are welcome on
[GitHub](https://github.com/CultureBotAI/GapMech). See
[CONTRIBUTING.md](https://github.com/CultureBotAI/GapMech/blob/main/CONTRIBUTING.md).

Records are released under CC-BY-4.0. Code is released under
BSD-3-Clause.
