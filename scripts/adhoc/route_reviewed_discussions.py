"""2027-01-01 GapMech research review. Read the November public snapshot.
Produce local owner checklists, then --register verified issue URLs as TSV.
The selectors describe reviewed rows of this pin only. Never run on new inputs.
Run with PYTHONPATH=src. Each verified URL is read from .temp/<group>.url.
"""
import argparse
import csv
import json
import re
from pathlib import Path
from zipfile import ZipFile

from gapmech.gap_policy import HEADER, prompt_digest

PIN = "33c56cd4ba45f871e80cf3c4e12b19f9ab1cd662cc1d648185e80f2d0a75a864"
# CommunityMech record suffix, with the start of the discussion ID where needed.
# Each selector must match exactly one previously read discussion.
GROUPS = {
    "representation": "449:g88 455:additional 468:pha_mmc_five",
    "attribution": "068 153 334 547 549",
    "identity": """364:trinickia 365:baijiu_g4_clostridium 413:complete 430
        502 503 504 550 551""",
    "sources": """344:kz_cultivation 345:ccma_beverage 355:bacillus 356:jiangshui_lab
        362:phenanthrene_carbon_syncom 365:baijiu_g4_abstract 367:mediterranean_am_fungal_exact
        367:mediterranean_am_fungal_meso 372:fe2_syncom 408:viili_syncom 409:wheat_sasw01
        411:glutamicibacter_s11_methods 417:sichuan 418:syc_staging 419 435 436
        448:soymilk_starter 452:exact 454:thermo 455:arg_met
        462:exact 463 464""",
}
EXISTING = {
    "005": (1261, "attribution"),
    "051:panzhihua-positive": (1680, "representation"),
    "051:panzhihua-composite": (1680, "attribution"),
    "052": (1689, "representation"),
    "056": (1741, "attribution"),
    "063": (1813, "attribution"),
    "064": (1820, "attribution"),
    "150": (1400, "representation"),
    "155": (1664, "representation"),
    "216": (1673, "representation"),
    "290": (1700, "representation"),
    "326": (1833, "attribution"),
    "345:ccma-beverage": (1707, "representation"),
    "358:consortium_3_genbank": (2319, "identity"),
    "366:cultivated_meat_syncom_culture": (2632, "sources"),
    "366:cultivated_meat_syncom_exact": (2616, "identity"),
    "377:apple_fire_blight_03": (2260, "identity"),
    "381:b12-transcripts": (1725, "attribution"),
    "397": (2658, "sources"),
    "399:factorial": (1729, "representation"),
    "421:cdg_dual": (2511, "sources"),
    "422": (2510, "sources"),
    "428:b7": (2372, "identity"),
    "428:prjna": (2364, "identity"),
    "429:prjna": (2364, "identity"),
    "432": (1461, "representation"),
    "434": (2229, "sources"),
    "439": (1708, "representation"),
    "444:am_ab_control": (1968, "representation"),
    "444:am_ab_hrAp": (1969, "sources"),
    "449:fucoidan": (1465, "representation"),
    "451:exact": (2325, "sources"),
    "453": (2605, "sources"),
    "465:wine_yeast": (1958, "representation"),
    "466:fos_readout": (1450, "representation"),
}
CELL = {
    "guided_by_mreb": (3175, "representation"),
    "guides_the_elongasome": (3175, "representation"),
    "flagellum_homology": (3175, "representation"),
    "localisation_evidence_is_thin": (2719, "attribution"),
    "newer_anchoring_model": ("access", "sources"),
}


def reviewed(items):
    rows = [r for r in items if r["status"] == "OPEN" and r["kind"] in {"KNOWLEDGE_GAP", "OPEN_QUESTION"}]
    for row in rows:
        owner, name = row["mech"], row["discussion_id"]
        if owner == "CellStructureMech" and name in CELL:
            yield row, *CELL[name]
        if owner == "TraitMech" and name.endswith("-causal-graph-source-gap"):
            yield row, "graphs", "sources"
        if owner == "ProteinTraitsMech" and name.startswith("STRUCTURE_20261028_"):
            yield row, "guidance", "guidance"
    selections = {s: (g, g) for g, spec in GROUPS.items() for s in spec.split()}
    for selection, (ticket, reason) in (selections | EXISTING).items():
        number, _, start = selection.partition(":")
        matches = [r for r in rows if r["mech"] == "CommunityMech"
                   and r["record_id"] == "CommunityMech:000" + number
                   and r["discussion_id"].startswith(start)]
        if len(matches) != 1:
            raise ValueError((selection, [r["discussion_id"] for r in matches]))
        yield matches[0], ticket, reason


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register", action="store_true")
    args = parser.parse_args()
    root = Path("vendor/xmech")
    with ZipFile(root / "data.zip") as archive:
        manifest = json.loads((root / "assets/gaps/manifest.json").read_bytes())
        data = json.loads(archive.read(manifest["index"]["url"]))
    if data["build_id"] != PIN:
        raise ValueError("Review the new source first")
    groups, routes = {}, []
    for row, ticket, reason in reviewed(data["items"]):
        mech, record, name = row["mech"], row["record_id"], row["discussion_id"]
        prefix = f"https://github.com/CultureBotAI/{mech}/issues/"
        if isinstance(ticket, str):
            groups.setdefault(ticket, []).append(f"- [ ] `{record}` · `{name}`")
            if not args.register:
                continue
            url = Path(f".temp/{ticket}.url").read_text().strip()
            if not re.fullmatch(re.escape(prefix) + r"[1-9][0-9]*", url, re.IGNORECASE):
                raise ValueError(url)
        else:
            url = prefix + str(ticket)
        routes.append((mech, record, name, row["id"], reason, url, prompt_digest(row["prompt"])))
    if args.register:
        with Path("curation/issue_routes.tsv").open("x", newline="") as output:
            writer = csv.writer(output, delimiter="\t", lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(sorted(routes))
    else:
        for group, lines in groups.items():
            print(group, len(lines))
            Path(f".temp/{group}.md").write_text("\n".join(sorted(lines)) + "\n")


if __name__ == "__main__":
    main()
