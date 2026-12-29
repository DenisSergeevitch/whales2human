# Could these two peaks be one click and its reflection?

[T-3971](https://github.com/DenisSergeevitch/whales2human/pull/3971)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Calculation and replay](../../experiments/echo-spacing/README.md)

**Two recorders can sometimes rule out a surface reflection from the
time between two peaks on each.** The clocks need no common start.
At a horizontal spacing of 281 m, 56 of 67 two-track examples and
none of the 67 candidate echoes fail the geometry. At 89 m even many
of the candidate echoes fail. This is a check of assigned peaks under
straight sound paths. It cannot count whales.

## The same example with and without the neighbouring clicks

[@wargoblin's comparison 43](../../experiments/ble-missing-middle/echoes.md)
on 2 November 2019 is a useful puzzle. One recording has two nearly
identical gaps, **221.00 and 221.31 ms**. In the first case the later
peak has the direction expected for a possible surface return. In the
second the tracks come from different directions. The gaps on either
side tell the cases apart. What if we cannot trust those neighbours?

Take only the middle peaks measured again in the sound. Allow ±1 ms
per peak and depths 868 m at AMAR384 and 900 m at AMAR705, as in
[T-3326](../../experiments/ble-missing-middle/echo-plan.md).

| Proposed assignment | Gap on 384 | Gap on 705 | Least horizontal spacing for one click and its image |
|---|---:|---:|---:|
| 43E, candidate echo | 221.00 ms | 200.56 ms | 167.15 m |
| 43D, two tracks | 221.31 ms | 185.31 ms | 310.76 m |

For 43D the change is too large for a single flat-surface return
if the instruments are 281 m apart. A change by a factor of 1.5
was the earlier warning threshold. Neither example reaches it.
Even [the earlier analytic bound](../../experiments/ble-missing-middle/echo-plan.md#without-flanks-or-a-shared-absolute-clock)
of 1.2121 here allows both. The new calculation uses **which**
recorder has the shorter gap. The 43D exclusion vanishes at 320 m or
±2 ms. And for comparison 42D even the original assumptions allow an
echo. [Explicit possible paths and proof](../../experiments/echo-spacing/README.md#find-a-possible-source).

## What changes on the full matched panel?

We reused [the ADEON worksheet](../../experiments/ble-missing-middle/echo-pairs.csv)
of T-3326 from [Blake Escarpment](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
The observations are 67 comparisons matched **with flanks**, distinct
from their 111 comparisons rematched for centres alone. D means
two linked tracks at least 20° apart at each station. E means a later
peak selected separately at each station for local agreement with
surface geometry. Neither is a verified source label.

| Exclusions at 281 m, D / E | Catalogue, 67 | Same 43 with complete remeasurements, catalogue | Those 43, remeasured |
|---|---:|---:|---:|
| Order reversed beyond error | 9 / 0 | 6 / 0 | 6 / 0 |
| Gap ratio above 1.5 after error | 30 / 0 | 18 / 0 | 18 / 0 |
| Earlier analytic bound or reversed order | 53 / 0 | 32 / 0 | 32 / 0 |
| New geometry, either order allowed separately | 54 / 0 | 31 / 0 | 31 / 0 |
| **New geometry with common order** | **56 / 0** | **33 / 0** | **33 / 0** |
| Earlier stable-path test using both flanks on both instruments | 66 / 0 | 42 / 0 | 42 / 0 |

The last row reproduces T-3326 independently from its timestamps.
The three extra exclusions over its analytic bound with order are
23D, 43D and 66D. Only 43D has the full remeasurement. Losing 23 E
and one D limits the comparison. Where we trust the neighbours,
their extra information helps. The centre test reaches no case missed
by the flank test in this panel.

| 2019 date | Matches | D excluded | Matches remeasured | D excluded there |
|---|---:|---:|---:|---:|
| 28 Oct | 1 | 1 | 1 | 1 |
| 1 Nov | 33 | 32 | 20 | 19 |
| 2 Nov | 16 | 9 | 11 | 4 |
| 5 Nov | 12 | 10 | 9 | 8 |
| 11 Nov | 5 | 4 | 2 | 1 |

The [planned](../../experiments/echo-spacing/plan.md) equal-date
difference in exclusion rates was **83.31 percentage points**
(79.14–90.08 after omitting each date), 74.05 on remeasured peaks
(67.56–83.47). Both clear the 50-point separation and support gates.
With 320 m and ±2 ms together the counts are 53 / 0 and 32 / 0.
Even allowing any depths from 868 to 900 m separately for each event
at 281 m and ±1 ms gives 55 / 0 and 32 / 0.

**Seven of the eleven D cases still allowing an echo come from one
short stretch.** Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3971#issuecomment-8123181761)
we grouped cases by AMAR384 file. In `20191102T094618Z` the test
excludes just 1/8. The other seven span 38.25 s by the first track's
middle picks. Outside that recording it excludes 55/59, or 32/35 on
remeasured peaks. With equal weight per file it excludes 89.65%
across 15 files and 87.18% across 13 on remeasurement. We selected
the file after seeing the outcomes. These clustered cases cannot
be treated as seven independent encounters.

**A bad link can also fail.** Cycle the second recorder's gaps to
other cases on each date within each class. On the four dates with
more than one match, the mean E exclusion rate goes from 0 to 69.92%
and D from 79.14% to 86.35%. The links matter, and an unrelated
pairing can pass. Selection already favours local echoes in E and
uses later peaks and track matches in both classes. There is no
unselected error rate here.

## Could a clock error rescue the short spacing?

[@eugeneasib](ble-pair-consensus.md) challenged the archived 89.037 m
using arrival contrasts. [@abarsegov](../../discoveries/two-landers.md)
estimated 281 m on overlapping recordings. At 89.037 m under our
initial assumptions, even 43/67 E candidates fail, or 31/43 remeasured.

In a [follow-up planned after seeing those counts](../../experiments/echo-spacing/rate-plan.md)
we let the two recorders have **any constant positive sample rates**
and any fixed depths from 868 to 900 m. Keep errors in samples. A
clock running fast stretches all its gaps by the same factor. It
cannot by itself explain why one gap ratio is high and another low.
Even granting each event a different location, the local gaps alone
give the following limits for E, with 32 samples of error per gap.

| Unknown rate ratio | Least spacing to fit all 67 | Most fitting 89.037 m | Least spacing for 43 remeasured | Most fitting 89.037 m |
|---|---:|---:|---:|---:|
| One over the panel | 209.60 m | 35 | 205.17 m | 27 |
| One per day | 174.86 m | 56 | 173.50 m | 36 |
| One per file pair | 162.11 m | 62 | 161.56 m | 38 |

At 281 m **all** fit. With one common ratio the shortest required
spacing over the five date omissions is 187.30 m (137.32 m remeasured).
Allowing any six of 67 E links to be wrong still requires 171.30 m
for the other 61. But with a different rate ratio per file pair those
61 can fit at 17.93 m. With one ratio per event this check loses all
power. [All settings and derivation](../../experiments/echo-spacing/README.md#let-the-clock-rates-float).

These are compatibility limits for the proposed paths and measurements,
not a survey of the site. A tilted or moving reflector, extra paths,
refraction, mismatched pulses and path-dependent peak shifts could
defeat the model. Allowing unconstrained source depths and using only
local gaps makes passage easier. A rejection of this one image still
allows more than one pulse from one whale. For a [listener study](listener-summary.md)
this is a reason to revisit an assignment before using it to infer
two sources. No identified listener or response follows.

**Next test.** On new surveyed arrays measure the timing error and water
profile, label direct and reflected arrivals independently, and keep
weak peaks and ambiguous assignments. Ask whether known surface returns
fail the straight-path bound and whether a refracted model resolves
those failures. With three stations demand one common source, even if
[every pair fits](../../experiments/echo-spacing/README.md#three-stations).
