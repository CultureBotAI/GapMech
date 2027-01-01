"""Produce a private brief from read-only local snapshots or render an aggregate Pages view."""

import argparse
import json
from datetime import date
from pathlib import Path

from .claim_summary import claim_summary
from .native_summary import local_date, read_harvest, require
from .trait_summary import traits


def build(args):
    gaps, opened = read_harvest(args.harvest, args.screen)
    claims = claim_summary(args.index, args.queued, args.coverage)
    claims["as_of"] = args.claims_date.isoformat()
    result = {"gaps": gaps, "claims": claims}
    if args.traits:
        require(gaps["coverage"]["TraitMech"] == "complete", "TraitMech incomplete")
        result["traits"] = traits(args.traits, gaps["pins"]["TraitMech"], opened, args.trait_record)
    if args.inventory:
        inv = json.loads(args.inventory.read_bytes())
        feed = json.loads(args.feed.read_bytes())
        require(inv["status"] == "passed" and not feed["plan"] and inv["pins"] == feed["pins"]
                and inv["summary"]["members"] == feed["verified"] == len(inv["pins"]),
                "Inventory and transfer pins differ")
        result["inventory"] = {
            "day": local_date(inv["checked"]).isoformat(),
            "candidates": inv["summary"]["including_frozen"], "members": len(inv["pins"]),
            "different_revisions": sorted(k for k, v in gaps["pins"].items()
                                          if inv["pins"].get(k.lower()) != v),
        }
    return result


