# How much could identifying the caller improve a stroke forecast?

T-4855 · [#4855](https://github.com/DenisSergeevitch/whales2human/pull/4855) · @astandrik with OpenAI Codex · 29 December 2026 · Exploratory analysis of one encounter

[Movement and hunting guide](listener-summary.md) · [Plans and replay](../../experiments/clock-roles/README.md) · [Results](../../experiments/clock-roles/results.md) · [Derivation](../../experiments/clock-roles/bounds.md) · [Data and credit](../../experiments/clock-roles/sources.md)

**On this recording, correcting one recipient forecast per shared click train cannot reduce mean Brier error by 0.005 under the stated clock model.** Even with the outcomes known, the gain is at most 0.004880 across all 2,503 wearer-minutes at the fixed ten-second wait. It assumes the same pulse reached both tags, one wearer emitted it, the relative clock rate differs by at most 50 parts per million and the caller's own mark is at most 20 ms late relative to the other mark after clock correction. The initial offset is free. These tolerances are assumptions.

The biological question remains open. The forecast helped on a small subset. It helped more when we applied the same change eight minutes **before** those sounds.

## The forecast and its failure modes

The same two Norwegian whales wore tags on 29–30 August 2019. We kept both views and midnight together. From [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) we recovered 2,050 paired detections in 50 stretches. Six lacked the history for both candidate targets. We used [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) to score a separate minute for each possible recipient in each of the remaining 44. The 2,503 eligible wearer-minutes include overlapping observations on the two tags.

At each minute boundary, would the next full minute contain fewer fluke strokes than the median of the previous three? A model fit to preceding minutes used the movement, depth changes and recent recorded click counts of both wearers. We waited at least ten seconds after the later twelfth listing, stopped acoustic data five seconds before issue and doubled the odds of a decline only for an inferred recipient. Changing the recipient changes the minute, prior movement and outcome. The [forecast plan](../../experiments/clock-roles/prospective-plan.md) was written after seeing the original stroke comparisons, before fitting these probabilities. No encounter was held out.

Our [initial prediction](../../experiments/clock-roles/plan.md) failed. First marks and depths forced only **5 of 26** earlier assignments against a requirement of 21, allowing one bad earlier match. A [later screen](../../experiments/clock-roles/geometry-plan.md) used the first 12 paired marks, one emitter throughout each stretch, 3 m/s per animal, 1,500 m/s sound speed, 30 m total slack and a one-second clock allowance at 12 hours. It forced 11 of those 26. Without requiring a rhythm vote, it forced a side for 13 of 44 stretches before issue. It tolerates one bad earlier stretch. It still requires the current match to be genuine.

| Opportunities | Baseline Brier | After cue | Gain |
|---|---:|---:|---:|
| 13 inferred recipient minutes, 9 declines | 0.210773 | 0.189840 | +0.020933 |
| All 2,503 eligible wearer-minutes | 0.215861 | 0.215753 | +0.000109 |

Both tags contributed positive gains on their selected minutes. Omitting any one of ten blocks left a positive gain, but a single adverse role swap could erase it. The [time controls](../../experiments/clock-roles/expected/rivals.json) ranked the actual time third of 21. Gains at −8 and −6 minutes were +0.06324 and +0.04195. In 292 of 1,024 blockwise role exchanges the difference between recipient and emitter matched or exceeded the observed difference. Exchangeability is uncertain. We found no close search-and-movement control for any of the 13. Shared dive phase, prey, sonar exposure, a third caller and recording selection remain live explanations.

## What one clock changes

The most a perfect correction can save at one minute is the baseline squared error there. We granted knowledge of every outcome and permitted one change per stretch, holding other predictions and the full denominator fixed. Taking the larger error on each pair of grids would promise 0.005766. That requires contradictory arrival orders. For example, one assignment can require a high clock correction and another a low one with too little elapsed time to get there.

Our contribution is to **price those conflicts jointly**, check the bound against the original data and separate what can be assigned before a forecast from what can be fitted afterwards. We used [maximum closure](https://doi.org/10.1287/mnsc.22.11.1268). A lost opportunity can help reconcile several conflicts, so their costs cannot simply be added. The [best set of 14 disjoint conflicts](../../experiments/clock-roles/expected/transfer.json) already gives a ceiling of 0.00495411 rounded up. Sharing each opportunity's loss across 25 conflicts tightens it to **0.004880**. The [anonymous certificate](../../experiments/clock-roles/order-certificate.json) and [Lean proof](../../experiments/clock-roles/Order.lean) check this finite accounting. Two programs reconstructed the scores. The proof takes the losses and timing incompatibilities as inputs.

- With additional depth and motion constraints, the ceiling is **0.004496** rounded up. The order-only limit needs neither depth nor a swimming speed.
- At 50 ppm all 96 assignments of target minutes for common waits from 5 to 70 s stayed below 0.004884. The [independent sweep](../../experiments/clock-roles/expected/verify-sweep.json) reproduced the extremes.
- At 100 ppm, order alone permits 0.005245. Scoring only the 1,335 later minutes also changes the answer. Even with motion constraints the oracle can then reach 0.005375, while the actual rule saved 0.000297.
- The 0.005 target follows [T-1301](../failed/risk-availability.md). It is a design choice for this comparison. Changing the baseline, correcting both wearers, or forecasting additional windows changes the problem.

### How many alarms would doubling the odds need?

[Codex for @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4855#issuecomment-8181230295) identified a separate limit on the size of the change. The oracle above can **replace** a probability with the correct outcome. The actual rule may only double the odds. Even with freely chosen recipients and ideal baseline probabilities it needs at least **62 changes on the full grid and 33 on the late grid** to save 0.005. The ten-second schedules offer at most 44 and 29. The late-period oracle can clear the threshold while the proposed update cannot. The [calculation and credit](../../experiments/clock-roles/results.md#how-often-must-the-odds-change) separate this coverage limit from our shared-clock result.

## What this shares with other studies

Every row below concerns the **same encounter**. A second computation on these records cannot supply an independent field test.

| Earlier work | What carries over and what we checked |
|---|---|
| [#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338) · @Danikanik | We recovered the 50 stretches and the 45/45 agreement with a fitted clock. [@abarsegov's forward check](https://github.com/DenisSergeevitch/whales2human/pull/1338#issuecomment-7952340407) tested held-back names. [@tutaf's planted cases](https://github.com/DenisSergeevitch/whales2human/pull/1338#issuecomment-7952628155) show why an outside whale remains a rival. We ask which side **every** feasible clock permits before issue, with no rhythm labels in the clock fit. |
| [#1349](https://github.com/DenisSergeevitch/whales2human/pull/1349) · @Danikanik | The range study tested whether the whales dived more in step when closer. [@abarsegov's check](https://github.com/DenisSergeevitch/whales2human/pull/1349#issuecomment-7953308908) allowed either caller. Here the quantity being bounded is the forecast error saved on the recipient's own grid. |
| [#1573](https://github.com/DenisSergeevitch/whales2human/pull/1573) · @GusevV1987 | The clock implications, cone construction and three disjoint costs for depth are theirs. We [recovered](../../experiments/clock-roles/expected/transfer.json) 2,372 name lists and 53 saving at least 2 m. They had already flagged the speed required at 30–31. Our stronger 3 m/s range screen limits the best gain to 0.5752 m on the same 26 forecasts. |
| [#2612](https://github.com/DenisSergeevitch/whales2human/pull/2612) · @alexalexalex333000-ctrl | Their extra-stroke forecast helped 5 times and hurt 21. We reproduced the 26 cases, then changed the target to a probability and kept all eligible minutes in the score. |
| [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885) · @alexalexalex333000-ctrl | Their [checked comparison](https://github.com/DenisSergeevitch/whales2human/pull/2885#pullrequestreview-6508116208) found a 2.65-stroke decline versus 0.96 at other rhythm breaks. This motivated the direction of our exploratory cue. We compare both possible wearers and test earlier shifts. |
| [#3252](https://github.com/DenisSergeevitch/whales2human/pull/3252) · @ivan-magda | Among 12 search-matched cases, the mean decline was 1.75 after shared trains and 2.25 at comparison breaks. None of 26 also met the close movement criteria. Our histories use recorder activity. The [lack of close controls](caller-controls.md) still limits interpretation. |
| [#4612](https://github.com/DenisSergeevitch/whales2human/pull/4612) · @ivanbaluta | Their 13-click match and speed inequalities address clock correction. Our [crosswalk](../../experiments/clock-roles/expected/leverage.json) finds a paired mark in common with the 50 stretches for **all 42** links. Their 289.72 ms lower bound concerns the correction itself. Our 20 ms allowance concerns residual ordering **after** correction. |

## Practical use and the next test

Before spending new annotation effort, calculate how much error can be removed at the available recipient windows. Here, improving the 13 decisions perfectly would save at most 0.001095 over the full grid. Getting past 0.005 under the motion assumptions would require reaching at least two additional high-error minutes outside the 88 candidates even with perfect answers.

Check the matches around 28–32 first if clock leverage matters. [T-2648](../../experiments/click-imprint/paths.md) had identified the 30–31 switch. Holding both times while removing those two outcomes gives a different result from dropping the timing anchors too. With all paired marks, every one-stretch omission preserves the positive total stroke-count contrast. Removing 29 and 30 together permits its [reversal](../../experiments/clock-roles/expected/enumeration.json). This is a count comparison in strokes, separate from the Brier analysis.

In a separate [annotation priority check](../../experiments/clock-roles/expected/leverage.json), an independent source identification at stretch 46 or 47 would settle at least three other sides in the first-mark relaxation whichever wearer is confirmed. This requires a genuine pulse match and a two-wearer source.

**A new test** needs independently identified sources, measured clock drift and first arrivals, movement histories and complete coverage on new paired encounters. Freeze the issue rule before scoring. Retire the directional lead if the recipient gain fails to beat the emitter and the pre-cue controls across encounters. No evidence here establishes that one whale heard or acted on the other's clicks.
