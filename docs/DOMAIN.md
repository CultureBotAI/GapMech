# The GapMech domain model

This file records what GapMech knows. Update it with each schema change.
Where GapMech adapts mechmaker's
[design decisions](https://monarch-initiative.github.io/mechmaker/design/), this file says how, and why.

The schema title and the registry synonym use YAML quotes to preserve the colon
in the approved title. The mechmaker template at `ae191d3c` omits those quotes.

The fork-PR workflow closes external pull requests silently. GapMech requires
human approval to send a contributor a comment or mention.

The pull request scope check uses the corpus validator's `*.yaml` file rule
and checks both paths of a rename. The empty directory marker can therefore
ship with scaffold code. The draft registry entry omits maturity until GapMech
has its first records.

## What a record is

One record asks one unresolved research question. It identifies the scope,
what the evidence supports and what remains uncertain. Send representation,
source access and data maintenance tasks to the owning Mech’s issue tracker.
Apply the [curation and priority guide](CURATION.md) before drafting.

## Identity

No ontology keys records. A record takes a stable identifier from a source
when one names it uniquely, else a minted id, `gapmech:<uuid>`
(`just new-record` mints one when given no `--id`).

An id never changes when a record is renamed, and no two records share one.

The filename stem is derived from `name`: lowercase, runs of non-alphanumerics
become one underscore.

Two leads describe the same question when the same answer would resolve
both under the same conditions. Split independent unknowns. Retain distinct
source links and any narrower scope that changes the answer.

## Sections

Use the name and description to ask the question, explain the evidence
boundary and describe what could answer it. Add context only where relevant.

| Section | Ontology | Purpose |
|---|---|---|
| `biological_processes` | GO under `GO:0008150` | Processes whose scope matters to the answer |
| `chemical_entities` | CHEBI under `CHEBI:24431` | Entities compared in the question |
| `organisms` | NCBITaxon under `NCBITaxon:1` | Taxa to which the evidence applies |
| `mechanisms` | GO processes on nodes | Supported steps and their evidence boundaries |
| `evidence` | PMID, DOI | Findings that support or challenge the premise |
| `discussions` | shared discussion terms | Scientific reasoning about the question |
| `datasets` | accessions | Relevant data and their scope |

## Sources

Native discussions suggest leads. Cite the source revision, record and
discussion, then check the literature for answers and contrary findings.
Track source coverage and licences in `curation/source_queue.tsv`.

## Out of scope

An absent field, missing evidence link, unavailable paper or ambiguous
identifier describes a local limitation. Track that work in its repository.
If completion leaves a scientific decision open, describe that uncertainty
separately and state the evidence needed to settle it.

## Related Mechs

The [Mech registry](https://monarch-initiative.github.io/mechregistry/) lists
potential contributors. A subunit mapping in TraitMech and an assembly
identifier in CellStructureMech are separate curation tasks. Neither
establishes a shared research question.
