# Curation inputs

## Research priorities

The [January 1 review](../docs/research-priorities.md) explains the choices in
[`research-priorities-2027-01-01.tsv`](research-priorities-2027-01-01.tsv).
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
