# What the evidence says about eight draft questions

*Primary literature review · 1 January 2027*

**Start with the route of prey carbon.** A published percentage answers
where the carbon came from. Using it to quantify how that carbon reached
algal biomass would give the number a different meaning. The authors
themselves discuss a second route.

This review revisits the [eight ranked drafts](mixed-review.md) using
[eleven primary papers](mixed-sources-2027-01-01.tsv). Numbers below follow
the original reading order. The evidence changes which drafts deserve
attention first.

| Decision | Drafts | Reason |
|---|---|---|
| Take to curator review | [3](#3-prey-carbon), [6](#6-spring-biofilm), [7](#7-diatom-valve) | The papers make a specific alternative explanation or limit visible |
| Narrow the question | [4](#4-iron-removal), [5](#5-yeast-lipid-breakdown) | A field comparison or a quantitative fraction would add information beyond the existing result |
| Hold | [1](#1-soil-carbon), [2](#2-root-colonization), [8](#8-stalk-contraction) | Full methods, linked data or comparability could settle the apparent gap |

**Three questions now await human review.** Each `PROPOSED` record links
the uncertainty to a specific observation and its original Mech discussion.
The review covers the papers below and selected related work. A question
left open by a study may have an answer elsewhere.

| Draft | GapMech record | Original discussion | License for quoted passages |
|---|---|---|---|
| 3 | [How much prey carbon was fixed again after respiration?](records/records/recycling_of_prey_carbon_in_ochromonas_bg_1.html) | [TraitMech 628](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/phagotrophy.yaml#L84) | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| 6 | [Do neighboring cells in the MS4 biofilm exchange metabolites?](records/records/metabolite_exchange_between_neighboring_cells_in_the_alum_rock_ms4_biofilm.html) | [CommunityMech 222](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Sulfide_Spring_Autotrophic_CPR_Biofilm.yaml#L445) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| 7 | [Does membrane curvature precede the silica pore outline?](records/records/timing_of_membrane_curvature_and_silica_pore_formation_in_diatom_valves.html) | [TraitMech 691](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/diatom_frustule_production.yaml#L58) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

## 1. Soil carbon

**Hold for the full methods.** Did fixation rates differ between the
treated lettuce pots and the corresponding control pots?

[Zhang et al. (2026)](https://doi.org/10.1016/j.jenvman.2026.129643)
report higher soil carbon measures and associate the change with microbial
abundance through statistical models. The [abstract](https://pubmed.ncbi.nlm.nih.gov/41967346/)
and [publisher preview](https://www.sciencedirect.com/science/article/pii/S0301479726011035)
do not give a treatment contrast in carbon fixed per unit time that I could verify.
Higher stocks could also reflect lower losses or other inputs.

The full methods and supplements remain unchecked. Look for a direct
estimate of fixation over a specified interval and its comparison group.
If that contrast is reported, capture the result. In the meantime, keep
access to the article as a documentation task. This paper cannot yet
support a claim that the measurement is missing.

## 2. Root colonization

**Hold for the source data.** In the SC3 comparison on the same host, how
did the absolute abundance of a given group differ with arrival order?

[Wippel et al. (2021)](https://doi.org/10.1038/s41564-021-00941-9)
report an arrival-order effect on relative abundance in experiment L
([Figure 5d–e and accompanying text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8387241/)).
The paper also reports no significant increase in total bacterial load
after the second arrival, citing Supplementary Figure 3. The load measure
uses bacterial DNA relative to plant DNA. A nonsignificant result does
not establish identical totals across groups.

Check whether the composition and load data can be paired by sample and
host using the [authors’ analysis materials](https://github.com/garridoo/ljsphere).
Even a matched estimate would be in units of the load proxy. Reporting
cell counts would require independent justification. The raw-data join
and the supplementary figure have not been independently checked. Keep
absolute exclusion out of the interpretation.

## 3. Prey carbon

**Take to curator review first.** What fraction of prey-derived carbon
in *Ochromonas* BG-1 biomass passed through respiration and carbon
refixation before incorporation?

[Terrado et al. (2017)](https://doi.org/10.1038/ismej.2017.68)
estimate that 84–99% of the carbon came from bacterial prey in the
reported setting. In the [Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC5563956/)
they explain that carbon originating in prey can be respired and
subsequently fixed by the alga. Both routes retain the same source
attribution. The reported range therefore cannot be read as the fraction
directly assimilated, and its complement cannot estimate recycling.

**Why it matters.** A carbon budget could attribute the entire prey
contribution to one route. An independent bound on recycled carbon in
this strain and setting would change that interpretation. Keep dissolved
organic material distinct from respired carbon. Results for a different
strain would require a separate scope judgment.

## 4. Iron removal

**Narrow to a field comparison.** In acid mine drainage, how does net iron
removal with A22ED9 compare with otherwise similar treatment without it
over the same period?

[Ka-Ot et al. (2026)](https://doi.org/10.1038/s41598-026-49136-4)
report laboratory removal results. Their [discussion of limitations](https://www.nature.com/articles/s41598-026-49136-4)
explicitly identifies field validation as outstanding in that study.
This establishes the boundary of the paper. It leaves the field effect,
including its direction, undetermined.

A field report with the same consortium, a clear comparator and comparable
incoming and outgoing iron would bear on this question. I found no such
comparison in the material checked. The laboratory comparison with the
individual members and the observations for other metals answer different
questions. Keep the draft conditional on a further field-literature check.

## 5. Yeast lipid breakdown

**Keep the quantitative question.** Of the lipid delivered to the yeast
vacuole in a defined observation period, what fraction was broken down
there over that period?

| Primary evidence | What it can establish |
|---|---|
| [van Zutphen et al. (2014)](https://doi.org/10.1091/mbc.e13-08-0448), Figure 7 and Discussion | Vacuolar lipid breakdown has direct support. The paper distinguishes vacuolar and cytosolic activity. A general question about whether breakdown occurs is already answered in this setting. |
| [Álvarez-Guerra et al. (2024)](https://doi.org/10.1016/j.devcel.2024.01.014), [abstract](https://pubmed.ncbi.nlm.nih.gov/38354739/) | The reported endpoint includes delivery of droplets to the vacuole. The abstract alone does not quantify the fraction subsequently broken down. |
| [Kang et al. (2024)](https://doi.org/10.1080/15548627.2024.2325297), [Figures 1 and 4](https://pubmed.ncbi.nlm.nih.gov/38425021/) | The proportion of cells with vacuolar droplets counts cells. The authors also distinguish droplet surface protein loss from uptake. Neither outcome supplies the mass of lipid consumed. |

The denominator must be lipid delivered in the same setting and time
window. Whole-cell lipid loss can also reflect breakdown elsewhere.
Before proposing this question, check whether a paper already reports
both quantities for the same material. Combining percentages from these
different endpoints would create a misleading estimate.

## 6. Spring biofilm

**Take to curator review.** At the MS4 spring in Alum Rock, do the small
cells associated with sulfur-bearing filaments exchange metabolites with
those filaments?

[Valentin-Alvarado et al. (2024)](https://doi.org/10.1186/s40168-023-01704-w)
show cells on or near filaments in [Figures 2 and 4 and the accompanying discussion](https://link.springer.com/article/10.1186/s40168-023-01704-w).
The authors explicitly qualify the identity of the small cells. They
propose a possible role in sulfur cycling. Cell identity, proximity and
predicted metabolic capacity cannot by themselves establish exchange.

**Why it matters.** A shared habitat could itself explain proximity.
A model of the spring would treat a shared habitat and a transfer
between partners differently. A result linking material
to both observed partners could distinguish them. Until then, preserve
the observation of proximity and avoid assigning a direction or a named
partner to an inferred transfer.

## 7. Diatom valve

**Take to curator review.** In CCMP1335, does local membrane curvature
precede the corresponding silica outline at the same position during
valve formation?

[Aram et al. (2024)](https://doi.org/10.1038/s41467-024-52211-x)
present a model in which the membrane shapes the silica. Their
[Figure 2 and Results](https://pmc.ncbi.nlm.nih.gov/articles/PMC11385223/)
order observations from different cells by indicators of maturity,
including size, thickness and ornamentation. That ordering supports a
developmental interpretation but cannot give the time difference between
two changes at one location in a single cell.

**Why it matters.** A membrane outline that reliably appears first would
strengthen the proposed interpretation. Simultaneous or later appearance
would change it. Even a consistent lead in time would leave the causal
mechanism open. Keep the timing question distinct from the broader claim
that the membrane shapes the valve.

## 8. Stalk contraction

**Hold the cross-study estimate.** How much variation in end-to-end
shortening remains at comparable physical loads?

[Kamiguri et al. (2012)](https://doi.org/10.2142/biophysics.8.1)
trace the geometry of a coiling stalk in [Figures 3–5](https://www.jstage.jst.go.jp/article/biophysics/8/0/8_0_1/_pdf).
The distance between the ends can fall while length along the stalk
stays constant. [Ryu et al. (2012)](https://doi.org/10.1016/j.bpj.2012.07.038)
relate the contraction of *Vorticella convallaria* to resistance and
initial length in [Figures 2 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3433611/).
Their results already support load dependence.

The papers use different descriptions of motion and different organism
labels. I could not verify common load ranges and a common length measure
across the two series. Do not pool them or interpret the residual as
biological variation. A defensible comparison would first have to match
geometry, external load and timing within a compatible series.
