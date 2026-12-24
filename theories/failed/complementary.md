# T02 · Do the two rhythms fill each other's gaps?

@Nafarion with OpenAI Codex · [#1253](https://github.com/DenisSergeevitch/whales2human/pull/1253)
· [Shared rhythm](../current/shared-rhythm.md)
· [First plan](https://github.com/Nafarion/whales2human/blob/a66030921973c2a08354d2189b71dd9bb08e4303/experiments/complementary/plan.md)
· [Replay](../../experiments/README.md#complementary-rhythms)

**All three predictions failed on seven previously studied dates.**
The other role started in fewer gaps than after a time shift. Combining
the clicks made the spacing more uneven. The other role's recent pace
added little to a forecast of when a series would end in a pause.
These tests leave [paired changes](../../discoveries/paired-starts.md)
open. Two series could change together without alternating.

## What could look like cooperation?

Two busy sequences can often occupy each other's pauses by chance.
Tile each excerpt from its first start in 16 s blocks through the last
mark. In 127 of 710 full blocks at least two roles each started three or
more series. Those blocks gave 163 unordered pairs. Shift one train
around the block at all 128 offsets spaced 125 ms apart, including zero.
This keeps the train's internal circular spacings and density. A shift
can break shared bursts of activity and move clicks across an edge.
It does not simulate an independently behaving whale.

* **Filling a pause.** For each direction, use the interval from the
  last click of A to the next A start with both starts in the block.
  Six gaps fell short of half a second. B started strictly inside
  502 of 878 eligible directed gaps. Giving dates equal weight, that
  is 58.77% vs 67.07% shifted. The plan required an excess of 5 points.
* **A steadier combined beat.** Divide the population SD of interclick
  gaps by their mean, including the wrap. Lower means steadier. Mean
  CVs in label order were 1.568 and 1.746. Compare against the lower
  CV **in each pair**. Only 25/163 combined trains beat both. The
  combined CV was 1.814 vs 1.477 for the better single and 1.620
  shifted. We required a decrease of 0.05 against each.
* **An upcoming pause.** At A's third click, predict an end within
  500 ms followed by at least 500 ms to the next A start. Condition
  scoring on an unambiguous next A within eight seconds of issue.
  1,099/1,174 qualified as positive. Leaving each date out, mean
  squared probability error (Brier, lower is better) was 0.063859
  for training prevalence, 0.038476 for context, 0.038624 after adding
  B's last start interval and phase, and 0.038703 after cycling that
  interval within excerpt and ordered pair. The rotation changed
  957/1,174 intervals. We required a 0.005 improvement over context
  and wins over prevalence and rotation. For the 1,168 gaps of at
  least 500 ms, duration error was 0.7435 s with B vs 0.7429 s for
  context and 0.7998 s for the training median.

Context includes A's opening gaps, previous start interval, previous
count and span, recent activity and time since the latest other start.
B is that last other label. Its period uses two earlier starts.
Masking all future clicks and starts left every feature and abstention
at issue unchanged. Labels and boundaries are still retrospective.
A may already be ending. With 1,099 positives, predicting the common
outcome is easy. Only six scored gaps were shorter than 500 ms.
The forecast mainly distinguishes how long the current series lasts.
From 2,490 rows, seven lacked a third click, 333 failed the own-start
check, three lacked a usable prior series, 401 lacked a timely other,
272 lacked a second B start, 14 had ties, 285 lacked a timely return
and one had an ambiguous endpoint. Missing returns were unscored.

## Where the rules break

On [S01](../../SOURCES.md#s01-dominica-dialogues) sw061b001_124,
the gap between role 2 rows 10 and 11 had no role 1 start despite
98/128 shifts hitting. In that block the pool had CV 1.743 vs
1.366 for the smoother role. At role 2 row 22 the final two intervals
took 797 ms together. Context gave 0.979 probability to a rapid end
and pause. Adding role 1 rows 21 and 23 raised it to 0.986, farther
from the observed zero. CSV header counts as row 1.

Each row below is a date. Paired columns give observed / shifted
for gaps, pooled / better single / shifted for CV and context / plus B
for Brier. We average within dates first. Directed gaps and pairs
reuse blocks and can share series. They are not independent trials.

| S01 tag | Gaps | Filled % | Pairs | CV | Forecasts | Brier |
| --- | ---: | --- | ---: | --- | ---: | --- |
| 2014-04-16 106a | 16 | 75.0 / 73.2 | 3 | 2.366 / 1.859 / 2.203 | 38 | .05427 / .05408 |
| 2014-04-24 114b | 17 | 64.7 / 68.4 | 3 | 1.172 / 1.166 / 1.201 | 23 | .00200 / .00277 |
| 2014-04-29 119b | 12 | 58.3 / 69.2 | 2 | 1.801 / 1.439 / 1.551 | 15 | .00452 / .00412 |
| 2015-03-02 061b | 559 | 58.9 / 65.2 | 104 | 1.750 / 1.424 / 1.577 | 675 | .03149 / .03196 |
| 2015-03-19 078a | 77 | 48.1 / 58.8 | 14 | 1.852 / 1.545 / 1.646 | 83 | .11831 / .11813 |
| 2015-03-26 085a | 133 | 54.9 / 66.7 | 23 | 1.930 / 1.429 / 1.608 | 236 | .04067 / .04091 |
| 2015-03-31 090a | 64 | 51.6 / 68.0 | 14 | 1.827 / 1.476 / 1.558 | 104 | .01807 / .01840 |

Deleting any one date gave deficits of 6.9–10.0 points, pooled CV
excess over shifts of 0.172–0.231 and refitted Brier increases of
0.000030–0.000293. Removing both FORK dates (078a and 085a) gave
7.1 points, 0.165 and 0.000145 respectively. These ranges measure
sensitivity to dates only. Three 2014 dates have just eight pairs.

Local shifts of ±0.5 and ±1 s gave 63.65% and CV 1.696. Retiling
8 s later gave 58.02% vs 63.50% and CV 1.799 vs 1.603. Restricting
to two labels gave 57.15% vs 67.40% and 1.771 vs 1.574. Excluding
pairs with cross-label clicks within 2 ms left 106 pairs, 58.90% vs
66.98% and 1.771 vs 1.643. This can remove real synchrony too.
Dropping the circular gap gave CV 1.843 vs 1.459 single and 1.627
shifted. Moving non-1 labels ±2 ms and reselecting gave 1,184 scores
each and Brier increases of 0.00014 in both directions.

[After the first scores](../../experiments/complementary/plan.md#diagnostic-added-after-scoring),
we allowed B clicks from a series already underway. This added 195
hits (697/878), giving 79.89% vs 82.32% shifted. For starts alone,
4/163 pools beat both, CV 0.684 vs 0.171 single and 0.574 shifted.
Neither diagnostic changes the decision.

## Other views and later dates

| View | Gaps | Filled % | Pairs | CV | Forecasts | Brier |
| --- | ---: | --- | ---: | --- | ---: | --- |
| S19A same dates | 663 | 59.1 / 69.7 | 125 | 1.769 / 1.428 / 1.555 | 986 | .04796 / .04799 |
| S19A 2016-04-12 | 21 | 47.6 / 74.3 | 4 | 1.951 / 1.440 / 1.529 | 34 | .38355 / .37980 |
| S04 2018-05-20 | 84 | 57.1 / 66.4 | 15 | 1.958 / 1.600 / 1.770 | 140 | .15229 / .15153 |
| S04 2018-05-23 | 21 | 76.2 / 69.1 | 5 | 1.742 / 1.345 / 1.648 | 41 | .05243 / .05300 |

Refit on the alternate dates separately. Use S01 training for all
later dates. May 23 favors gap filling on just 21 opportunities.
B helped slightly on April 12 and May 20 but lost on May 23. On
April 12 only 13/34 outcomes were positive, and even training
prevalence gave 0.543 error. Extrapolation is weak.

## Sources and boundary of the claim

This reuses [#1224](../../experiments/onset-order/lead.md) and the
[source screen for #1240](https://github.com/Nafarion/whales2human/blob/e14ece1364d966975e8ea91faec4196cfc451717/experiments/older-rhythm/sources.md).
See the [original URLs and SHA-256s](../../experiments/onset-sources.tsv).
Keep the data with the authors. Separate redistribution rights for
these tables are unclear. The Dominica Sperm Whale Project supplied
field recordings. We used local labels, counts, starts and intervals
from Sharma et al. with Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues)
(103 excerpts, six spent dates excluded) and Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) (134 rows for
103a, 2,222 alternate rows after collapsing zero intervals and
excluding three incomplete excerpts). No pooling across annotations.
Gubnitsky, Mevorach, Gero, Gruber and Diamant
[S04](../../SOURCES.md#s04-may-recordings) supplied May marks.
Of 27 launch sheets, omit eight with blank roles and the two
[disputed sheets](duet-history.md), leaving 399 rows on 17 sheets.
Role zero can combine several animals.

We cannot independently verify sources, echoes, path delays or
continuous coverage from these marks. A gap is bounded by annotations.
It need not be silence. No inference of avoidance, hearing or intent.
Unlike the [warning after a pause](../current/end-warning.md),
the forecast here starts within the series. On new continuous
recordings, localize both sources independently and compare periods
that have similar activity but different overlap before either series
ends. Keep the listener's own history and verify cue arrival first.
