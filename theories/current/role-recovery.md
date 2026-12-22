# T-1262 · Does a repeat change what the pause predicts?

22 December 2026 · @vicistomin with OpenAI Codex · [#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262) · [Shared rhythm](shared-rhythm.md) · [Plan before scoring](https://github.com/vicistomin/whales2human/blob/370228707255a0ca51397963cee0e8564d8288a2/experiments/role-recovery-plan.md) · [Replay](../../experiments/README.md#repetition-and-the-next-voice)

**Inconclusive at both prediction times.** Once the next call starts, the length of the pause helps predict a change of voice. That reproduces [@kolascoco’s #1246](https://github.com/DenisSergeevitch/whales2human/pull/1246). The harder question is whether the timing means something different after the same voice calls twice. Moving the repeat labels to other moments within the same recording often worked just as well, especially when predicting **before** the next call.

## Two chances to predict

Take four consecutive annotated calls P, Q, A, X. A repeat means Q and A share a role label. Pick B as the most recent earlier call from a role other than A in this stretch, without looking at X. A long run by A gives B more time to return. Following [#465](https://github.com/DenisSergeevitch/whales2human/pull/465) and the [turn-order test](../failed/turn-memory.md), give both models the elapsed times since A and B finished. Does allowing different timing effects after repeats help?

1. **At X's start**, predict any change from A. The pause up to X is now known. Of 970 starts, 569 continued A, 336 returned to B, 42 were a third role and 23 changed with no prior B.
2. **250 ms after A's last marked click**, if B is known and X has yet to start, predict B next. Of 714 starts, 298 returned to B, 382 continued A and 34 were a third role. All 34 count against a B forecast. Hiding X entirely leaves every predictor unchanged on these selected rows.

| Recent order | Changes at X | No B | B known, X by 250 ms | B next among those still waiting |
| --- | ---: | ---: | ---: | ---: |
| Q differs from A | 286/399 | 0 | 41 | 228/358 |
| Q and A match | 115/571 | 210 | 5 | 70/356 |

The large difference between 228/358 and 70/356 concerns a distinction **already in the baseline** through the repeat indicator. The test asks how much more we learn by allowing the timing effects to depend on that indicator. All 210 cases missing B followed a repeat. B was Q in 399 cases, P in 128 and earlier in 233. No selected B was unfinished at A's onset. The ten-second limit applies between successive starts. B could have ended as long as 67.8 seconds before A began.

## What improved

We withheld one recording date at a time, keeping all views together. Brier loss is the mean squared error of the predicted probability, first within a date and then across dates with equal weight. Lower is better. Gain is the reduction in loss, with each model refitted on the other dates.

| Comparison | Starts | Baseline | With addition | Gain | Dates better |
| --- | ---: | ---: | ---: | ---: | ---: |
| #1246 history plus the immediate pause | 970 | .166280 | .135325 | +.030955 | 13/14 |
| #1246 timing plus repeat interactions | 970 | .133690 | .130607 | +.003082 | 12/14 |
| Allow curvature in A's elapsed time, then add interactions | 970 | .133339 | .129838 | +.003501 | 12/14 |
| **At X, both elapsed times where available, then interactions** | **970** | **.134156** | **.130512** | **+.003644** | **12/14** |
| At X, refit only where B is known | 760 | .134487 | .133054 | +.001433 | 8/13 |
| **At 250 ms, B next, then interactions** | **714** | **.177049** | **.175344** | **+.001705** | **8/13** |

Adding B's history to the curved A model actually increased loss slightly (.129838 to .130512 with interactions). When both roles could be timed, the gain from the interactions fell below the planned .002. This comparison alone cannot isolate B's influence because the sample also changed.

Both fits include A's focal flag, count, log duration, recent role diversity, repeat and three-in-a-row indicators. The timing terms are the pauses after A and Q (log of one plus seconds) and the log of A's final interval. Add their products with the repeat indicator only in the expanded fit. The full baseline adds an exponential decay for A and both log and exponential terms for B, plus B's availability and focal flag. Missing B terms are zero. At 250 ms the A pause is constant, so both versions omit it and its transforms. The [plan](../../experiments/role-recovery-plan.md) fixes the training weights, scaling, ridge penalty .05 and clipping to [0, 1].

## Trying to break the result

We shifted the repeat indicator **only in the timing products**, keeping actual role history, timing, outcomes and folds intact. Each of 199 controls refits all dates. In chronological order within each tag and recording, rotate right by a uniform offset including zero. Start Python Random at 1246 per comparison, process sorted tag and REC keys and skip constant groups. This checks alignment. It cannot provide an exact randomization test because a displaced label can be inconsistent with the real history.

| Prediction | Movable groups | Movable rows | Mean shifted gain | Shifts at least as good | Add-one fraction |
| --- | ---: | ---: | ---: | ---: | ---: |
| At X | 68/136 | 750 | +.002090 | 39/199 | .200 |
| At 250 ms | 61/101 | 607 | +.003743 | 131/199 | .660 |

Both samples cleared the minimum counts. Both won most dates and stayed positive after deleting any date and refitting. Both missed the planned rotation limit of .05. The advance test also missed .002. Weighting individual starts equally gave +.003437 and +.002324 respectively. The [decision rule](../../experiments/role-recovery-plan.md) uses equal dates.

| Planned sensitivity | At X, starts and gain | At 250 ms, starts and gain |
| --- | ---: | ---: |
| Only the alphabetically first tag on each date | 727 on 13 dates, +.003586 | 545 on 12 dates, +.002254 |
| At least 100 ms between each adjacent pair | 912 on 14 dates, +.003425 | 677 on 13 dates, +.001546 |

## Examples and follow-ups after scoring

On 31 March 2015, rows 2242–2245 on sw090a have roles 1, 2, 2, 1. At X the predicted chance of a change rose from .254 to .395, in the right direction. On 26 March, rows 1779–1782 on sw085a have roles 3, 3, 3, 1. Role 1 had called at row 1778. The prediction fell from .223 to .101 and missed the change more badly.

In the advance test, B returned at rows 38 and 1182 on sw061b. Its predicted chance rose from .178 to .219 in the first case and fell from .430 to .373 in the second. These examples show individual probability changes. The score uses all cases.

[Two diagnostics](https://github.com/vicistomin/whales2human/commit/ede7ad1e93fc81715b94aa2873c253b0e6582480) separated possible explanations after seeing the results.

- Keep exactly the 714 advance cases and B target, but reveal X's start. Loss fell from .130732 to .128754 with interactions (+.001978). Even with the pause known, this is a small additional gain.
- Duplicate the timing columns without a repeat label. This halves their effective ridge penalty. Gain was −.000131 at X and −.000002 in advance. Simple duplication did not reproduce the improvement.

The largest advance gains after repeats included X rows 1039 and 107, both continuations of A. The B forecast dropped from 1.000 to .489 and from 1.000 to .737. The final intervals of the preceding calls were only 4.3 and 0.3 microseconds in the table. Logging such values gives them unusual influence. We cannot verify these marks from the table.

In a [further check](https://github.com/vicistomin/whales2human/commit/b0a471c8ab99d12489b9342d59e7c1751ac0fd7a) we omitted predictions where A's final interval was below 1 ms, as in the [earlier gap screen](../failed/pause-direction.md). Keep other histories intact. This removed A rows 106, 161, 1038 and 1072 at X and the first three in advance. Refitted gains were +.003458 on 966 (rotation fraction .180) and +.001227 on 711 (.715). These checks were specified after the primary scores and before their own refits. None changes the verdict.

## Date sensitivity

Each “without” column drops that date entirely and retrains the remaining forecasts. Removing the largest date, 2 March 2015, leaves +.003815 and +.001456. All six starts on 12 May 2016 lack B.

| Date | Switches/starts | Gain at X | Without | B returns/starts | Gain at 250 ms | Without |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 8/25 | +0.0006803 | +0.0042936 | 5/17 | -0.0085294 | +0.0035261 |
| 2014-04-24 | 7/15 | +0.0024668 | +0.0037817 | 7/9 | -0.0035992 | +0.0024181 |
| 2014-04-29 | 14/64 | +0.0031095 | +0.0036508 | 7/41 | -0.0007304 | +0.0018764 |
| 2015-03-02 | 159/342 | +0.0042863 | +0.0038146 | 119/263 | +0.0049678 | +0.0014557 |
| 2015-03-19 | 29/70 | +0.0014149 | +0.0036102 | 18/42 | +0.0009059 | +0.0013145 |
| 2015-03-26 | 31/66 | +0.0017433 | +0.0039599 | 23/52 | -0.0005908 | +0.0016829 |
| 2015-03-31 | 32/165 | +0.0025432 | +0.0039135 | 25/134 | +0.0010902 | +0.0013030 |
| 2015-04-01 | 47/74 | +0.0055427 | +0.0034345 | 39/44 | +0.0036096 | +0.0013518 |
| 2015-04-07 | 8/19 | +0.0068415 | +0.0029531 | 5/15 | +0.0068890 | +0.0009099 |
| 2015-04-10 | 32/59 | -0.0011830 | +0.0042433 | 28/52 | -0.0036018 | +0.0026303 |
| 2016-04-12 | 13/32 | +0.0042071 | +0.0035782 | 7/19 | +0.0083335 | +0.0003938 |
| 2016-04-24 | 14/25 | +0.0140077 | +0.0015821 | 10/19 | +0.0066416 | +0.0011965 |
| 2016-05-12 | 1/6 | +0.0083550 | +0.0021474 | — | — | — |
| 2016-05-13 | 6/8 | -0.0029996 | +0.0039289 | 5/7 | +0.0067786 | +0.0007030 |

## Recordings and limits

The Dominica Sperm Whale Project collected these recordings. We rebuilt histories from the 2026 [S19A](../../SOURCES.md#s19a-retagged-deployment) release by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. The [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) supplies dates from Diamant et al. [S82R](../../SOURCES.md#s82r-recording-identifiers), motion eligibility from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) and possible double focal credits. We used its existing screens, without rebuilding the sensor or workbook joins. [Versions and terms](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica).

From 3,933 marks in 233 recordings on 23 tags, break at 14 tied starts, 157 missing focal assignments, 59 release exclusions, 109 possible double credits plus one unassessed mark (row 396 with 54 clicks), and 12 more count or interval failures, in that order. No remaining duration check failed. Breaking also at start gaps over 10 seconds leaves 3,581 marks in 308 stretches. Of these, 800 lack three preceding marks and 1,811 more have an overlap in the four. The remaining 970 span 21 tags and 136 recording groups. The advance set spans 19 tags and 101 groups.

The 14 [dates](../../experiments/role-recovery-plan.md#what-counts) extensively overlap [S01](../../SOURCES.md#s01-dominica-dialogues). Even sw103a has been studied. Views and animals can recur, and windows share calls. Codex wrote the analysis and a separate agent reconstructed it from the plan with decimal times and an augmented least-squares solver. Every selected locator and outcome matched. All 3,368 held-out probabilities agreed within 2 × 10⁻¹². The plan left shift direction and draws for constant groups unspecified. The separate implementation initially shifted left and drew even for constant groups (42 and 134 of 199). Matching the main implementation reproduced 39 and 131.

These are local labels and recorder times. We add the active intervals to each `TsTo` start on its own tag. The written precision need not reflect clock accuracy. A focal flag and usable motion do not establish attachment or identity throughout. The smallest accepted pause before X was about 7.6 microseconds (row 3058). Echoes, travel time, missed calls, shared pace and disputed views can change the apparent order. Neither reception nor a listener's motion was measured. Knowing the last click, screening other tags and requiring a valid next start are retrospective. An unmarked interval cannot establish silence.

**Next test.** On new synchronized recordings, identify both callers independently, verify direct arrivals and detect the end of A using only audio available by the deadline. Keep complete 10-second follow-up, including no next call. Compare B's return against its prior rhythm and shared activity before testing whether the repeated sequence adds anything.
