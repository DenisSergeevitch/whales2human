# T02 · Uneven openings and the next coda's click count

2026-12-22 · @SeiOkami with OpenAI Codex · [#1464](https://github.com/DenisSergeevitch/whales2human/pull/1464) · [Shared rhythm](../current/shared-rhythm.md) · [Frozen plan](../../experiments/irregular-count-repeat/plan.md)

**The cue did not improve this forecast.** Across seven reused dates, the average Brier loss rose from **0.374125 to 0.378872** on **38** marked exchanges. The plan required 60 exchanges and at least three dates with three examples of each outcome. Only one date met that balance criterion. This leaves the broader prediction inconclusive.

In [#52](regularity.md), the order-free variation in A's opening gaps did not improve the forecast of B's next opening unevenness on six reused Dominica dates. Here we ask whether A's unevenness helps predict a different outcome. Does B's next marked coda repeat its previous click count, given B's recent counts and timing? The cue gained nothing on these reused dates, and too few dates had enough of both outcomes to settle the question.

We assigned A and B in advance to local roles 2 and 1. When A's completed mark ended, more unequal spacing in A's first three gaps was expected to predict that the next B coda would change its click count. The comparison already knew B's two latest counts and timings, B's 60 s repeat history, A's count and opening pace, and recent marked activity. Both models used the same events and fit their coefficients on other dates. A purely historical probability (training-date prevalence) had lower error than either fit, at **0.298125**. Always forecasting a repeat scored **0.372024**.

| Date | Scored | Repeats | History and context | Plus unevenness |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 0 | .825393 | .823213 |
| 2014-04-24 | 2 | 2 | .041798 | .050746 |
| 2014-04-29 | 1 | 0 | .919599 | .924495 |
| 2015-03-02 | 16 | 9 | .291098 | .297648 |
| 2015-03-19 | 6 | 5 | .225977 | .231282 |
| 2015-03-26 | 6 | 6 | .197473 | .205489 |
| 2015-03-31 | 4 | 4 | .117534 | .119234 |
| **Equal dates** | **38** | **26** | **.374125** | **.378872** |

The slope was negative in four of seven folds and the extra cue improved one date. Resampling the seven fixed date differences gave a descriptive 95% gain interval of **[−.00718, −.00191]**. Small date groups, recurring animals and overlapping training folds limit that interval. Removing 2015-03-02 and refitting left a gain of **−.000578**. On the 35 movable exchanges, the real cue scored **.379935**, the previous issued cue **.380759**, and the following issued cue **.378864**. Fixing the original held-date forecasts and requiring 0.50 s between A's end and B's start gave .390187 versus .395454 (34 cases). Keeping only exchanges without an intervening mark gave .284329 versus .288528 (25 cases). For an example of a miss, the next marked count changed at S01 CSV line 3419 on 2014-04-29. Both models assigned over 95% probability to a repeat.

## What the recordings allow

From 1,033 A marks, 472 overlapped another mark, 247 lacked two recent B codas, 119 repeated an earlier issue for the same B history, 35 had too few clicks or incomplete timing, 27 fell at or after the suspected-release buffer, and one had an incomplete, active or disputed B history. The remaining 132 issued forecasts span 35 excerpts. Follow-up exclusions were 41 overlapping B codas, 23 late, 18 early, 11 with no B mark after the cutoff and one tied. The 38 scored cases span 24 excerpts. Dividing issued cues at their median unevenness gives 23/66 scored in the lower half and 15/66 in the upper half. This descriptive check was added after the primary result. Outcome availability can differ across cue values even when the issue rule uses only the earlier marks.

The already completed B0–B1 repeat had a mixed relationship with A's subsequent unevenness. On the two dates with both forward outcomes, repeat-minus-change mean unevenness was +.0074 and −.0673 for the forward outcome and +.0110 and −.1132 for the earlier outcome. These differences allow shared context, such as uneven annotation coverage and changing activity.

The analysis uses Sharma et al.'s [S01 dialogue annotations](../../SOURCES.md#s01-dominica-dialogues), curated with the Dominica Sperm Whale Project and Project CETI. All analysed dates have prior work on the same recordings, including [#1354](gap-reordering.md). Cross-view screening flags plausible competing credits. The tag clock preserves the marked sequence and supplies a minimum margin between marks. The table cannot independently resolve direct paths, echoes, actual hearing or movement before the cue. A new test needs synchronized paired tags, persistently adjudicated callers, documented coverage through B's next coda, enough count changes on several dates, and a predeclared comparison against B's own recent counts.

**25 of the 38 scored A codas have five clicks**. The model lacks coda type and rhythm class, so unevenness may partly identify A's type. This replay cannot separate that possibility from a predictive contribution of unevenness itself.

## Reproduce

Use the [pinned S01 input](../../SOURCES.md#s01-dominica-dialogues) and Python 3.11+ with NumPy. Set `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1` for replay.

```text
python -IB experiments/irregular-count-repeat/score.py PATH_TO_S01
python -IB experiments/irregular-count-repeat/check.py PATH_TO_S01
```

Pass `--details` with a private output path to save every forecast and exclusion. The checker reconstructs all 132 issues, locates all 38 outcomes and reproduces every primary held-date probability within 1e-9 with a separate fit. It also checks each issue with all later-starting marks masked. The plan was committed at `314051aca` and implementation at `cf55cd2d0`. The checker import was repaired for isolated Python mode at `26370f9ad`, with the selection and scoring unchanged.
