# Does a neighbouring click's phase forecast the next received click?

**T-3871 · Under-supported, operational prediction failed on the selected panel.** [PR #3871](https://github.com/DenisSergeevitch/whales2human/pull/3871) · @hey-dmitri with OpenAI Codex. [Frozen plan](../../experiments/s09-click-phase-forecast/plan.md) (22cedec293f22ddfce5bf3be7469afc52861104e) · [replay](../../experiments/s09-click-phase-forecast/README.md) · [scores](../../experiments/s09-click-phase-forecast/result.json) · [independent recount](../../experiments/s09-click-phase-forecast/recount.json).

## Question and competing explanation

If two sperm whales coordinate individual hunting clicks, the position in one train's rhythm may forecast the next arrival of the other train beyond both trains' own recent gaps. If local pacing, common conditions, receiver geometry or detection drive the pattern, the phase term need not improve a held-out night's forecast. This differs from the longer-window pace, silence and response tests [#3818](https://github.com/DenisSergeevitch/whales2human/pull/3818), [#3839](https://github.com/DenisSergeevitch/whales2human/pull/3839), [#3851](https://github.com/DenisSergeevitch/whales2human/pull/3851), [T-319](interference.md), [T-1755](../failed/one-sonar.md) and [T-2827](slow-click-beat.md). T-2686's direction and pulse-spacing checks help source separation; [T-3341](../failed/s09-iff-rival-size.md) reused the same nights for yielding and pace/level, not phase. No independent new encounter is claimed.

The forecast is made at the target's detected arrival on the group's second hydrophone; the neighbour's last arrival and gaps are read from the first hydrophone, strictly before that time. The baseline uses four preceding intervals of both trains; the phase model adds just two circular features. Ridge fitting, standardization and equal-night weighting take place on other nights; clipped next detected arrival gap is scored in ms. The outcome is a click-receiver timing proxy, not the whale's physical movement or response to a perceived call.

## Results

Positive gain means lower equal-night MAE than M0. The primary support floor was 100 pair-minutes, 8 nights and 200 anchors; gain required at least 5 ms AND 5%, a positive 95% night-bootstrap lower bound and improvement on at least 2/3 nights.

| Fixed test | Anchors / pair-minutes / nights | M0 MAE (ms) | M1 MAE (ms) | Gain (ms, night bootstrap 95% interval) | Gate |
| --- | ---: | ---: | ---: | --- | --- |
| Forward phase | 105 / 40 / 5 | 223.84 | 228.55 | −4.71 [−9.78, −0.80] | Support and improvement fail |
| Receiver swap | 102 / 39 / 5 | 231.51 | 262.30 | −30.79 [−52.72, −10.19] | Fails |
| Time reversal (diagnostic) | 113 / 37 / 6 | 181.92 | 175.60 | +6.32 [−15.97, +34.22] | Reversed gain exceeds forward; fails |
| Detector guard, 150 ms | 65 / 32 / 5 | 308.59 | 334.85 | −26.25 [−39.95, −11.91] | Fails |
| Within directed minute phase shuffle (199 refits) | 105 / 40 / 5 | same baseline | median gain −2.19 ms | 140/199 placebo gains >= observed; p=.705 | Fails |

Primary model worsens MAE by 2.10%. One of five nights improved. Dropping any single night does not turn the mean positive (largest single-night loss counterexample: Dec 8, −14.53 ms; most negative deletion mean −6.18 ms). Guard sensitivity is worse, not evidence that the actual effect is negative. Time reversal is not a forecast available in real time, and different anchor selection prevents a causal comparison. Shuffling shares phase within the directed minute; 59.05% of anchors belong to nonsingleton shuffle groups. The small number of nights makes the percentile intervals descriptive, not calibrated evidence of a biological null.

| Night (UTC convention of T-2686) | Anchors | M0 / M1 MAE ms | Gain ms |
| --- | ---: | --- | ---: |
| 2023-11-25 | 28 | 264.96 / 263.79 | +1.17 |
| 2023-12-06 | 36 | 201.41 / 204.06 | −2.65 |
| 2023-12-08 | 33 | 224.47 / 239.00 | −14.53 |
| 2023-12-10 | 2 | 280.94 / 282.85 | −1.91 |
| 2023-12-15 | 6 | 147.42 / 153.03 | −5.61 |

## Eligibility and limitations

S09 WhaleSonic, Rychen et al. (ETH Zurich), as derived by @gulldan in [T-2686](../../experiments/who-clicks/README.md). Same 38-night original test archive, not independent of past use. 14,632 voice rows and 15,700 decisive receiver rows. 8,242 same-site minutes with non-echo trains, 1,968 with exactly two. Then 419 meet voice quality, 137 voice/bearing separation, 95 multi-hydrophone split guard, and 84 have sufficient simultaneous decisive clicks on both receivers. Only 40 yield eligible forward anchors on five nights. The other 44 pair-minutes abstain for historical-gap, phase, or anchor requirements. Selected rows do not represent all hunting clicks. The full minute is used retrospectively for eligibility and train attribution, not as a feature. No new raw audio was analyzed. Timestamp precision and original detector/training overlap are inherited, not independently calibrated. Four common channels and the three-delay split guard limit mislabeled paths but cannot prove biological individual identity, direct paths or independent receiver measurements. A missing detection is not silence. The 2 s cap means detection gap, not an unobserved behavior. We do not know sound propagation time at the animals or either whale's hearing. No evidence that physical movement, communication or sonar jamming avoidance is absent.

The plan specified thresholds and minimum support, not a biological minimum detectable effect or a power calculation. No such claim is warranted. The primary misses all support/rule gates, and both an independent implementation and the falsifiers reproduce the adverse result. [Recount](../../experiments/s09-click-phase-forecast/recount.json) matches every anchor count and per-night loss, with maximum difference 4.32e-12 ms. The toy check's final test clip was shortened to one terminal anchor before data scoring; no data rule changed.

## Decision and next step

Do not re-tune phase windows on these selected decisive minutes. The operational predictor fails and its sample is too narrow to decide whether phase coordination exists. A decisive next test requires a collection with independently localized or simultaneously tagged sources, time-aligned receivers, and verified direct paths/detection continuity, selected without phase or future response; at least the registered 100 pair-minutes on 8 new independent nights, 200 anchors, and a pre-score night-clustered power calculation. Ideally separate cue emission, acoustic arrival at a receiver whale, and that animal's next emission. No discovery or progress-bar change.
