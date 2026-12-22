# Findings and their limits

A **coda** is a short pattern of clicks. A **gap** is the interval from one click to the next within a pattern. A **role** is a label for a sound source in a particular recording. The same number in another recording can refer to a different animal.

| Record | Prediction | Status | What you can inspect |
| --- | --- | --- | --- |
| [W01](closing.md) | How soon a rapid sequence ends | Transferred across collections | Raw annotation replay, same-date controls, abstentions; [order-preserving sensitivity check](closing-gap-order.md) and [smooth cuts](smooth-cut.md) and [a repeated ending](../theories/failed/overlap-audit.md#where-the-same-ending-counted-twice) |
| [W02](dive.md) | How long the caller stays submerged | Exploratory, seven dates | All 45 decisions, movement comparison, [equal-date sensitivity](dive-equal-date.md) and original sensor replay for the selected events. [Five disagreements](dive-measurement.md) and [a possible tie under overlap](dive-overlap.md) |
| [W03](paired-starts.md) | When two voices can start a different rhythm | A timing bound in selected cases | 19 derived pairs, an exception and rotations within recordings |
| [W03 robustness](paired-starts-robustness.md) | How fragile the synchrony association is | Qualification (T-221), reanalysis | Boundary curve, leave-one-out, overlapping histories, rotation tail |
| [W04](fourth-click.md) | Whether a call will reach seven clicks | Stronger in the Caribbean sample | Counts by date, coverage and matched openings |
| [Third-click timing transfer](watkins-pace.md) | How long the next two gaps will be, given the first two | Inconclusive in Watkins, failed in the [Balearic archive](balearic-pace.md) | Locked plans, simple comparators and archive replays |
| [Pulse spacing](pulse-views.md) | Whether two tags registered the same change | A measurement counterexample | Two-tag matching, [competing peaks](pulse-views.md#two-possible-delays-in-one-click), [sound paths](../experiments/pulse-path.md) and [five-second forecasts](../theories/failed/pulse-turn-5s.md) |
| [Galápagos clan mixture](galapagos-clan-mixture.md) | Whether seven S02 clan distributions mix to S03 lengths | Exploratory (T-203), reanalysis | Likelihood-fit TV, direct TV minimum, bootstrap limits |
| [S03 subset fits](s03-misfit-diagnosis.md) | How classified and unclassified S03 codas fit separate clan mixtures | Exploratory (T-229), reanalysis | Per-subset TV, overlapping bootstrap intervals |
| [W01 clan length split](closing-clan-ceiling.md) | How the W01 matched rows split by clan and length | Qualification (T-193), reanalysis | Per-clan length decomposition of the #46 rows |
| [W04 birth exclusion](fourth-click-birth-robust.md) | Whether the Caribbean W04 advantage depends on the birth encounter | Qualification (T-197), reanalysis | Birth-exclusion counts, two annotation estimates, strict 160 ms boundary |
| [W04 outside its launch comparison](fourth-click-new-encounters.md) | The same rule, frozen, on 1981–1995 and 2018–2020 Caribbean recordings outside the published W04 launch comparison | Held in the annotated table of the same population, 7/19 vs 0.33 on nine matched dates, five with hits; 10 of 19 cases with unit label `UNK`, so the number of independent groups is unknown; source audio not public; reproduced by a second analyst; Mediterranean data have no eligible openings ([T-28](https://github.com/DenisSergeevitch/whales2human/pull/28)) | Per-case and per-date tables, frozen plan, Mediterranean abstention counts |

Some findings predict recorded structure. Others describe the caller's own behavior. The [recipient question](../theories/current/dive-intention.md) remains open. See [unsuccessful tests](../theories/failed/) before proposing a new experiment.

For results from other teams, with how firmly each is supported and which have an open rival explanation, see [What published research already supports](published.md). Nothing on that page counts as a check here.
