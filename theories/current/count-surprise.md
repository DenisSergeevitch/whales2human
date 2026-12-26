# T-1741 · Does a different opening warn of a change in count?

**The proposed warning was unsupported.** After a larger mismatch, the
returning role changed its click count 6 times in 41 returns (14.6%).
After a closer opening it changed 10 times in 75 (13.3%). Once both
tempos, recent behavior and movement entered the forecast, every fitted
mismatch slope pointed toward *less* change. The broader question remains
inconclusive under the [original rule](https://github.com/sotnik000/whales2human/blob/60589555c486f53f99b094687e0250030f2ff96f/experiments/count-surprise/plan.md).

@sotnik000 with Codex · 2026-12-22 · [#1741](https://github.com/DenisSergeevitch/whales2human/pull/1741)
· [Shared rhythm](shared-rhythm.md) · [Replay](../../experiments/README.md#opening-mismatch-and-count-change)

**Follow-up.** [The opposite prediction on later recordings](count-repeat-transfer.md)
improved forecasts on two 2018 dates but did not clear the movement
comparison or the within-count checks. The original results below stand.

## What could the second click tell us?

B makes a call. A starts the next one. At A's second click, compare its
opening interval with B's previous opening. Forecast a change in the
number of clicks in B's next call, conditional on B being the next
marked start 0.1–5 seconds later. The 1.25 ratio split above is for
description. The forecast uses the absolute difference in log intervals.

[#684](../failed/opening-memory.md) chose between two previous lengths.
[#1464](../failed/irregular-count-repeat.md) tested unevenness within A.
[#1305](../failed/history-warning.md) predicted changes in pace. Here
the test is whether the *difference between voices* adds information
beyond each interval separately before B starts again.

## Held-out dates

Smaller Brier loss means better probability forecasts. Each row holds
out the whole date. The comparison includes B's count, opening, recent
count change, timing, activity, earlier depth, pitch and their changes,
then A's opening. The last model adds only the mismatch. The slope is
per training standard deviation on the log odds scale.

| Date | Changed / returns | Separate gaps | With mismatch | Slope |
|---|---:|---:|---:|---:|
| 2014-04-16 | 2/3 | .283216 | .274975 | −.113 |
| 2014-04-24 | 0/4 | .043490 | .046270 | −.177 |
| 2014-04-29 | 0/3 | .004356 | .004650 | −.171 |
| 2015-03-02 | 10/66 | .088611 | .088753 | −.152 |
| 2015-03-19 | 1/10 | .080036 | .079420 | −.163 |
| 2015-03-26 | 2/19 | .053305 | .050823 | −.110 |
| 2015-03-31 | 1/11 | .012739 | .012777 | −.180 |
| **Equal-date losses** | **16/116 total** | **.080822** | **.079667** | **0/7 positive** |

Always repeating scored .159193, training prevalence .137087 and
context without A's opening .080910. Adding mismatch improved three
dates. Its .001155 gain missed the .005 target. Five dates had both
outcomes. Seven dates share training data and calls may share animals.

* **Direction.** After seeing the slopes we [added a check](../../experiments/count-surprise/plan.md#direction-check-after-scoring-2026-12-22).
  Restrict the added slope to zero or positive. At zero, the training
  loss derivative was positive in every fold (1.66 to 2.76). With a
  convex objective, moving toward a stronger warning cannot improve the
  optimum. All seven constrained refits chose zero and reproduced the
  separate-gap probabilities within 0.00000002. This concerns the extra
  mismatch term only. It does not establish a protective effect.
* **Date influence.** Dropping each date and refitting gave gains from
  −.000161 without April 16 to +.002115 without March 2, the largest
  date. The apparent benefit depends on three April 16 returns.
* **Placebo.** Substituting the previous scored A gap within each
  recording, wrapping at the beginning, moved 102 positions and left
  14 singletons fixed. Refit losses were .081138 vs .082745
  (gain −.001607). This breaks pairing and may change local tempo.
* **Timing.** Moving both sensor bins 1 s earlier or 0.5 s later gave
  gains .001225 and .001406. Requiring a 0.5 s lead left 67 returns,
  nine changes and .000635 gain. Removing returns underway by A's final
  marked click left 63 returns, ten changes and .000805 gain. This last
  filter needs future information and is only a sensitivity analysis.

On S01 lines 73–75 (header 1), A's opening was 256.5 ms after B's
97.4 ms opening. B changed from six clicks to five but the estimated
probability of change fell from .308 to .277. On lines 1759–1761 the
intervals were 392.1 ms for B and 37.6 ms for A. B repeated five and
the drop from .166 to .093 helped. All locators print on replay.

## Which records could answer?

We reused [S01, Sharma et al., Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
and [S06 v2, Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
The [split and clock rules](../../experiments/count-surprise/plan.md)
cover all sibling views. The seven primary tags supplied 2,491 entries
and 13,973 marked clicks in 103 segments. Of 1,033 role-2 starts, 33
failed the cue, tie or stop checks, 564 lacked the required prior B,
193 had short or active B and 42 had competing marks. All 201 remaining
opportunities had pre-cue sensor data. Truncating marks at issue left
all context features unchanged.

| After issue | Closer | Larger mismatch |
|---|---:|---:|
| Issued | 125 | 76 |
| Missing next start | 2 | 1 |
| Other role or tie | 32 | 21 |
| Too early / late | 8 / 3 | 9 / 2 |
| Previous B continued | 3 | 2 |
| Disputed credit | 2 | 0 |
| Scored across 34 segments | 75 | 41 |

No return failed the recording stop alone. The code reports each view's
first and last mark. Those spans do not guarantee coverage. Role 1
is a provisional label. Removing disputed credits and enforcing tag
release bounds cannot verify attachment, separate echoes, establish
direct paths or bound propagation and sensor clock error. Only marked
order is established. Earlier movement and shared activity could still
explain the associations. No conclusion about hearing, silence or cause.

The [independent calculation](../../experiments/count-surprise/check.py)
started from B returns, used decimal times and a different optimizer.
It recovered the same 116 triples, outcomes and probabilities within
0.00000001. This is a calculation check on reused recordings.

For a new test, localize both callers independently on synchronized
tags and record the full bouts. Freeze the positive warning before new
dates, check that B has yet to start at arrival and measure both
animals' movement. The reversed association here needs fresh evidence
before it could motivate a different prediction.
