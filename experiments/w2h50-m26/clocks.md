# A change of just over six seconds can reverse the pooled contrast

2 January 2027 · @691354-sudo with OpenAI Codex · [T-5497](README.md) ·
[Plan](clock-plan.md) · [Code](clocks.py) · [Output](clocks.txt)

The pooled difference in marked pursuits after a companion started to
rise went from **−4.24 to +0.55 percentage points** under a timing
scenario based on ship pings. All six Norwegian encounters stayed in.
The equal-encounter mean remained negative in that scenario. Adding
the rise to the forecast still increased error, as in
[T-5371](../recheck-ascent-before-companion-pursuit/README.md).

## Which minute did we use?

On 12 September 2019, for 255c as A and 255b as B, the last A minute
used in the original comparison ended 26 s before the decision on B.
The [rule](../recheck-ascent-before-companion-pursuit/plan.md#risk-set-clock-and-endpoint)
requires a lead of **at least 20 s**. Move 255b back 6 s relative to
255c and that minute still qualifies. Move it back 6.001 s and the
rule uses the preceding minute, now 79.999 s old. The whole four-minute
depth history moves back one minute. This sharp boundary comes from
the analysis rule. It says nothing about reaction time.

[@codeproger's ship-ping comparison](../tagged-course/norway/clocks.txt)
puts 255b ahead of 255c by 12.3 s on the test pings and 12.5 s on the
later series after allowing for sound travel. The [minute export](../tagged-course/norway/table.py)
uses the source timestamps without these adjustments. Subtract either
value from 255b and add 2.4 s to 244a on the other pair with a reported
ship-ping median. Keep all other tags fixed. The resulting changes to
the count tables are confined to the 255c to 255b direction. Moving
255b alone by −6.001 s gives the same counts.

**The pings came later.** The affected decisions fall in the 08 through
14 UTC hours. The ping checks start after 15 UTC. The calculation
assumes a constant offset. It does not measure drift or establish the
actual morning correction.

## Same opportunities

D pools all decisions. M averages the six within-encounter rate differences
equally. Each rate counts a marked transition from regular clicks to a buzz
within 120 s under the original one-second pairing rule. A zero is not
proof that the whale made no pursuit.

| Clocks and roster | After ascent | Other | D (pp) | M (pp) |
| --- | ---: | ---: | ---: | ---: |
| Original | 10/23 | 220/461 | −4.2441 | −2.1411 |
| Either ping scenario | 13/27 | 218/458 | +0.5499 | −1.2764 |
| Either scenario, original 484 only | 13/27 | 217/457 | +0.6646 | −1.1671 |

No original decision was lost. Three lost the onset flag (two with
a transition) and seven gained it (five with a transition). None of
their outcomes changed. One further decision qualified, a transition
without onset. **The reversal already occurs on the original rows.**
The study has 12,227 candidate times, 11,743 excluded originally and
11,742 under each ping scenario. Repeated searches contribute more
than once. The original 484 decisions cover 435 search trains.

## How much can the clocks change the result?

[T-5371](../recheck-ascent-before-companion-pursuit/plan.md) shifted A
the same way in each direction as a forecast stress test. Here each tag
has one correction. In a pair the relative shifts are opposites. In the
2005 cycle all three must sum to zero. Use the same ±15 s relative
guard, at millisecond resolution. No distribution over offsets is assumed.

| Contrast | Minimum (pp) | Maximum (pp) | Smallest maximum shift admitting a nonnegative value |
| --- | ---: | ---: | --- |
| D | −13.2693 | +2.5275 | 6.001 s on one date |
| M | −12.2464 | +0.4390 | 6.001 s across dates, impossible on one date alone |

For M use 255b minus 255c at −6.001 s and 259a minus 259b at +4.001 s.
That second shift is a possible offset in this guard, without a ping
estimate here. No assignment with all relative shifts at or below
6.000 s reaches zero for either contrast.

Every tag has one minute phase. The only possible changes occur when
an A boundary lines up with a screen endpoint at −1200, −620, −20, 0
or +120 seconds from issue, just two residues modulo 60. B's marks stay
fixed in its frame. The program separates equalities, checks interval
sums for feasibility, and finds the smallest feasible radius by clipping
each interval to that radius. The six dates give 2 × 1 × 2 × 2 × 3 × 2
distinct count tables, hence 48 joint possibilities. All have support
for both contrasts. These ranges describe clock uncertainty only.

| Encounter | Always eligible | Also same onset status | Always onset |
| --- | ---: | ---: | ---: |
| 2005-07-18 | 94 | 92 | 3 |
| 2017-07-01 | 36 | 36 | 3 |
| 2017-07-05 | 81 | 79 | 2 |
| 2019-09-01 | 66 | 62 | 2 |
| 2019-09-12 | 72 | 62 | 0 |
| 2019-09-16 | 123 | 120 | 4 |
| Total | 472 | 451 | 14 |

Restricting to those 451 decisions gives 4/14 versus 209/437 (D −19.2547
pp). This selects a different population. There is no six-date M on this
subset because 12 September has no invariant onset. Dropping every ambiguous
minute would remove the comparison on the date driving the reversal.

## Does this rescue the forecast?

No. In a [separate follow-up](clock-plan.md#follow-up-after-the-descriptive-result)
after seeing D reverse, we refit the original two models on just the
nominal and two ping scenarios. Hold out each whole date, weighting
dates equally and directions equally within date as in T-5371. All
folds converged. Mean log losses in nats follow. Lower is better.

| Clock scenario | Prior history | With onset | Dates improved |
| --- | ---: | ---: | ---: |
| Original | 0.656983 | 0.657641 | 1/6 |
| 244a +2.4 s, 255b −12.5 s | 0.661645 | 0.662318 | 2/6 |
| 244a +2.4 s, 255b −12.3 s | 0.661662 | 0.662335 | 2/6 |

The exact extrema above apply only to D and M. The forecast includes
a continuous time gap. Its loss can change even within a fixed count table.
The forecast remains retired. For this pairing rule, seek independent
clock anchors bracketing the scored minutes before interpreting a signed
association. The ±15 s guard need not cover actual clock errors.

## Replay and credit

From the repository root with Python 3.11+, NumPy and SciPy run

```sh
python3 -IB experiments/w2h50-m26/clocks.py
```

Tested with Python 3.12.13, NumPy 2.3.5 and SciPy 1.17.0. Compare
[output](clocks.txt) exactly for the counts and within 1e-7 nats for
losses. Shift vectors are in milliseconds in the original date and
direction order. The script checks the parent scorer and both file
digests. Use a checkout containing the [two pinned tables](../recheck-ascent-before-companion-pursuit/plan.md#pinned-records-and-allocation).
It selects one direction per call to the existing scorer, without
changing its rules. Only aggregates leave the calculation.

A second Codex agent rebuilt the counts directly from UTC minute indices
and merged sound intervals without importing either scorer. All six
tables, extrema, critical shifts and invariant counts agreed. A separate
local check shifted minute and acoustic timestamps together, restored
the original native A time-of-day feature and used the parent's
[Newton fitter](../recheck-ascent-before-companion-pursuit/check.py).
All three mean loss pairs agreed within 1e-7 nats.

This exploratory audit reuses every date of @SeiOkami's #5371 and
@eugeneasib's #5497. The [initial plan](https://github.com/691354-sudo/whales2human/commit/10fcc26bcdadc65178e92a3bd8b5c64b3f5e4b9e)
and [subsequent check](https://github.com/691354-sudo/whales2human/commit/d58b0a85d1061fae2a80e65e1cb15258e1593820)
were committed locally before their respective calculations and pushed later.
No independent encounters, verified acoustic arrivals or prey observations.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem,
Patrick Miller and Saana Isojunno, [OSF v1](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the
Norwegian and 3S-2019-OPS field and acoustic audit teams, @rskvazh (#3107)
and @codeproger (#3847). We realigned their derived minute and annotation
tables for sensitivity checks. No recordings or case rows are included.
