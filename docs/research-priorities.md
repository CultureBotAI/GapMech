# Research priorities across the Mechs

*Evidence review · 1 January 2027*

This report preserves the starting population. The [follow-up review of
56 flags](claims-and-gaps.md#what-the-56-disagreement-flags-meant) removed
12 further maintenance discussions and left 1,043 leads. The
[review of 348 possible curation tasks](claims-and-gaps.md#review-of-348-possible-curation-tasks)
routed another 26 to the owning Mechs, leaving **1,017 leads**. All eight
ranked questions and the next eight selections remain in scope.

The [mixed discussion review](mixed-review.md) gives a separate reading order
for the 221 leads that combine a scientific question with documentation work.

**Start with wheat yield and soil carbon.** Both studies report a measurable
difference that can be mistaken for the contribution of one component. The
wheat question turns on which comparison was made. The soil question turns
on what was measured. Both could change how existing results are cited.

This is a proposed order for evidence review. The eight questions are
editorial judgments, and each still needs scientific review before it can
become a curated GapMech record.

| Rank | Research question | Decision at stake |
|---:|---|---|
| 1 | How does wheat yield differ with and without the microbial component of the same seed coating? | What can be attributed to the microbes in field conditions |
| 2 | How much CO₂ from carbonate-amended soil represents biological respiration? | Whether the observed difference supports a carbon turnover claim |
| 3 | How much methane production in thawing peat comes from methylated substrates? | Which production pathways a methane budget must resolve |
| 4 | Does seawater composition explain methane changes beyond total salinity? | Whether a coastal forecast can use salinity alone |
| 5 | Does microbial iron acquisition explain which groups increase around drought-stressed sorghum roots? | Whether a proposed mechanism transfers to the field |
| 6 | Do yeast G bodies increase glycolytic flux independently of the broader response to low oxygen? | Whether a visible structure has a demonstrated metabolic function |
| 7 | When does avoiding old trails help a slime mould find a goal? | Where a navigation model should predict a benefit or a cost |
| 8 | Does the evidence uniquely identify the molecule called compound 3? | Whether downstream records can rely on a single chemical structure |

## 1. Wheat yield and the coating

**How does field yield differ between wheat receiving the same seed coating
with and without the microbial component?** The [wheat study, field Methods and Table 1](https://www.mdpi.com/2076-2607/14/7/1396)
reports the following site means. NC is the untreated control, CC is the
coating without the consortium, and BCC is the combined coating. The
Methods identify NC as the comparator at both sites.

| Site | Table 1 comparator | Comparator kg/ha | BCC kg/ha | Difference kg/ha | Relative difference |
|---|---|---:|---:|---:|---:|
| Hohhot | NC | 3,568.65 | 3,940.38 | +371.73 | +10.42% |
| Hulunbuir | **CC** | 4,627.50 | 5,021.58 | +394.08 | +8.52% |

Subtracting the comparator mean and dividing by it reproduces the Results
percentages. The Conclusions give 8.77% for Hulunbuir. Resolving that arithmetic
still leaves the identity of the control open.

**Why first.** Hohhot estimates a combined treatment contrast. If CC is
correct at Hulunbuir and the other components were matched, the second
contrast bears on the incremental contribution. If NC is correct, neither site
isolates it. Avoid pooling the two sites as evidence of a microbial effect.
A verified field treatment key could change the interpretation immediately.
Pot measurements answer a different question about a different setting.

[CommunityMech 409](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Wheat_SynCom_SASW01_Drought_Inoculant.yaml#L318)
tracks the scientific question. The [percentage discrepancy](https://github.com/CultureBotAI/CommunityMech/issues/1952)
and [control label](https://github.com/CultureBotAI/CommunityMech/issues/3026)
are separate curation tasks.

## 2. Soil respiration and carbonate

**Would the difference in respiration between mineral treatments persist
after accounting for CO₂ released by carbonate?** The
[soil microcosm study](https://www.nature.com/articles/s41598-026-49740-4_reference.pdf#page=5)
reports total CO₂ and explicitly leaves the abiotic contribution unresolved.
This limits the use of those observations in estimates of organic matter turnover.

**What would change the answer.** Compare the observed difference in total
CO₂ with an independent range for the difference in carbonate-derived CO₂.
Subtract the latter from the former. If the resulting range spans zero, the
direction of the biological effect remains uncertain. An equal carbonate
contribution in both treatments would cancel in this comparison. A fixed
fraction applied to all measurements would assume away the question.

This ranks second because the interpretation can be bounded before attributing
a mechanism. The separate question of how minerals stabilize organic matter
would remain open even with a perfect carbon balance.
[CommunityMech 407](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Microhabitat_Mineral_Fungal_Bacterial_SOM_SynCom.yaml#L317)

## 3. Methane production across a thaw gradient

**At Stordalen Mire, does the share of methane produced from methylated
substrates differ between bog and fen during comparable seasons?**
[The pathway study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10805028/)
found evidence of activity in both habitats. Transcript shares measure
investment in a pathway. A methane budget needs a share of gross production.
[The later multi-year study](https://www.nature.com/articles/s41586-026-11359-w)
adds habitat, depth and time context. Net surface flux also reflects methane
consumption and transport.

**What would change the answer.** A habitat-specific estimate of that share
with uncertainty, using independent constraints on the sources of methane,
would show whether a common value is defensible. Align depth and season before
comparing habitats. The potential effect on forecasts is large, but attributing
gross production is harder than checking a reported field contrast.
[CommunityMech 254](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Stordalen_Mire_Methylotrophic_Methanogenesis_Community.yaml#L417)

## 4. Coastal methane and seawater composition

**At comparable salinity, which differences in seawater composition predict a
change in net methane release from coastal forested wetland soil?**
[The wetland study](https://escholarship.org/uc/item/4n97x535)
found that the seawater mixtures changed gas emissions with and without
sulfate. Sulfate alone did not reproduce that response. These comparisons
narrow the explanation while leaving multiple ions varying together.

**What would change the answer.** Check whether composition improves predictions
in independent observations matched for salinity and wetland context. If the
ions always vary together, report the effect at the mixture level. This
question bears on coastal forecasts, but a single wetland study limits transfer.
It concerns net exchange, distinct from gross methane production in question 3.
[CommunityMech 258](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Coastal_Forested_Wetland_Seawater_Ion_Microcosm_Community.yaml#L476)

## 5. Iron availability and sorghum drought

**Does microbial iron acquisition explain the enrichment of particular
root-associated groups under drought once plant development and water status
are accounted for?** The [original study](https://www.nature.com/articles/s41467-021-23553-7)
connects field patterns in sorghum to evidence from other settings, including
maize. A [later sorghum study](https://pubmed.ncbi.nlm.nih.gov/40639853/)
also reports changes in host iron regulation and bacterial composition.
Host response could explain some of the association.

**What would change the answer.** Assess whether the association persists
within comparable field stages and across independent sorghum observations.
If it disappears after accounting for plant state, a direct microbial
explanation loses support. Persistence would help prioritize that explanation
but leave causality open. The field evidence is valuable, although the
different host and assay contexts make a single explanation difficult.
[CommunityMech 235](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Drought_Rhizosphere_Iron_Actinobacteria_Community.yaml#L258)

## 6. Yeast G bodies and metabolic output

**In yeast under low oxygen, does the concentration of glycolytic enzymes
in G bodies change flux independently of the rest of the cell’s stress response?**
[The initial observations](https://doi.org/10.1016/j.celrep.2017.06.082)
link these bodies to glucose consumption. [The follow-up](https://elifesciences.org/articles/48480)
implicates RNA in assembly. The two findings leave open how much the physical
organization itself contributes.

**What would change the answer.** Evidence separating organization from enzyme
abundance, growth state and other effects of low oxygen could support a causal
function. A difference in glucose consumption alone cannot distinguish
compartmentalization from broader metabolic changes. Resolving that distinction
could change how the structure is described. The need for independent evidence
lowers its near-term priority.
[CellStructureMech G body](https://github.com/CultureBotAI/CellStructureMech/blob/7e278cdc19d4a31c731dcc4d8e042231f2930e3b/data/structures/ribonucleoprotein/glycolytic_body.yaml#L686)

## 7. Slime trails and the cost of revisiting

**Does the need to backtrack predict when trail avoidance stops helping
*Physarum* reach a goal?** [Earlier work](https://pmc.ncbi.nlm.nih.gov/articles/PMC3491460/)
reported a navigation benefit. [A comparison across layouts](https://doi.org/10.1088/1361-6463/aa87df)
found that the advantage disappeared in a complex bounded setting.
[A later movement study](https://pubmed.ncbi.nlm.nih.gov/38517977/) links
self-avoidance to organism size. Area explored and success at reaching a goal
measure different outcomes.

**What would change the answer.** In existing trajectory data, check whether
goal success changes with the need to retrace a route at comparable body size.
If size alone accounts for the difference, the proposed explanation based on
layout weakens. This is a specific question about the limits of a behavioral
trait. Its relevance beyond the observed tasks is still unclear.
[TraitMech 715](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/extracellular_trail_based_spatial_memory.yaml#L83)

## 8. The identity of compound 3

**Which molecular connections and stereochemistry are supported for the
material labelled compound 3 in the original study?**
[Figure 2B and the accompanying results](https://ira.agroscope.ch/en-US/Page/Einzelpublikation/Download?einzelpublikationId=44495#page=5)
give a proposed structure. Composition and origin can be consistent with
more than one arrangement. The label is local to [this paper](https://pubmed.ncbi.nlm.nih.gov/31081214/).

**What would change the answer.** Look for independent structural evidence
that distinguishes the alternatives for the same material. A database entry
copied from the proposal adds no independent support. Until the structure
can be distinguished, keep exact chemical matches provisional. This question
has precise consequences for matching records, with a narrower scope than
the preceding questions.
[NaturalProductMech compound 3](https://github.com/CultureBotAI/NaturalProductMech/blob/aab2ed3f1a8438a2dcd3f26a46fc130c79441815/data/natural_products/amino_acids_and_peptides/compound-3.yaml#L85)

## How the shortlist was chosen

I prioritized questions where competing explanations lead to different
decisions. I considered the reach of the decision, the strength of the
evidence for an actual uncertainty, and whether a result could distinguish
the alternatives. A hard question can rank highly when the consequences
warrant it. No numerical score, citation threshold or quota by Mech was used.
This first pass favors carbon accounting, field attribution and uncertainty
that affects interpretation across records. A different choice of research
goals could change the order.

The January 1 harvest had partial fleet coverage. Of 1,214 open discussions,
151 went to owner issues and eight remained automated candidates. The
remaining **1,055 leads came from 995 records**. Each was matched by
record and discussion identity to its source revision. I checked the
question, rationale, status, kind and discussion evidence reference IDs
against the corresponding main branch on January 1. All matched. Related
topics were kept separate when they required different answers.

| Source | Leads | Records | Ranked | Next review |
|---|---:|---:|---:|---:|
| CommunityMech | 519 | 475 | 5 | 4 |
| TraitMech | 507 | 502 | 1 | 2 |
| CellStructureMech | 19 | 13 | 1 | 2 |
| NaturalProductMech | 10 | 5 | 1 | 0 |
| **Total** | **1,055** | **995** | **8** | **8** |

ProteinTraitsMech was unavailable. AIMech had partial coverage. PathwayMech
and CMMMech were unsupported. The results describe this harvest only.
The [review list](research-priorities-2027-01-01.tsv)
identifies all sixteen selections. The next eight include plant recovery
after drought, actin reuse and the long-term fitness interpretation of
bet hedging. Each needs a narrower comparison or an evidence check.

For the other 1,039 discussions, a text screen suggested a first reading task.
It checked for disagreement (56), possible curation work to separate (348),
scope or generalization (155), and causality (253), in that order. The remaining
227 start with a general evidence review. These cues assign work. They cannot
establish that an entry is technical, scientifically open or low priority.
No entry was deleted on that basis.

I checked the cited literature for the ranked questions, with targeted
searches for later evidence. The other leads still need individual
literature reviews. A missing paper in the shared catalog says nothing
about whether its research question has been answered.
