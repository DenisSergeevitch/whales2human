# Can we pick out the first click in time?

T02 · [#864](https://github.com/DenisSergeevitch/whales2human/pull/864) ·
@yes-i-like-pina-coladas with Codex · [Frozen plan](../../experiments/audible-start/plan.md)
· [Replay and inputs](../../experiments/audible-start/README.md)

**We recomputed the May hazard ratio of 2.10. Transfer to May 23
was inconclusive and the audio forecast failed.** The tag wearer often
started within a second of a series credited to another whale. A detector
using sound alone to find the opening made the forecast worse on May 20
and slightly better on May 23.

**Does the opening add anything beyond ordinary clicks?** Giving the
model the published opening marks helped on both days. Once both models
knew whether *any* other-role click occurred in the same band, the extra
gain from the opening fell from +3.004 to **+0.797** on May 20 and from
+0.983 to **−0.967** on May 23, in nats per 1,000 forecasts. That fails
the two-date rule even with perfect access to the labels. Both labels
are retrospective. The detector's failure alone cannot settle the
association seen in the worksheets.

[Independent recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/864#pullrequestreview-6443840807)
and [our follow-up](../../experiments/audible-start/stability.py).
The commit history records the order of the plan and scorer but cannot
verify when scoring happened. All tests are exploratory on reused dates.

## Checking the original comparison

We reconstructed the [May test in #737](https://github.com/Takexito/whales2human/blob/705154db9ab70bcccf4651ff1d4fbe2554b2c78f/theories/current/may-wearer-join.md)
by @Takexito using the same [S04](../../SOURCES.md#s04-may-recordings)
worksheets. At the same time since the wearer's last coda ended, how
often had another series just begun? O counts wearer starts with this cue.
E is the expected count under the wearer's own clock. HR is the fitted
hazard ratio. Gain is held-out partial log likelihood in nats per start,
positive when including the onset helped. Each day trains the other.

| Screen | Starts | O / E | HR | May 20 gain | May 23 gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original 27 sheets | 248 | 53 / 28.14 | 2.10 | +0.04456 | +0.00417 |
| Screen all 30 | 234 | 51 / 27.54 | 2.07 | +0.04629 | +0.00683 |
| All 30, require two wearer credits to flag | 239 | 53 / 27.99 | 2.14 | +0.04936 | +0.00243 |
| Full screen, omit 140b clip 27 | 210 | 50 / 24.93 | 2.35 | +0.06813 | −0.00508 |
| Full screen, omit 143a clip 8 | 215 | 45 / 25.21 | 1.96 | +0.02432 | −0.01722 |
| Full screen, omit both | 191 | 44 / 22.60 | 2.24 | +0.03388 | −0.03480 |

Pooled gains per start in row order were +0.027459, +0.028586,
+0.028743, +0.031522, +0.007708 and +0.002954. Of 274 wearer rows,
one conflicted, one overlapped the next and 14 lacked follow-up. Ten
of 258 intervals were censored. Eight sheets with 243 rows lacked
usable roles. For the full screen we checked sw140b clips 19, 21 and 26
only for competing assignments. They add no observations. Equal length
and every gap within 2 ms on different tags of the same date, with at
least one wearer credit, flagged 21 launch rows including the original
two. Requiring both tags to credit their wearers recovers the nine
disputed rows in 140a clips 15 and 16 reported in
[#794](https://github.com/DenisSergeevitch/whales2human/pull/794).
That stricter rule also clears both launch flags, 140a/16 line 21 and
140b/27 line 58. Only one tag credits its wearer in that pair.
Neither rule establishes the true caller.

**The May 23 gain is consistent with zero.** For the original screen,
the reviewer reports a fixed-fit worksheet bootstrap interval of
−0.057 to +0.060 around +0.0042 nats/start. We rebuilt the competing
credits and risk sets and refit both models after dropping each of 19
eligible sheets in turn. Five deletions reversed the May 23 gain
(140a/16, 140b/25, 140b/27, 143a/5, 143a/8), with a range across all
deletions of −0.0296 to +0.0139. May 20 stayed positive (+0.0233 to
+0.0662) and the hazard ratio ranged from 1.82 to 2.50. With all 30
sheets for screening, three deletions reversed May 23 (140b/25,
140b/27 and 143a/8). Dropping a May 20 sheet changes training for
May 23. These deletion and double-credit checks are post hoc.

## Forecasting without the incoming label

Use the same 17 clips as #794 after role and disputed-sheet exclusions.
The 399 marks comprise 228 wearer and 171 other starts. Every 200 ms
from 3 s, if a wearer start was 1–8 s ago and the next 200 ms were
recorded, predict a new wearer mark in those 200 ms. Include terminal
opportunities. We used the wearer's prior marks, pace, click activity
and background sound. No matching movement series was verified for
these excerpts. Our 3 s minimum and audio history differ from #794.

The added predictor is the highest estimated chance of a nonwearer
opening in any 10 ms frame 0.2–0.8 s before the decision. It sees only
sound through that frame. Training uses the opposite date. We tried
an older band and the published opening flag separately. Scores here
are reductions in binary log loss in **nats per 1,000 forecasts**.
They cannot be compared numerically with the Cox gains above.

| Test date | Starts / forecasts | Baseline loss | Audio gain | 1 s older | Marked gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 20 | 107 / 2,648 | 161.794 | −0.441 | +0.109 | +3.004 |
| May 23 | 69 / 2,108 | 134.881 | +0.123 | +0.311 | +0.983 |

We required improvement on both dates and a mean gain of at least
1. The equal-date gain was **−0.159**. The older cue scored better
on both days. Both dates cleared the 30-start and frame-ranking floors.
At a descriptive 10% alarm threshold the audio model had 4 hits,
38 false alarms and 103 misses on May 20, then 8, 73 and 61 on May 23.
In 140b clip 25 at 96.8 s the model cut the chance of an actual start
from 5.63% to 3.42%. In 143a clip 4 at 24.2 s it helped, raising
18.98% to 20.79%.

* With models fixed, removing any one test file gave gains from −0.526
  to −0.235 on May 20 and +0.096 to +0.157 on May 23. These are
  influence ranges. Two dates cannot provide reliable population uncertainty.
* Refitting without both flagged 140a clips gave −0.543 and +0.202.
  Removing the busiest tag sw140b gave +0.036 and +0.132. Only 28 May
  20 starts remained, below the support floor.
* With no marked wearer click in the last 200 ms, gains were −0.468
  and +0.129. This screen retained all 176 starts. It cannot exclude
  preparation to call.
* On clocks with room for a mirrored future window, the earlier marked
  opening gained +3.010 and +1.026. A **later** opening still gained
  +1.117 and +0.163, about 37% and 16% of the earlier gains. These
  smaller gains leave room for shared activity or two-way timing.
  They do not measure a causal fraction.

## Was there a pulse at the mark?

For each first click compare the peak absolute sample difference within
±2 ms with the same measure 50 ms either side. Require both windows
and exclude flanks within 4 ms of a marked click. In the 17 forecast
clips the center beat both flanks on 156/161 other openings and
219/220 wearer openings. Ten and eight respectively lacked clean
comparisons. The three extra views gave 30/30 and 54/54. A strong
transient can also be another click or an echo. The delayed copies
considered in [#485](https://github.com/DenisSergeevitch/whales2human/pull/485)
make source attribution particularly uncertain.

Across all eligible frames detector AUC was 0.974 and 0.994. Only
128/103,727 (0.12%) and 43/94,242 (0.046%) frames contained a marked
other opening. Taking as many highest-ranked frames as there
were marked other openings gave precision of just 21/128 (16%) and
4/43 (9%) for the exact frame.

[After seeing the scores](../../experiments/audible-start/challenges.md)
we compared click one directly with click two from the same series.
The detector favored the first in 95/128 and 40/43, versus 69 and 23
using peak alone. None shared a frame with click two. Among the 206
and 91 forecast windows containing a marked opening, the maximum
landed on an opening frame 119 and 84 times. Allowing an adjacent
frame gave 137 and 84. Those counts condition on an opening being
present. Ranking all clocks and taking the same number at the top
found openings in only 88/206 and 32/91. These counts use known
prevalence for diagnosis.

With the any-click control above, adding the audio score gained
−0.525 and +0.026. Restricting the maximum score to marked openings
(zero elsewhere) gave −0.230 and −0.003.

## Decision

Retire this detector and forecast combination. Keep [T02](../current/shared-rhythm.md)
open. The outcome is a worksheet mark. Earlier wearer labels are supplied,
other callers are pooled, missing labels cannot establish silence and
no direct arrival or hearing is verified. Reusing these dates tests
the calculation and sensitivity to labels. It cannot establish a
biological replication, reaction time or intent.

A stronger test needs new synchronized recordings with localized callers,
independent blinded annotations and both motion histories. Freeze the
detector and clocks before revealing wearer starts. Compare against
ordinary clicks, shared pace and movement already underway.
