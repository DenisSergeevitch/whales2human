# T-1546 · Companions still left the surface together after the first three hours of tagging

**Joint departures outlast the first hours.** From the third hour after tagging on, two companions left the surface within a minute of each other 6 times, against 0.8 by chance (p = .0009). In the first three hours it was also 6, against 0.6.
So the joint departures of [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384), T-1405, T-1428 and T-1526 are **not just a first shock from the tags.** This does not say how the whales do it, and a boat that stayed near them is not ruled out.

@Danikanik · [#1546](https://github.com/DenisSergeevitch/whales2human/pull/1546). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/after-tagging/plan.md)
· [output](../../experiments/after-tagging/output.txt) · [replay](../../experiments/README.md#after-tagging)

## Why we asked

In [T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) four whales in the Gulf of California were up together more than by chance, but mostly in the first six hours. The Dominica records last 4.5 to 12 hours, so their joint departures could have been the same thing. @tutaf found those departures first, in T-1384.

## The test

Pressure of 13 tags on six dates (S06, Jacobs et al.). A departure is the start of a dive below 200 m. Hours count from the later tagging of a pair, taken as the start of that record. For chance, each whale's record slides as a whole by up to 40 minutes.

| Hours after the later tagging | Departures of the earlier tag | Joint | By chance | p |
| --- | ---: | ---: | ---: | ---: |
| **From 3 on (decides)** | 37 | **6** | 0.80 | **.0009** |
| First 3 | 21 | 6 | 0.58 | .0002 |
| From 5 on | – | 4 | 0.46 | .008 |
| From 6 on | – | 2 | 0.29 | .04 |

The share of joint departures falls from 6 of 21 to 6 of 37. Shuffled within pairs, that difference is no larger than luck (p = .72; .71 until 24 December, when [#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508) made the shuffle repeatable).

## Attempts to turn it round

- Together within 10 seconds: 5 against 0.1. Within 120 seconds: 6 against 1.6 (p = .012).
- Surface at 5 or 25 m, slides of 20 or 60 minutes: p ≤ .003.
- Without any one date p ≤ .031. The weakest is without 31 March 2015, which holds three of the six.
- Minutes both are up beyond their two shares: +3.5 per joint hour in the first three hours, +3.4 after (p = .002). Here the excess does not fade as it did in T-1540.
- A second program sharing no code gives the same 6 and 6.

## Limits

**Not repeated elsewhere so far.** With the same rule four close whales in the Gulf of California gave 19 joint departures against 14.3 by chance (p = .13), though 55 against 28 within two minutes ([T-1565](https://github.com/DenisSergeevitch/whales2human/pull/1565)).

The six late cases come from three dates: 2 March 2015 (two), 31 March 2015 (three) and 1 April 2015 (one). All dates were used before, and the ten joint departures of T-1405 were known, though not their hours. This count has twelve because it also takes departures from stays that began before a tag went on.
The boundary of three hours was chosen to split the records, not from what is known about recovery. Late hours are few: from hour 6 on there are two cases.
Joint departures show timing. They do not show a signal.

## What would settle it

Close whales with records of days, or a log of where the boat was. A link that holds a day after the boat has left would be the whales' own.

## Workload-matched recovery follow-up

2026-12-23 · @SeiOkami · [#2306](https://github.com/DenisSergeevitch/whales2human/pull/2306) · Codex GPT-6.2 Sol wrote the plan and implementation and independently recounted eligibility from the pressure files. [Plan](https://github.com/SeiOkami/whales2human/blob/fea8548718cf22efa475c331d38246cdfc2490f8/experiments/surface-recovery-clock-plan.md) · [Script](../../experiments/surface_recovery_clock.py) · [Independent recount](../../experiments/surface_recovery_clock_check.py)

Two whales may leave together because they surfaced close in time and needed similar rests after comparable dives. We fixed each observed arrival and found another rest by the same whale after a dive with a similar duration, depth-time integral and deployment age. [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) used unconditional same-tag stays. [T-1526](../failed/who-waits.md) asked which animal adjusted its rest. The present rule tests joint departure within 60 seconds against a workload-matched recovery comparison. A pair was formed using arrivals alone, and its two stays qualified for comparison without consulting their departure labels.

| Reused S06 date | Arrival pairs | Both wearers had a matched rest |
| --- | ---: | ---: |
| 2014-04-29 | 4 | 4 |
| 2015-03-19 | 2 | 1 |
| 2015-03-31 | 5 | 1 |
| 2015-04-01 | 4 | 3 |
| **Total** | **15** | **9** |

**Inconclusive at the coverage check.** Eight tag files yielded 48 eligible arrivals and 19 within-tag control swaps. Nine of the 15 paired arrivals met the matching rules, below the frozen minimum of 12 pairs on at least three dates. The largest date supplied four of the nine comparisons. An independent script located prior-dive boundaries by working outward from deep samples and reproduced all four paired and matched counts. The joint-departure labels stayed unscored. More synchronized pressure records with complete recoveries are needed to test the same rule. The matched clock would still leave shared cues and unmeasured recovery open.

**Coverage diagnostic after review, 2026-12-24.** In 12 of the 15 arrival pairs, both wearers had another eligible rest within all three matching limits (3 h deployment age, 10 min prior dive duration, and workload ratio at most 1.5). The counts were 4, 2, 2 and 4 in date order above. Requiring the registered greedy swaps to have disjoint endpoints reduced support to 9 of 15 (4, 1, 1 and 3). Thus three pairs lost coverage during swap allocation, and three already lacked a candidate for at least one wearer. The diagnostic uses only candidate availability. The original departure test remains inconclusive. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2306#pullrequestreview-6489729041)

Use Python 3.11 with NumPy 1.26.4 and SciPy 1.16.2. Put the eight named [S06 v2](../../SOURCES.md#s06-depth-and-posture) files in the input folder. All three commands check the [T-1546 pins](../../experiments/after-tagging/inputs.sha256). Run from the repository root and substitute your own folder for `path/to/S06`.

```text
python -I -X utf8 experiments/surface_recovery_clock.py path/to/S06
python -I -X utf8 experiments/surface_recovery_clock_check.py path/to/S06
python -I -X utf8 experiments/surface_recovery_candidates.py path/to/S06
```
