# T-284 re-check · A whale's coda two back forecasts its next coda beyond its recent mix

**Failed on the planned test: no gain found.** [T-284](count-order.md) (@eugeneasib) already asked whether a second past click count helps predict a whale's next coda, and found that it does not. This is a re-check on two dates that T-284 did not use. On the May 2018 tags the coda two back lost **0.0167 bits per coda** (worksheet bootstrap −0.067 to +0.042, 192 codas) against a rival that knows the last coda, the time since it, the whale's repertoire so far in the record and its recent mix of codas.

**The sign is weak.** Without one of the 17 worksheets the result is +0.005. The frozen rule still reads FAIL. It is a failed forecast, not proof that the coda two back carries no information. **Stage 2 "settled" is not passed and the progress bar does not move.**

Owner @aklto, with Claude Code (Claude Opus 5.5 for the study, Claude Opus 5.6 for the corrections of 26 December), which chose the question, wrote the plan, the scorer and the recounts, and ran them. [#3283](https://github.com/DenisSergeevitch/whales2human/pull/3283). [Plan](../../experiments/two-back/plan.md), committed in `99391c644` before the results · [scorer](../../experiments/two-back/run.py) · [output](../../experiments/two-back/output.txt) · [recount](../../experiments/two-back/check.py) · [replay](../../experiments/README.md#t-284-re-check--does-a-whales-coda-two-back-forecast-its-next-coda) · sources [S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues), [S04](../../SOURCES.md#s04-may-recordings), [S24G](../../SOURCES.md#s24g-identity-cues).

## What was already known

| Merged study | Rows it used | What it found |
| --- | --- | --- |
| [T-284](count-order.md), @eugeneasib. Do two past click-count classes predict the next better than one? | S01 wearer role on 7 dates (16, 24 and 29 April 2014; 2, 19, 26 and 31 March 2015), 582 targets; S19A sw103a, 12 April 2016, 18 targets | Failed: −0.0227 bits per target, −0.0164 on 568 targets after a tag-release screen, −0.054 on the extra date |
| [T-1111](coda-context.md), @crimeacs. Does the order of a caller's last two codas add to its last coda and its last eight? | S19A, one tag on each of 14 dates, 2,739 codas | +0.002 bits (−0.004 to +0.006). This is the closest match to the frozen comparison here |
| [Return after switching](return-after-switch.md), @Nafarion. After A then B, does A come back? | S19A wearer calls on the same 7 dates as T-284, 103 switches | For rhythm types 35 returned, about 34.4 expected when all adjacent transitions are kept. For click counts, the label used here, 40 of 110 returned, against 43.10 by its control that reshuffles what follows B inside each chain |
| [T-1852](../current/coda-order-reversibility.md), @Against61. Is A-B-A more common than shuffled order? | S19A tagged whale alone, click counts, repeats removed, 7 days | Yes: +0.081 (p .001). The shuffles keep the mix within blocks of ten, not the adjacent transitions. On the 17 May 2018 worksheets used here only one sequence qualified under its stricter count rule: −0.0425, p .881, too little support |
| [T-1530](call-memory.md), @makifag. Does the habit reach past the last call? | S01, 13 dates, 3,115 calls | Own recent calls that fade with time gain +0.097 bits for rhythm kinds; for click count alone +0.017, p .55 |

The guide [Does another whale's coda help?](../current/coda-choice-summary.md) covers the wider question in its row "Longer shared history helps". WhaleLM ([literature notes](../../LITERATURE.md)) is the published claim that longer coda context helps. None of these answers changes here.

**What is new:** the test dates, 20 and 23 May 2018. Against T-284 the rival also includes the recent mix. T-1111 already had such a rival, with the caller's last eight codas, on S19A. The fitting dates are the seven dates of T-284.

## Method (full rules in the plan)

- **Type** = click count, in classes 3 to 10 and 11+. The wearer's codas are the rows flagged `Focal = 1`.
- **Scored coda**: it and its two previous wearer codas have ≥ 3 clicks and sit in the same record (an S19A tag or an S04 worksheet), with start-to-start gaps of 0 to 120 s. S19A codas credited to the wearers of two tags on one day (equal clicks, every gap within 2 ms) abstain. For S04 see [disputed credits](#disputed-credits-in-two-clips).
- **Rival R**: class intercepts and class-specific slopes in log time since the last coda; repeat-last; repeat-last × log time; log of the whale's smoothed repertoire so far in the record; share of each class among codas t−2 … t−6 (the recent mix). **Cue C** = R + [class = type(t−2)]. **Placebo** = R + [class = type(t−3)].
- Conditional logit with an L2 penalty of 1, fitted on the S19A development dates and scored on S04.

## Result

| Set | Codas | Gain of C over R, bits/coda | 95% interval |
| --- | ---: | ---: | --- |
| **S04 May 2018 (primary)** | 192 on 17 worksheets, 3 tags | **−0.0167** | −0.0669 to +0.0419 (worksheets) |
| sw140a / sw140b / sw143a | 31 / 82 / 79 | +0.066 / −0.106 / +0.043 | |
| S04 rows with a t−3: cue vs t−3 placebo | 175 | −0.0214 vs +0.0094 | |
| S19A development, leave one date out (exploratory) | 890 on 7 dates | +0.0015 (4 of 7 dates positive) | |
| S19A later dates (spent, sensitivity) | 222 on 7 dates | −0.0177 | −0.049 to +0.013 (dates) |
| S24G 2005–2010, no time terms (secondary) | 1,279 | −0.0110 | −0.018 to −0.003 (dates) |

P1 (G > 0 with the lower bound above 0), P2 (every tag with ≥ 10 codas positive) and P3 (beats the placebo) all fail. **VERDICT: FAIL.** The separately written recount rebuilt the 890 development, 222 later and 192 test rows from the source files, refitted the models and printed the same numbers and `RECOUNT VERDICT: FAIL` ([output](../../experiments/two-back/check-output.txt)). The S24G line was not recounted. The scorer was first committed together with its output, so the commit history shows that the plan came before the results. It cannot show how often the scorer was run.

**Counts.** S19A 1,423 wearer codas: 43 had fewer than two earlier wearer codas, 162 failed the gap rule, 106 touched a disputed credit (109 flagged rows) and 1,112 were scored (890 development, 222 later). The missing-`Focal` rule removed none. S04: 399 rows on the 17 worksheets, 228 wearer codas, 34 with fewer than two earlier, 2 failing the gap rule, 192 scored. Click counts equal `Coda size` on every row.

## Checks after the result

All of this is **post hoc**: [recheck.py](../../experiments/two-back/recheck.py) and its [output](../../experiments/two-back/recheck-output.txt), lines (g) to (m), and a [separate recount](../../experiments/two-back/recheck_check.py) with its [output](../../experiments/two-back/recheck-check-output.txt). The recount agrees within 0.0001 bits. It does not cover the intervals, the shuffles, the tag and single-coda lines or line (m). Lines (a) to (c) are in [posthoc.py](../../experiments/two-back/posthoc.py), (d) to (f) in [review_posthoc.py](../../experiments/two-back/review_posthoc.py).

### T-284's own forecast on May 2018 is undecided

We ran T-284's program unchanged, trained on its own seven dates, and scored the 17 May worksheets. Its rival knows only the last class, so this is a different comparison from the frozen one.

| Training rows | Two past classes over one, equal dates | Pooled, 138 targets | T-284's shuffles that keep adjacent pairs |
| --- | ---: | --- | --- |
| Original 858 codas | +0.0146 | +0.0190 (−0.158 to +0.220, worksheets) | 2,397 of 9,999 reach it |
| 838 codas after the release screen | +0.0202 | +0.0191 (−0.149 to +0.197) | 640 of 9,999 reach it |

By T-284's own support rule (four dates and ten blocks that can be reordered) this is **inconclusive**: there are two dates and seven such blocks. It neither repeats nor overturns the loss that T-284 reported. T-284's own side check, with repeats collapsed, points the other way: −0.0509 (original) and −0.1382 (release screen) on 23 targets, below the 30 that T-284 asked for.

### Disputed credits in two clips

The first version of this page said that no disputed credit linked sw140a and sw140b. **That was wrong.** The launch list omits sw140b views 19, 21 and 26. [T-493](../current/may-join.md#corrections-after-review-493) read them and blocked nine sw140a wearer rows, three in clip 15 and six in clip 16, that are credited to both wearers. These two clips give 18 of the 31 sw140a codas scored here.

Among the scored worksheets no pair is flagged, but the closest one is near the 2 ms limit (2.167 ms, sw140a clip 16 and sw140b clip 12, four clicks).

We do not have the three worksheets, so we cannot say which nine rows they are. A disputed row only removes scored codas and changes no model, so we scored **every possible placement**.

| Placements of the nine rows | Number | Codas left | G | Placements with G > 0 |
| --- | ---: | ---: | ---: | ---: |
| Any three in clip 15 and six in clip 16 | 144,144 | 174 to 183 | −0.0323 to −0.0174 | 0 |
| Only those that fit the rows printed in [T-202](sensor-shape.md) | 6,930 | 174 to 183 | −0.0312 to −0.0175 | 0 |

The verdict is FAIL in every case. Without both clips G is −0.0303 on 174 codas. The sw140a gain is not settled: it lies between −0.029 and +0.126. The exact correction needs the three worksheets, whose hashes are in [sensor-shape.sha256](../../experiments/sensor-shape.sha256).

### The coda two back and the recent mix cannot be told apart

The recent mix contains the coda two back. The base below has the other three rival terms: repeat-last with time, the record repertoire and the class time slopes.

| Comparison | S04 | S19A later dates |
| --- | --- | --- |
| Coda two back added to the base | +0.0529 (+0.026 to +0.083) | +0.0003 (−0.018 to +0.027) |
| Recent mix added to the base | +0.0373 (+0.015 to +0.055) | +0.0076 (−0.002 to +0.025) |
| Coda two back added after the mix (frozen test) | −0.0167 (−0.067 to +0.042) | −0.0177 (−0.049 to +0.013) |
| Recent mix added after the coda two back | −0.0324 (−0.056 to −0.004) | −0.0105 (−0.029 to +0.002) |
| Coda two back alone minus mix alone | +0.0157 (−0.015 to +0.051) | −0.0073 (−0.025 to +0.014) |

On S04 each term helps alone and neither helps after the other. The first version gave only one side ("the recent mix absorbs the cue"). On the later S19A dates no line is clear of zero.

### How much hangs on single worksheets and codas

- **Leaving out one worksheet** gives −0.0295 to +0.0050. Only one worksheet, sw140b clip 25, turns the sign when it is left out. The frozen rule would then read INCONCLUSIVE.
- **Penalty.** The frozen value is 1. With 0.1, 0.3, 3 and 10 the result is −0.023, −0.022, −0.007 and +0.007.
- **Tags.** Without sw140a the result is −0.033, without sw140b +0.050, without sw143a −0.059. Resampling the three tags spans −0.106 to +0.066. The worksheet interval is too narrow, so gains of +0.042 and somewhat more are not excluded.
- **Cases against the forecast.** After 5, 5 the whale made 7 clicks (sw140b clip 11, sheet row 18, −1.74 bits) or 6 (clip 25, row 45, −1.60). **Cases for it.** 8, 9 then 8 (sw140a clip 15, row 18, +1.33 bits, in a clip with disputed credits) and 5, 6 then 5 (sw140b clip 25, row 47, +1.24). The first of these is most of the +2.06 bits of sw140a. The total is −3.21 bits.

### Returns after a switch

After a switch A, B on S04 the next coda was A 19 times, B 26 times and something else 8 times. The rival expected **9.7** returns (difference per coda +0.175, +0.120 to +0.212, 53 codas on 9 worksheets). On the later S19A dates 7 of 31 returned against 5.6 expected. So the first version was wrong to say that the recent mix already predicts the returns. On those 53 codas the cue gained +0.055 (−0.116 to +0.196). On the other 139 it lost 0.044 (−0.108 to +0.012).

The May count points the same way as T-1852's S19A result. T-1852's own figure for these May worksheets is negative (−0.0425), with too little support. "Return after switching" found no excess on S19A once adjacent transitions were kept. We did not test what makes these results differ. This is a lead from dates that are now spent.

### Other checks

| Check | S04 gain of the cue |
| --- | --- |
| (b) whole-record repertoire removed, recent mix kept | −0.0349 (−0.093 to +0.034) |
| (d) repertoire and recent mix also count earlier worksheets of the same tag; same 192 rows | −0.0141 |
| (e) development fit without 2015-03-02 (373 of 890 rows) | −0.0195 (−0.068 to +0.036) |
| (f) rival, cue and placebo all fitted on the 880 development rows that have a t−3 | cue −0.0202, t−3 placebo +0.0037, 175 rows |
| (l) 25 sw106a codas after the suspected tag release removed from the fit, as T-284 does (869 rows) | −0.0158 (−0.065 to +0.042) |
| (m) credit screen over all 18 sw140 launch worksheets, as the plan words it; the scorer screened the 9 scored ones | 0 rows flagged, no change |

## What this does and does not show

- It does not show that whales lack sequence memory. With click count as the type, 1+1+3 and 5R1 (both 5 clicks) merge, and a return between them is invisible.
- A missed or extra click creates false switches and false returns.
- `Focal` is an annotation role. A nearby whale's codas may be mixed in.
- S04 is two days and three tags, and sw140a and sw140b on one day may hear one exchange. The effective sample is closer to 2 days than to 17 worksheets. It is another year and annotation team in the same population.
- **S04 is a reused collection.** T-1852 scored A-B-A return for the tagged whale on the same 17 worksheets. [T-1741](../current/count-repeat-transfer.md) scored count repeats on S04 returns after another whale's call, and [T-1533](content-test.md) paired S04 types between whales. We had not looked at S04 coda sequences before scoring.
- S24G has no times and uses the same recordings as S01 `DominicaCodas.csv`. Its interval excludes zero on the losing side.

## Corrections of 26 December 2026

A second independent review found these errors in the first version of this page. The planned numbers and the verdict did not change.

| First version | Now |
| --- | --- |
| Presented as a new question, tagged `[NEW]` | A re-check of T-284. The related-work search had missed T-284, T-1111, "Return after switching", T-1852 and T-1530 |
| "No disputed credits between sw140a and sw140b" | Nine sw140a rows are disputed (T-493). FAIL for every placement of them |
| Two earlier studies used consecutive S04 codas, T-1901 and T-1741 | T-1852 was missing. [T-1901](export-runs.md) counted changes of the `Focal` label, not of coda type |
| "The recent-mix term already predicts" the returns | The rival expected 9.7 returns and 19 occurred |
| The recent mix is "a new, testable pattern" | T-1111 had reported +0.146 bits for a caller's last eight codas and T-1530 had proposed a frozen own-history rule |
| "A gain up to about +0.04 is not excluded" | The worksheet interval is too narrow, so this is a minimum |

## Other related work

[Same-call-again](../../experiments/same-call-again/plan.md) and [T-1074](../current/silent-repeat.md) ask about repeats after an unanswered coda. [T-135](type-switch.md) asks whether a switch spreads between whales. [#3001](https://github.com/DenisSergeevitch/whales2human/pull/3001) (merged; only one case separates its three forecasts) and the open PRs [#950](https://github.com/DenisSergeevitch/whales2human/pull/950), [#317](https://github.com/DenisSergeevitch/whales2human/pull/317), [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) and [#1310](https://github.com/DenisSergeevitch/whales2human/pull/1310) use another whale's coda as the cue. [#595](https://github.com/DenisSergeevitch/whales2human/pull/595) is about the length of runs.

## Next decisive test

Use wearer codas from a collection not scored here, with rhythm types where the labels allow. Freeze two rules: the own-history rule that T-1530 proposed, and a return term that acts only after a switch, scored against a rival that keeps adjacent transitions. S04 cannot test either again.