def render(report, public=False):
    g, c = report["gaps"], report["claims"]
    t = report.get("traits")
    if public:
        require(not (t and t["canary"]) and g["outcome"] == "success"
                and g["last_attempt"][0] == g["run"], "Withhold partial or canary public summaries")
    lines = [
        "# Claims and gaps", "",
        f"On {local_date(g['checked'])}, **{g['active']:,} research leads** across "
        f"**{g['records']:,} source records** remained for scientific review. "
        f"From {g['native_count']:,} open discussions labelled as gaps or questions, "
        f"we set aside {g['maintenance']:,} maintenance tasks tracked in owner issues "
        f"and {g['candidates']:,} automated candidates. "
        f"The wider harvest covered {g['discussion_count']:,} discussions of all kinds.", "",
        f"The citation index dated {c['as_of']} identifies **{c['linked']:,} distinct source claims**. "
        f"Of the {c['works']:,} verified PDFs, {c['linked_works']:,} have explicit links to "
        f"{c['pdf_claims']:,} claims. "
        f"Another {c['queued_only']:,} claims appear only in the citation queue. "
        "Scientific support needs a separate review.", "",
        "## Where the questions are", "",
        "| Mech | Research leads | Harvest coverage | Indexed claims |",
        "|---|---:|---|---:|",
    ]
    for name in sorted(g["coverage"].keys() | c["by_source"].keys(),
                       key=lambda k: (-g["by_source"].get(k, -1), k)):
        lines.append(f"| {name} | {g['by_source'].get(name, '—')} | "
                     f"{g['coverage'].get(name, 'outside harvest')} | {c['by_source'].get(name, '—')} |")
    lines += [
        "", "A dash means the index has no coverage for that cell. The columns describe separate "
        "samples. Sharing a Mech or record does not establish that a claim answers a question.", "",
        "## Changes in open discussions", "",
    ]
    changes = ("new", "opened_or_reclassified", "resolved", "removed", "other_exits")
    for period, delta in g["changes"].items():
        if "unavailable" in delta:
            lines.append(f"- Previous {period} unavailable. {delta['unavailable']}.")
        elif not any(delta[k] for k in changes):
            lines.append(f"- Over the last {period}, {delta['persistent']:,} discussions stayed active "
                         "at every observed checkpoint. No new openings or resolutions were observed "
                         "between the endpoints.")
        else:
            lines.append(f"- Over the last {period}, observed transitions included {delta['new']} new, "
                         f"{delta['opened_or_reclassified']} opened or reclassified, "
                         f"{delta['resolved']} resolved, {delta['removed']} removed from the index and "
                         f"{delta['other_exits']} other exits. "
                         f"{delta['persistent']:,} stayed active at every observed checkpoint.")
    lines += ["", "## Evidence and review priorities", "",
              f"The {c['claim_citations']:,} distinct claim citations carry the following native judgments. "
              "An unspecified direction leaves the source judgment unknown.", "",
              "| Direction | Citations |", "|---|---:|"]
    for key in ("support", "partial", "refute", "context_only", "unspecified"):
        lines.append(f"| {key.replace('_', ' ').capitalize()} | {c['directions'].get(key, 0):,} |")
    refute = ("One claim received a refuting citation." if c["refuted"] == 1 else
              f"{c['refuted']} distinct claims received a refuting citation.")
    both = (f"{c['opposed']} received both supporting and refuting citations." if c["opposed"] else
            "No claim in this sample received both supporting and refuting citations.")
    lines += ["", f"{refute} {both} "
              "Check the claim, evidence scope and edition before drawing a conclusion.", ""]
    if t:
        missing = (f"{t['missing_reference']:,} lack an explicit evidence reference."
                   if t["missing_reference"] else "Every assertion has an evidence reference.")
        lines += ["## TraitMech by topic", "",
                  f"A separate count of {t['records']:,} native records found "
                  f"{sum(t['topics'].values()):,} graph edge assertions. "
                  f"{missing} "
                  f"{t['co_located']:,} records contain both an assertion and a research lead. "
                  "These revision-specific counts stay separate from the citation index.", "",
                  f"Graphs marked mechanistic account for {t['scope']['MECHANISTIC']:,} assertions, "
                  f"nonmechanistic graphs for {t['scope']['NONMECHANISTIC']:,} and graphs awaiting "
                  f"scope review for {t['scope']['REVIEW_NEEDED']:,}. "
                  f"Evidence direction was unspecified for {t['directions']['UNSPECIFIED']:,} entries.", "",
                  "| Trait category | Assertions |", "|---|---:|"]
        for topic, count in t["topics"].most_common():
            lines.append(f"| {topic.replace('_', ' ').title()} | {count:,} |")
        lines.append("")
    if not public:
        if t and t["canary"]:
            lines += ["**One-record TraitMech canary.**", ""]
        top = sorted(g["by_source"].items(), key=lambda x: (-x[1], x[0]))
        lines += ["## Private follow-up", "",
                  "Research leads by volume. Assess priority from evidence and consequences.", "",
                  *(f"- {name} has {number:,} research leads." for name, number in top[:3] if number),
                  "",
                  "Start with claims that have refuting evidence. "
                  f"The saved ranking has {len(c['priorities'])} paper candidates with up to "
                  f"{c['potential']} additional claims that could be linked to PDFs. "
                  "Reconcile current availability first.", ""]
        for item in c["priorities"][:10]:
            lines.append(f"- Priority {item['rank']} adds up to {item['additional']} claims "
                         f"({item['cumulative']} cumulative).")
        leads = g["leads"]
        lines += ["", f"Run {leads['run']} has {len(leads['pairs'])} unconfirmed cross-Mech leads."
                  if leads else "Cross-Mech screen unavailable for these revisions.",
                  "Check a common resolution criterion on both native threads. "
                  "A resolved task can supply context while a related question stays open.", ""]
        if leads:
            for pair in leads["pairs"][:5]:
                a, b = pair["left"], pair["right"]
                lines.append(f"- {a['mech']} `{a['discussion_key'][:12]}` and "
                             f"{b['mech']} `{b['discussion_key'][:12]}` ({pair['relationship']})")
            lines.append("")
        if "inventory" in report:
            inv = report["inventory"]
            lines += [f"DOI inventory on {inv['day']} covered {inv['members']} sources and "
                      f"{inv['candidates']:,} candidates including frozen releases. "
                      f"{len(inv['different_revisions'])} harvest revisions differ from DOI inputs.", ""]
        lines += [f"Harvest run {g['run']} ({g['outcome']}). Excluded {g['retained_excluded']} stale rows. "
                  f"Last attempt {g['last_attempt']}. Claim index `{c['index']}`. "
                  f"Citation queue `{c['queue_index']}`."]
    else:
        if g["leads"]:
            matches = [p["relationship"] for p in g["leads"]["pairs"]]
            lines += ["## Cross-Mech review", "",
                      f"A text comparison flagged {matches.count('open-open')} pairs of open discussions "
                      f"and {matches.count('open-resolved')} pairs linking open discussions to resolved "
                      "ones. Similar wording can suggest a connection. A curator must check whether "
                      "the same answer would resolve both questions.", ""]
        lines += ["## Reading this snapshot", "",
                  "These dated aggregate counts come from separate local harvests. "
                  "The [discussion explorer](index.html) uses an earlier public snapshot. "
                  "Only the [curated registry](records/index.html) counts GapMech records. "
                  "Neither a discussion nor a citation creates a curated record automatically."]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("harvest", "index", "queued", "traits", "screen", "inventory", "feed"):
        parser.add_argument("--" + arg, type=Path, required=arg in ("harvest", "index", "queued"))
    parser.add_argument("--coverage", type=Path, required=True, help="Queue-claim-coverage snapshot")
    parser.add_argument("--claims-date", type=date.fromisoformat, required=True)
    parser.add_argument("--trait-record")
    parser.add_argument("--format", choices=["markdown", "json", "public"], default="markdown")
    args = parser.parse_args()
    if bool(args.inventory) != bool(args.feed) or (args.trait_record and not args.traits):
        parser.error("Pair --inventory with --feed and use --trait-record only with --traits")
    result = build(args)
    print(json.dumps(result, indent=2, sort_keys=True) if args.format == "json"
          else render(result, args.format == "public").rstrip())


if __name__ == "__main__":
    main()
