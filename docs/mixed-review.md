# Which mixed discussions should we rewrite first?

*Editorial review · 1 January 2027*

The [primary literature review](mixed-evidence.md) revisits these drafts.
It moves prey carbon, the spring biofilm and diatom valve timing to the
front of the queue for curator review. The original order below records
where the review began.

**The original priorities were soil carbon and root colonization.** In both cases a reader
could interpret a reported quantity as evidence for a different process.
Correcting a citation or adding a name to a roster would leave that
distinction unresolved.

This [queue of 221 discussions](mixed-review-2027-01-01.tsv) is the mixed
subset of the [348 reviewed leads](claims-and-gaps.md#review-of-348-possible-curation-tasks).
The ranks apply only within this subset. The [first eight proposals](research-priorities.md)
and the eight selections following them are separate.

| Review order | Discussions | What to do |
|---|---:|---|
| 1–8 | 8 | Check the comparison and the original sources behind each draft below |
| Next | 12 | Narrow the question to one setting or outcome before ranking it |
| Evidence | 57 | Identify what the source measured and the alternative explanation still in play |
| Annotation | 144 | Set aside work on labels, models and identifiers. Look for a separate observation that motivates a question |

The descriptions below summarize the linked Mech records. These are **draft
questions for evidence review**. A full literature review could settle any
of them. If a source already answers the question, record that answer. If
only documentation work remains, use the [owner issue process](CURATION.md#route-maintenance-safely).

## Eight questions to check first

I gave priority to distinctions that change how a result can be used, then
to cases where the record suggests what evidence could distinguish the
answers. The first two could change the interpretation of a reported
effect. The fourth affects a practical decision, but the jump from
laboratory to field makes it harder to assess. The last two depend on
whether observations at different stages or under different loads can be
compared. No score or quota determined the order.

### 1. Soil carbon in lettuce pots

**Did carbon fixation increase in the treated pots relative to the comparison pots?**

[CommunityMech 362](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Sphingobium_Nitrososphaera_Phenanthrene_Carbon_SynCom.yaml#L276)
describes higher soil carbon stocks and a model linking them to microbial
abundances. A stock can also rise when less carbon leaves. A reviewer
estimating carbon uptake needs evidence about the rate of fixation over
the same interval. Check the model documentation separately. Even a clear
rate difference would leave each community member’s contribution open.

### 2. Arrival order on roots

**At the final SC3 root observation, how did the absolute abundance of
the same group differ when it arrived early or late on the same host?**

[CommunityMech 40](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Lotus_LjSC3.yaml#L576)
reports a smaller relative share for late arrivals. The total load result
alone cannot show whether matching populations differed in absolute numbers
across arrival orders. Compare each group when it arrived early and late
on the same host, using abundance and total load from the same samples.
This changes how strongly the result supports exclusion. Resolve roster
names separately and keep the other community experiments distinct.

### 3. Routes of prey carbon

**What fraction of prey-derived carbon in Ochromonas BG-1 biomass was
respired and fixed again before incorporation?**

[TraitMech 628](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/phagotrophy.yaml#L84)
attributes carbon to prey. The same origin is compatible with several
routes, including uptake of material released into the surroundings.
Evidence that bounds each route could change a carbon budget even if the
total fraction from prey stayed the same. A protein accession would help
identify a participant but could not assign that fraction.

### 4. Iron removal beyond the laboratory

**In field treatment of acid mine drainage, how does iron removal with
A22ED9 compare with otherwise similar treatment without it?**

[CommunityMech 406](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Meghalaya_Bacillus_Consortia_A22ED9.yaml#L259)
describes laboratory results. Check whether later field reports give
comparable iron inputs, outputs and time periods for both conditions.
That contrast would inform whether the laboratory result transfers to
practice. Keep species assignments and results for other metals separate.
The comparison with individual members is a different question.

### 5. Lipid droplet uptake and breakdown

**In the yeast observations that document uptake, how much of the delivered
lipid was subsequently broken down inside the vacuole?**

[TraitMech 644](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/lipophagy.yaml#L61)
distinguishes studies that follow breakdown from those reporting delivery.
Match the fate of the lipid to the conditions in which uptake was observed.
Loss of stored lipid elsewhere in the cell could otherwise be attributed
to the vacuole. Keep strain provenance separate and check whether the
existing breakdown evidence already covers the same conditions.

### 6. Neighbors in a spring biofilm

**Do the small cells associated with sulfur-oxidizing filaments in this
spring exchange metabolites with the filaments?**

[CommunityMech 222](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Sulfide_Spring_Autotrophic_CPR_Biofilm.yaml#L445)
distinguishes proximity from exchange. Evidence tying a transfer to
both observed partners would change whether an interaction belongs in
the community model. A shared environment could also explain proximity.
Resolve the identities of the imaged cells separately before assigning an
interaction to a named group.

### 7. How a diatom valve takes shape

**During valve formation in the CCMP1335 observations, does membrane shape
anticipate the local outline of newly deposited silica?**

[TraitMech 691](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/diatom_frustule_production.yaml#L58)
describes images of different cells ordered by inferred maturity. A sequence
within a single cell could distinguish an earlier outline from one that
appears alongside the silica. Timing alone would still leave causation
open. This affects the interpretation of the proposed mold. Reconcile
historical organism names separately.

### 8. Comparing stalk contraction

**How much variation in the reduction of end-to-end stalk length remains
across the Vorticella observations at comparable loads?**

[TraitMech 730](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/stalk_contraction.yaml#L92)
distinguishes the distance between the ends from length along the curved
stalk. Check whether physical load, initial geometry and time resolution
overlap across observations. A difference that persists would warrant a
closer look at the biological explanation. If the ranges do not overlap,
leave the comparison open. Verify the source organisms independently.

## Twelve questions to narrow next

These drafts each isolate one uncertainty. The last column identifies
something to check separately before deciding if the comparison is sound.

| Discussion | Draft question | Separate check |
|---|---|---|
| [CommunityMech 112](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Tribromophenol_Anaerobic_Bioremediation_SynCom.yaml#L343) | Does the first participant benefit from the later transformation in this treatment sequence? | Which participants the report identifies |
| [CommunityMech 181](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Pseudomonas_Rhodococcus_Chloronitrobenzene_Coculture.yaml#L332) | In the reported pair, is transfer of intermediates one-way or reciprocal? | Direction labels in the graph |
| [CommunityMech 271](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Propanotrophic_Chlorinated_Ethene_Cometabolism_Enrichment.yaml#L548) | How much of the observed transformation is attributable to the most abundant population? | Which activity measurements the source reports |
| [CommunityMech 288](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Shewanella_Pseudomonas_Fe0_Electrosyntrophic_Denitrifying_Consortium.yaml#L217) | Does product removal by the partner change the donor’s metabolism in this system? | The meaning of the source terminology |
| [CommunityMech 299](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Ensifer_YF2_Sphingobacterium_Y2_Polyethylene_Degrading_Consortium.yaml#L160) | How much of the pair’s reported performance difference depends on exchange between YF2 and Y2? | The exact comparison and participant labels |
| [CommunityMech 343](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Komagataella_Ecoli_Coinducible_Biosynthesis_Coculture.yaml#L178) | Does either partner’s growth depend on the other under the shared signal? | The paper’s description of the two participants |
| [CommunityMech 389](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Rumen_Substrate_Adapted_Lignocellulose_Enrichment_Consortia.yaml#L597) | What contribution, if any, do fungi make to substrate breakdown in these communities? | The taxonomic coverage of the bacterial survey |
| [CommunityMech 442](https://github.com/CultureBotAI/CommunityMech/blob/3c5def5c6714c19b3996a9dcbf2078b8fca8c7b7/kb/communities/Mangrove_Benzene_MFC_Bioanode_Consortium.yaml#L373) | Which species account for the reported genus-level abundances in the final biofilm? | [Name and data citation](https://github.com/CultureBotAI/CommunityMech/issues/3032) |
| [TraitMech 689](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/coccolith_production.yaml#L60) | How stable is coccolith production across descendants of the historical collection material? | The relationship between collection and study material |
| [TraitMech 690](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/biomineralization.yaml#L77) | In one reported community, what share of mineral formation can changes in the surrounding medium explain? | The mineral phase and scale of observation |
| [TraitMech 692](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/diatom_seta_production.yaml#L60) | Does the organic sheath guide the shape of a developing diatom seta? | Which images establish location and which establish timing |
| [TraitMech 710](https://github.com/CultureBotAI/TraitMech/blob/f9a323c34de9b2d43494cbdb067bee7115fc5dbe/data/traits/physiology/cellular_rejuvenation.yaml#L82) | What explains recovery of sexual activity without a corresponding rise in division rate in the aging Paramecium cells? | Separate the original cell’s history from observations on descendants |

## When to revisit the other 201

For the **57 evidence checks**, start with the outcome in the source.
For example, a change in the amount of material present can reflect either
production or loss. A question about turnover needs a reason to distinguish
those possibilities in the same setting.

For the **144 annotation checks**, first separate the database claim from
the observation. In 65 entries the discussion explicitly concerns a model
label. A model match alone supplies no reason to rank a biological question.
Move a lead forward when a curator can name an observation, a plausible
alternative and a consequence of telling them apart. The queue is an order
for reading, without a judgment that the remaining topics lack importance.

Every row links to its source discussion at the January harvest revision.
All 221 matched the latest fetched discussions on January 1 for wording,
rationale, status, kind and discussion reference IDs. This check covered
the source records. It did not independently verify the cited papers.
