# T-3058 · Does dive-edge order forecast the next paired minke departure?

**The forecast missed its planned improvement.** Equal-group Brier loss fell from **0.24041 to 0.24018**, a gain of **0.00023** against the planned **0.01**. Only group 6 gained anything, and dropping it left a gain of zero. Changing one tag's clock by 15 or 30 seconds gave zero gain or higher loss.

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3058](https://github.com/DenisSergeevitch/whales2human/pull/3058) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/e798fc3e63f1436e754edaa3f15ea69d0461a494/experiments/recheck-minke-next-start/plan.md) · [offline replay](../../experiments/README.md#t-3058-paired-minke-next-starts).

## What was predicted

At the later end of a paired dive, while both whales were still at the surface in the catalogue, forecast whether their next catalogued starts would be within 30 seconds of one another and both within five minutes. The baseline used each whale's recent dive and surface pace, current dive length and elapsed surface time, and the pair's recent offset at both edges. The added feature marked when the same whale was earlier than its usual relative phase at both edges. A fold used the baseline unchanged when the fitted coefficient for that feature was zero or negative, as planned.

[T-2749](../current/lunge-step.md) studied lunges once the same whales had already started a common dive. [T-2531](../current/dive-lead.md) predicted which whale went first among known later joint dives of sperm whales. This comparison predicts the occurrence of a joint dive before the next start is catalogued. All simultaneous members, overlapping views and overnight windows stayed in one biological group for scoring.

## Recorded clocks

| Group | Retained | Paired next starts | Baseline Brier | With order | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 0 | — | — | — |
| 2 | 7 | 5 | 0.27985 | 0.27985 | 0 |
| 3 | 122 | 118 | 0.10760 | 0.10760 | 0 |
| 4 | 93 | 64 | 0.20879 | 0.20879 | 0 |
| 5 | 120 | 95 | 0.19955 | 0.19955 | 0 |
| 6 | 31 | 9 | 0.40626 | 0.40509 | +0.00117 |
| Total landmarks and equal-group scores | 373 | 291 | 0.24041 | 0.24018 | +0.00023 |

Of 887 candidate start pairs, 96 had an open matching window, 199 were nonunique, 7 ran beyond the company interval, 161 already had a next start, and 45 lacked past history. There were no duplicates. Six of the remaining 379 landmarks lacked the full forecast horizon inside the company window. One of those six also lacked a later complete dive to bracket the horizon on both tags. The 373 retained landmarks covered 13 pair-event combinations. Group 1 contributed two candidates, one outside the company window and one short of history. Five groups included both outcomes and both order states. For example, group 3 had 59 paired next starts in each order state, from 62 without persistence and 60 with it.

The five scored groups each had one vote. Leaving out any group except group 6 raised gain to +0.00029. Leaving out group 6 removed the entire gain. The directional guard kept the baseline in groups 2–5. These are group influence checks on reused data.

## Fixed clock offsets

Each row repeats the matching, history, forecast and outcome for that offset to the lexically second tag, with the same company windows. All five scenarios had five supported groups. The number retained is allowed to change because different current dives can match and the forecast may already be underway under another clock.

| Second tag shifted by | Retained | Paired next starts | Baseline Brier | With order | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| −30 s | 146 | 81 | 0.29524 | 0.29524 | 0 |
| −15 s | 269 | 197 | 0.21475 | 0.21777 | −0.00303 |
| 0 s | 373 | 291 | 0.24041 | 0.24018 | +0.00023 |
| +15 s | 341 | 265 | 0.23141 | 0.23179 | −0.00038 |
| +30 s | 165 | 110 | 0.27267 | 0.27267 | 0 |

## Verification and limits

Two programs written by the same agent separately reconstructed candidates, attrition and group outcome-by-order counts from the pinned Git blobs. One used indexed matching and a Cholesky solve. The check used exhaustive matching and coordinate fitting, and matched scored losses to within 1e-9. The complete case decisions can be regenerated locally with the scorer's optional private-output argument. The frozen plan stayed in place. A keyword-literal parser fix was made before the first successful outcome run.

Allen and colleagues selected the underlying groups for observed company and coordinated movement. The depth threshold catalogue can bracket a prediction horizon with complete dives, but provides neither raw pressure continuity nor verified relative clocks. A depth crossing enters the catalogue only once it meets the dive definition. The forecast therefore concerns the catalogue's endpoints. Common prey, changes in activity, clock drift and relationships between the animals remain possible explanations. A new test could apply the frozen timing rule to independently sampled company with synchronized pressure tags and continuous coverage. A sound-based test would also need source and recipient evidence.

Credit [S2749M](../../SOURCES.md#s2749m-lunges-of-antarctic-minke-whales), David Cade, Shirel Kahane-Rapport, William Gough, KC Bierlich, Jake Linsky, John Calambokidis, David Johnston, Jeremy Goldbogen and Ari Friedlaender, [Minke data](https://purl.stanford.edu/pm378wm1385), version 6, CC BY-NC-SA 4.0. T-2749 derived the dive catalogue. Company-interval facts come from [Allen et al. (2024), Table 1](https://doi.org/10.1007/s00265-024-03481-4).
