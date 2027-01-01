# Curation inputs

## Research questions

Use the [curation guide](../docs/CURATION.md) before proposing a record.
The [maintenance register](issue_routes.tsv) lists public discussions retired
from the gap set, with one verified owner issue for each. The explorer checks
the public ID, Mech, record, discussion and normalized question digest against
its immutable source pin. Compute the digest with `gap_policy.prompt_digest`.
The local summary uses the same IDs to filter the daily harvest. Check the
native wording after updates because the metadata key does not encode text.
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
