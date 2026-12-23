# T-609 · Can ten codas identify a returning tag wearer?

@weals-theater with OpenAI Codex · [#609](https://github.com/DenisSergeevitch/whales2human/pull/609) · exploratory

**At the resolution of the S19A table, adding two measures of spread
recovered no extra names.** Both rules ranked the recorded name first
on five of six later deployments. With a single cutoff per rule that
rejected every wrong name in the challenge, neither retained a hit on
the exported values. In 1,000 checks perturbing each interval by up to
half a table step, each retained **at most one of six**. These data
leave very little room to test an improvement.

This is a failed improvement on [T-71](../current/voice-marker.md), which
found repeatable spacing. That result can hold even when individuals overlap.
Here a reference must predate the query. We ask about a batch of marked
codas on the wearer's own tag. [#166](https://github.com/DenisSergeevitch/whales2human/pull/166)
uses a remote prefix. [#182](https://github.com/DenisSergeevitch/whales2human/pull/182)
and [#215](https://github.com/DenisSergeevitch/whales2human/pull/215)
investigate spectra. We do not identify a distant caller or a listener.

## What entered the comparison

[Plan](../../experiments/pulse-passport-plan.md) ·
[Sensor plan](../../experiments/pulse-context-plan.md) ·
[Post-score checks](../../experiments/pulse-passport-checks.md) ·
[Resolution check](../../experiments/pulse-grid-plan.md) ·
[Replay](../../experiments/README.md#pulse-passport)

In the Dominica Sperm Whale Project data retagged by
[Assayag and colleagues, S19A](../../SOURCES.md#s19a-retagged-deployment),
a click can have several internal pulses. Use the listed interval between
pulses (IPI, ms), **not** the time to the next click. Of 3,933 series,
1,423 carry the local focal mark. Remove 47 without a usable name, 25
within or after the release guard and one with fewer than three usable
IPIs. This leaves 1,350 series with 7,731 reported clicks from 21 tags
on 13 dates. The table provides at most 40 measurements. Line 396 has
54 clicks. An initial read stopped on the missing gap column. We now
cap reads at the available fields and never flag a partial gap match.

Require ten eligible series per deployment. Exclude sw114a (1), sw078b
(8) and sw115b (7). Of the remaining 18 on 12 dates, 12 names appear
for the first time. Two start together with no earlier reference.
The other ten are genuine **first appearances in this library**. Six
deployments of four names are returns. Each reference uses only that
name's earliest qualifying deployment. Ignore same-day references and
never update a profile from later visits. No fitting or new encounters.

Take the first ten by tag time. For each series summarize the IPIs by
their median and median absolute deviation. Across ten series use

1. the median of the ten medians,
2. their median absolute deviation,
3. the median of the ten within-series deviations.

Minimize the sum of absolute differences, in ms. Compare the first
component alone and the last two alone. Count ties for first as misses.
A strict improvement overall and after dropping any query name was
required. Repeated wearers, shared dates and repeated recordings make
a per-coda confidence interval inappropriate.

## How much spread can this table show?

The 180 selected series contain 1,010 usable IPIs. On 17 scored tags
the grid step is about 1/120 ms (8.33 µs). On sw134a it is 1/125 ms
(8 µs). These are **nominal grids inferred from exported values**.
An even-count median can fall halfway between steps, and taking
medians again can produce quarter steps. Extra decimal places in a
distance do not imply that precision in a whale's pulse timing.

We checked all 7,716 usable IPIs in the 1,350 eligible series. Across
the 17 tags, the largest departure from the nominal grid among 7,550
values is about 0.00000333 ms (sw085a, line 1534). All 97 on sw134a
land exactly on its grid. The other 69 are on three tags below ten series. The largest
departure there, 0.00233 ms on sw115b (line 3457), never enters a score.

[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/609#pullrequestreview-6439720151)
reproduced the original scores and flagged the resolution problem. We
rounded each selected IPI to its nearest nominal step **before** taking
the within-series median absolute deviation (MAD). Of 180 series,
56 have MAD zero, **86** have one local step and 19 have two. The
review's 84 matches the count at 1/120 ms. Two more on sw134a have
MAD 1/125 ms. In 13/18 deployments the median of ten MADs is zero
or one step.

Computing MAD on the export **before** rounding can give a slightly
different width. For example, sw085a lines 1527 and 1529 each give
0.00834 ms. Counting MADs within 0.0000005 ms of zero, one and two
local steps gives 56, 71 and 17, and 12/18 deployment medians near
zero or one. We kept the original distances.

The review also found tighter clustering in focal than in other
series. If an IPI window helped assign focal status, that selection
could narrow the across-series spread before we ever compare names.
The table cannot distinguish selection from real differences between
animals. This test leaves finer-scale variation unresolved.

## Which names were confusable?

Distances below are to the correct enrollment and to the nearest other
one. Columns show the cutoffs that would accept the wearer **and** reject
every rival for that query. Include the left endpoint, exclude the right.
Values rounded here. The script compares exact fractions.

| Return | Candidates | Three components | Median alone | Nearest rival for both |
| --- | ---: | ---: | ---: | --- |
| FORK 085a | 8 | [0.06250, 0.14583) | [0.04583, 0.12084) | JOCASTA |
| FORK 090b | 8 | [0.07500, 0.13333) | [0.06250, 0.10417) | JOCASTA |
| TBB 091a | 9 | [0.04167, 0.06042) | [0.01667, 0.04167) | TWEAK |
| TBB 097a | 10 | [0.01667, 0.04792) | [0.00417, 0.02917) | TWEAK |
| JOCASTA 133a | 12 | empty, 0.13750 vs 0.07500 | empty, 0.10000 vs 0.06667 | PINCHY |
| LAIUS 134a | 12 | [0.04717, 0.05900) | [0.03850, 0.04892) | ATWOOD |

Both methods give ranks 1, 1, 1, 1, 2, 1. Both average 75% when each
name weighs the same. Remove each name's queries in turn and the paired
gain is always zero (accuracy ranges from 3/4 to 5/5). Spread alone
gets 0/6. Neither FORK visit has a same-unit rival. TBB faces SALLY,
then SALLY and SAM. JOCASTA faces LAIUS and SOPH. LAIUS faces JOCASTA
and SOPH. Within 0.10 ms of the reference median are no rivals for FORK,
FRUIT, SOURSOP, SALLY and TWEAK for TBB, PINCHY for JOCASTA, and ATWOOD
and SAM for LAIUS. These are attributes of this candidate list.

**Only JOCASTA 133a could improve.** Omitting that name leaves the
median baseline at 5/5. Even a perfect rule could never have met our
requirement of a strict gain after every name omission. We retain that
failed criterion. The observed tie alone is weak evidence about how
spread might help on a larger sample.

## Can the system say unknown?

Remove the true name at each return and also evaluate each first visit
with an earlier library. Count any distance at or below 0.05 ms as
acceptance. This cutoff was a probe, never calibrated.

| Distance | Correct accepts | First visits accepted in error | Masked returns accepted in error |
| --- | ---: | ---: | ---: |
| Three terms | 3/6 | 4/10 | 1/6 |
| Median | 4/6 | 6/10 | 3/6 |

Adding nonnegative distances can only tighten this cutoff. Fewer false
acceptances here do not establish better discrimination. The masked
returns reuse the same six queries. No cutoff works for all six even
without the first visits. Requiring zero masked errors alone can retain
at most three correct matches for the full rule and two for the median.

Now let the cutoff vary with hindsight, keeping one value per rule. The
smallest wrong distance must strictly exceed every true distance retained.
SALLY 119a, a disputed label on [29 April](../current/voice-marker.md),
comes closer to FRUIT (0.014583325 full, 0.002083325 median)
than even the closest genuine return, TBB 097a (0.016667 and 0.0041665).
In units of 1/120 ms these are about 1.75 vs 2 steps for the full
rule and 0.25 vs 0.5 for the median. A quarter step separates the
distances that force the ceiling to zero.

## Does zero survive rounding uncertainty?

Snapping individual IPIs to the nominal grids preserves both rank
vectors and both zero ceilings. No return ties for first. For a second
check, add independent uniform offsets of up to half a step either way
to the **exported** IPIs. Recompute each profile once per draw and reuse
it for all comparisons. The visits, enrollments and alternative names
stay fixed. A tie with the closest wrong distance cannot survive a
cutoff that must reject that distance.

| Rule | Draws with 5/6 ranked first | Zero retained | One retained | More than one |
| --- | ---: | ---: | ---: | ---: |
| Three terms | 1,000/1,000 | 894 | 106 | 0 |
| Median | 1,000/1,000 | 875 | 125 | 0 |

The gain is zero throughout. The [review](https://github.com/DenisSergeevitch/whales2human/pull/609#pullrequestreview-6439720151)
reported about 89% and 83% zero ceilings, compared with 89.4% and
87.5% here. Its exact draw stream was unspecified. A separate implementation
reproduced the snapped MAD counts and all four ceiling frequencies with
our seed. These frequencies describe one rounding stress test. They
cannot bound every possible error or estimate its probability in nature.

## Could one bad date explain the result?

All ten first calls on **both** 29 April 2014 tags and seven on SAM 091b
have a same-date focal match on another tag with the same count and every
gap within 2 ms. None of the other selected calls do. This conservative
screen ignores clock offsets, so a similar rhythm may suffice. Removing
all 109 flagged rows leaves 1,241 series. SALLY's median moves from
2.82917 to 3.23333 ms. Another counterexample remains. First-time LAIUS
is 0.02083335 ms from ATWOOD, closer than the best correct return
(0.025 ms), about 2.5 vs 3 steps for the full rule.
Both rules still give 5/6 at rank one and a zero ceiling.

- Restricting to five clicks leaves 1,104 series and drops FRUIT from
  the library. Both methods get the same 5/6. **One** correct return
  now survives the zero-error condition. The ceiling depends on who
  is present.
- Last ten instead of first ten also gives 5/6 for both, but TBB 091a
  now loses to TWEAK and JOCASTA wins. The two batches overlap for
  097a and 134a.
- After scoring we omitted each of the 12 qualifying dates and rebuilt
  all references. Removing 29 April gives 3/5 full vs 4/5 median,
  zero ceiling for both. LAIUS still comes within 0.02083335 ms of
  ATWOOD under the full rule. Only omitting 16 April 2014 raises either
  ceiling, to one hit. No omission favors the richer rule.

## Body position check

**Insufficient support (plan threshold not met).** We required at least
five deployments and three wearers for each comparison.

[Jacobs and colleagues, S06 v2](../../SOURCES.md#s06-depth-and-posture)
cover all 535 eligible starts on the ten repeat-wearer tags. Depth and
pitch are finite at every joined sample. Across the full files, sw134a
has 45 nonfinite pitch samples, the first at 25,076.96 s and the last at
25,095.04 s. None coincides with any of its 17 starts. All other pitch
and depth samples are finite. Use S19A seconds directly, including 133a (see the
[clock check](recipient-pace.md#may-12-clock-check)). Read the last
sample at or before the start using the file's own rate, 12.5 Hz on
134a and 10 Hz elsewhere. Median pressure-derived depth and pitch across
each selected ten, in metres and degrees, are shown below.

| Name | First | Return 1 | Return 2 |
| --- | --- | --- | --- |
| FORK | 19.2, +1.6 | 16.2, −24.6 | 1.2, −6.3 |
| TBB | 47.6, +28.3 | 158.2, +34.0 | 88.9, −84.5 |
| JOCASTA | 302.5, +64.6 | 272.8, +71.7 | |
| LAIUS | 177.8, +62.9 | 1.8, −7.4 | |

For each anchor compare one similar and one different context on that
tag, matching click count and absolute time separation per plan. Subtract
the near-context absolute change of median IPI from the far-context
change. Depth has 85 anchors with both bands but **zero** after matching
time. Pitch retains 74 of 149 across four deployments and three wearers,
below the planned five deployments. In tag order 078a, 085a, 114b,
119b the medians are −0.00833, +0.01667, +0.00833, −0.01667 ms,
approximately −1, +2, +1 and −2 table steps.
The equal-tag mean is essentially zero (37 positive, 33 negative, 4 tied).
Omitting one tag spans −0.00556 to +0.00556 ms. Keeping disjoint triples
leaves 14 (9 positive, 4 negative, 1 tied), mean +0.01458 ms with
omission range +0.00833 to +0.02222. Both questions remain
open. Tag posture cannot tell us range or angle relative to a receiver.

## What would settle it?

A name is a deployment label. Focal assignment may already depend on
pulse spacing. Recording conditions, different coda types, source
confusion and shared body size can mimic identity. Obtain independent
localization on later dates, including unregistered animals and similar
spacing within a unit. Set a rejection rule elsewhere and evaluate on a
new receiver. Before using any such match in a response forecast,
measure both misidentification and abstention. No behavioral or
translation claim follows here.
