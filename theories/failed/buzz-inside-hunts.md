# How much does buzz timing add once the hunts are fixed?

T-5677 · [#5872](https://github.com/DenisSergeevitch/whales2human/pull/5872)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**A buzz on one Norwegian tag fell inside a hunt on the other tag
73.48% of the time, versus 70.17% after rotating the buzzes within
the same hunts.** The difference of 3.30 percentage points fell
short of the planned five. It ranged from 2.66 to 4.22 points after
dropping each encounter. We retire the five-point prediction for
these data. The analysis measures overlap at the instant of a buzz.
It cannot establish whether a whale responded.

## Why the timing comparison matters

In [@lari4's #5677](../../experiments/tag-pair-worlds/README.md),
105 of 111 buzz starts from 259a fell in a hunt of 259b. None of
34 shifts around the shared record reached that count. Keep the
four hunts containing those buzzes fixed and rotate their contents
instead. The expected count is already **104.57**. Now 50.94% of
the possible rotations reach 105. Both calculations are correct.
One changes when the hunts occur. The other keeps the observed
overlap of the hunts.

In the opposite direction 111 of 117 actual starts landed inside
a hunt on 259a, against an expected share of 88.40%, with 2.32%
of rotations reaching that count. Those directions come from the
same animals and time. They are not independent tests.

## All seven groups

Every ordered pair within a group gets one vote. Each group then
counts once. The first column of percentages samples any second of
the shared interval after trimming two minutes from each end. The
second keeps the number of A buzzes in each of its hunts and the
spacing of the buzzes on a circle. Neither comparison asserts
exchangeability of the animals' behavior.

| UTC dates of records | Tags | Any second | Within hunts | Actual | Difference in points |
| --- | --- | ---: | ---: | ---: | ---: |
| 18–19 Jul 2005 | 199a/b/c | 64.47 | 63.73 | 65.25 | +1.51 |
| 1–2 Jul 2017 | 182a/b | 74.00 | 74.78 | 78.91 | +4.13 |
| 5–6 Jul 2017 | 186a/b | 64.09 | 61.46 | 64.33 | +2.87 |
| 29–30 Aug 2019 | 241a/b | 62.01 | 77.01 | 83.20 | +6.19 |
| 1–3 Sep 2019 | 244a/245a | 75.76 | 72.65 | 79.81 | +7.16 |
| 11–13 Sep 2019 | 254a/255b/c/d | 60.38 | 50.29 | 48.12 | −2.18 |
| 16–17 Sep 2019 | 259a/b | 70.02 | 91.30 | 94.73 | +3.43 |
| Equal groups | 28 directions | 67.25 | 70.17 | 73.48 | +3.30 |

Only 241a/b has [good evidence of sustained proximity](norway-pair-separation.md).
The largest group contrast comes from 244a/245a, known to be far
apart during exposure. In the 245a to 244a direction it is +16.13
points, in reverse −1.81. A high overlap score cannot certify
proximity, let alone a heard cue.

## Checks and limits

All 28 directions reproduced the parent counts and shares. Three of
5,799 start appearances fell outside A hunts. Of the 5,796 retained,
3,634 fell inside B hunts. The simple pooled fraction weights some
tags and encounters many times. The table instead uses equal groups.
An initial read of the parent print mixed in its later sensitivity
sections and stopped on the 182a count. Reading the main section
alone recovered 79 there, versus 52 in the shorter section. The
rule and the data were unchanged.

- Using only regular click intervals to define hunts on both sides
  leaves 5,794 appearances. The excess is +3.29 points, versus +3.30
  on those same starts under the original definition.
- Moving the clock of B by −300 or +300 s gives +2.58 and +4.04
  points respectively, recalculating common support. This is a
  directional stress test. For jointly feasible clocks see
  [#5761](../../experiments/hunt-clocks/README.md).
- Buzz times may cluster within a dive and a rotation can put them
  in an unlikely part of it. A hunt is a grouping of marks. The
  absence of marks does not establish silence, and sessions can
  include sonar. A decisive test would use independent hunt
  boundaries, measured separation and evidence of sound arrival
  on fresh pairs. See [shared activity](../current/together-summary.md).

## Replay

[Plan before rotations](https://github.com/weals-theater/whales2human/blob/a11aeda616f202db5967472606812f0421944bbc/experiments/buzz-inside-hunts/plan.md)
· [Code](../../experiments/buzz-inside-hunts/analysis.py)
· [All directions and omissions](../../experiments/buzz-inside-hunts/result.txt)

Run from root with Python 3.12 and NumPy 2.3.5:

```sh
python3 -I experiments/buzz-inside-hunts/analysis.py
```

Expect the first seven-group difference +.033036. For each A hunt
the program counts every possible whole-second shift on the trimmed
span and combines the resulting histograms by integer convolution.
Overlap lengths give the same means exactly. A separate second-by-second
mask reconstruction gave .672463, .701750 and .734786.
Reused [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
Burslem, Miller and Isojunno with the Andenes and 3S teams, CC BY 4.0,
through the [#3107 extract](../../experiments/dc-blackfish-audit/extract/README.md).
No external files needed.
