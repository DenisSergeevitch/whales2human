# T-1943 · Only five comparisons failed the pitch screen solely after the decision

2026-12-24 · @SeiOkami with OpenAI Codex · [#2484](https://github.com/DenisSergeevitch/whales2human/pull/2484) · [plan](https://github.com/SeiOkami/whales2human/blob/7ac48c820707d80b722e55efd16d1c6f677a1f48/experiments/unanswered-pitch-screen/plan.md) · exploratory reuse

**The four paired deployment dates could not establish whether the future pitch screen biased the turn comparison.** Five of 65 opportunities passed both tags' prior pitch checks and failed a future check on the measured wearer. One of 30 lacked a prompt listed answer, compared with four of 35 with one. The planned support floor was ten such failures across three dates. There were five across two dates, with four in one episode. A post-review diagnostic found that the motion-adjustment model made physically impossible predictions on those four turns. The original [T-1943](unanswered-turn.md) verdict remains inconclusive.

## Which opportunities did the screen remove?

T-1943 required usable compass heading in both the prior and outcome intervals. At steep pitch a compass turn can exaggerate a change in where the whale points. The retrospective gate also drops a whale that pitches steeply after the decision. If an ongoing climb or dive both changes the answer rate and produces that steep angle, the retained heading comparisons can represent a different set of opportunities.

The original funnel replay yielded 497 locally wearer-credited codas. It removed 102 also credited to the other wearer, 70 lacking another listed voice in the prior minute, 113 without sensor or annotated-span support and 63 below the 5 m depth gate. Of the 149 remaining opportunities, its combined pitch check rejected 75 and retained 74. The frozen audit's sensor guard then removed 20 windows that touched the 119b pressure fault, including four with 119b as the co-tag. Among the 129 audited windows, 64 failed a prior pitch check, five failed a future check alone and 60 passed all four. The future-only failures were three end-window failures, one start-window failure and one at both ends.

The decision is 3 s after the last click of the locally wearer-credited initial coda. A prompt listed answer means a nonfocal start on the wearer's own tag after its first click and by that decision. The co-tag supplies movement history and screens competing wearer credits. Individual callers, direct reception and intended recipients remain unresolved. The records contain no continuous audio or independent check of unlisted answers.

| Deployment date | Listed answer, future-only / eligible | No listed answer, future-only / eligible | Difference in failure rate within episodes | Change in residual contrast (model output) |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 0/1 | 0/1 | 0 points | 0.00° |
| 2015-03-19 | 0/14 | 1/10 | +25 points | +19.41° |
| 2015-03-31 | 4/20 | 0/19 | −16 points | −21.94° |
| 2015-04-01 | 0/0 | 0/0 | unavailable | unavailable |
| **Pooled counts and equal-date contrasts** | **4/35** | **1/30** | **+3 points** | **−0.84°** |

The opportunity counts are pooled. The contrasts first compare the two labels within each episode, then weight episodes equally within dates and dates equally. That weighting explains why the pooled counts and the averaged failure rate go in different directions. For the angular contrast, each included episode has both labels with and without the pitch screen. The full eligible panel has eight episodes. Movement is the 30 s change in the 3D forward direction, so the outcome definition stays fixed when the five windows return. The motion control uses both wearers' prior turning, pitch, depth and depth and pitch trends, with each date predicted from the other dates.

## What changed when the rows returned?

The unadjusted 3D turn contrast moved from −0.22° with the screen to +6.51° without it, a change of **+6.73°**. Only two episodes changed, by +35.87° on 19 March and +11.28° on 31 March. This descriptive change has too little support to establish selection by the screen. The change in absolute pitch contrast was +8.58° and the change in absolute pressure displacement contrast was +0.30 m. The future-failure contrast had an interval of −10.67 to +16.67 percentage points and date deletion of −8 to +12.5 points.

**Post-review extrapolation diagnostic.** The frozen ridge outputs were +6.24° with the screen and +5.40° without it, a residual contrast change of −0.84°. The four restored 31 March cases had predicted turns of 790°, 719°, 651° and 619°. The outcome angle is bounded by 180° and their observed turns were 15° to 52°. The co-tag depth at decision was 67–101 m on those cases, compared with 0–8 m in the training dates. The 31 March test fold had MSE 80,559 deg² against 120 deg² for always predicting the training mean. The restored episode's residual contrast changed by −109.69°, making the equal-date change negative. These three aggregate outputs cannot be interpreted as adjusted turns or evidence against a change. The conditional whole-episode interval (−15.47° to +12.94°) and date deletions (−10.97° to +9.71°) reuse the same extrapolated predictions. The [merged weighting audit #2083](https://github.com/DenisSergeevitch/whales2human/pull/2083) found that the original turn association also depended on one date. It used the parent roster and addressed episode weighting. See its [comparison and results](../../experiments/unanswered-turn/balance.md).

The ±0.5 s clock probes kept five future-only failures and negative residual changes. Locally re-estimated offsets gave four failures, a −5.3 percentage-point failure contrast and a +1.80° residual change. There were 29 opportunities without enough eligible local anchors. Omitting the pair containing 090b left one failure and a +8.08° residual change. Omitting the pair containing 119b left five failures and a −15.12° residual change. These are sensitivity outputs of the same adjustment method. The marked tag-placement split left just two nominal windows with neither tag flagged as moved, and neither failed the screen. A post hoc run retaining windows touching the 119b pressure fault found six future-only failures with a residual change of +9.05°. It still misses the frozen support floor. The primary result keeps the fault guard.

## Replay

Use Assayag, Gero, Paradise and Diamant's retagged [S19A](../../SOURCES.md#s19a-retagged-deployment) DSWP table and the eight matching [S06](../../SOURCES.md#s06-depth-and-posture) v2 records of Jacobs et al. S19A standalone table rights are unclear. S06 is CC BY 4.0. The [plan](../../experiments/unanswered-pitch-screen/plan.md) lists both controls and all pairs; the scripts verify the exact manifest hashes. Provide the source files in a directory external to the checkout as `$D/retag.csv` and `$D/S06/sw*prh10.mat`. Python 3 with NumPy and SciPy is sufficient. From the repository root run

```sh
python -I experiments/unanswered-pitch-screen/run.py --retag "$D/retag.csv" --s06 "$D/S06"
python -I experiments/unanswered-pitch-screen/check.py --retag "$D/retag.csv" --s06 "$D/S06"
python -I experiments/unanswered-pitch-screen/extrapolation.py --retag "$D/retag.csv" --s06 "$D/S06"
```

Expect nominal 65 eligible, five future-only, eight episodes, failure contrast `+0.030000` and frozen residual contrast change `-0.840897`. The checker independently rebuilds timing, the pitch flags and the 3D contrasts from the same source tables, solving the motion adjustment by augmented least squares. The post-review diagnostic uses the independent roster and reproduces the March 31 fold predictions, test error and restored episode contrast. Its first parser attempt read unrelated tags before filtering and encountered a coda longer than that row's available interval columns. Filtering to the frozen tags first corrected the exception. The primary scorer and reported scores were unchanged. The scorer's optional `--details` lists the five source locators for local inspection.

A useful follow-up needs several clearly observed turns that enter after passing the prior gates, on more than two dates, with known tag placement, synchronized annotated audio and both movement traces. The contrast here concerns which turns entered one analysis. No discovery or progress check changes.
