# Can the seabed produce the three Hawaiian arrivals?

27 December 2026 · @dKosarevsky with Codex · exploratory
[T02](../../theories/current/shared-rhythm.md) · [Joining guide](../../theories/current/joining-summary.md)

[#4058](https://github.com/DenisSergeevitch/whales2human/pull/4058)
tested surface reflection on the same three arrivals as
[#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908).
[#1758](../prefix-geometry.md) considered horizontal planes for other,
opposite-sign lags in this minute and gave steep counterexamples.
Here the signs agree. Does the direct-to-echo gap grow more across
the array than depth permits for *one emission*? Also try one common
scatterer, which need not behave like a plane. This can rule out
specific paths in one example. No animal count, species, listener,
interaction forecast or translation progress check.

## Data and prior knowledge

One [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 1706 Sette block
across July 18–19, 2017, DCLDE 2022 release. [Detection intervals](../hawaii-codas-noaa-times.csv)
59 and 60 overlap here, with both rough-toothed dolphins and sperm whales.
No holdout. All timing marks and their ordering, published spectra and
surface test, the approximate geometry, local instrument depths and a
first summary of nearby chart depths are known. Test new inequalities
on fixed marks. No selecting another pair, date or point on the grid.

| File and use | SHA-256 |
| --- | --- |
| 1706_20170719_004046_861.flac, 00:40:46.861 UTC, one 60 s view | d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda |
| DCLDE_SetteArrayDepth.csv, 1 Hz, UTC, two cluster depths | da68f6be018922bca7fb89643a2c19aff61c371fd1436429f4fbcc15d33f44df |
| DCLDE_SetteGPS.csv, UTC ship fixes | 0c27a3c7333ede017bd360696229c64d2264fd8c2fb8bd138a30d6249b4a6f11 |
| [S-ETOPO22](../../SOURCES.md#s-etopo22-etopo-2022-sea-floor) N30W165 surface, 257 × 257 heights | 43b73c577028e63ae9fc96aed703f92b2acc7a83bf034f8f1050bad360cb9b4d |
| ETOPO 2022, same subset of source IDs, credit only | e2a5525305fd7b003d04c15e2d9438c5038cf5d2fffa0ca711f8ee59a3bce85e |

### Recover arrival times

The observation unit is a pair of the three fixed marks. The following
near-phone peak times in seconds are inputs from [#3908](https://github.com/dKosarevsky/whales2human/blob/455637ea02ac822515ec08ae82dd8256a151d32c/theories/current/array-phantoms.md#which-three-clicks-matter).
Use all three combinations with the earlier arrival direct, applying
the same assignment across all six channels. Examine no missing marks.

| Mark | Phone 5 | Phone 3 |
| --- | ---: | ---: |
| 1 | 58.241314 | 58.241540 |
| 2 | 58.271170 | 58.271592 |
| 3 | 58.286688 | 58.287268 |

Rebuild the four other centers from original audio on one 500 kHz
clock. Check six PCM16 channels, level and rails given [July faults](../../theories/current/hawaii-center.md).
Use [the inherited matching rule](https://github.com/dKosarevsky/whales2human/blob/6f07cba7b8187ff7e7bbcee23574a2f9b5a6f71c/experiments/phantom-echo/plan.md).
Filter [54.9,60) s with order 4 Butterworth 2.5–15 kHz, SOS
forward and back. On each near phone use the 800 samples starting
400 before its given center. Find the largest signed cosine to
phone 5 on 0 and 1, to phone 3 on 2 and 4, every integer lag
±31 ms except ±1.2 ms on 4, earliest tie. Require ≥0.50 and no
rail (absolute PCM ≥32767) in the cuts. Require all 18 gaps to
agree with #4058 to a sample or stop and investigate. No estimate
of the rate of echoes from peaks already selected 15 ms apart.

### Where is the bottom?

Interpolate ship latitude and longitude at 00:41:45 UTC between
the bracketing 00:41:36 and :47 fixes. They are rounded to 0.01°.
Use a 2 km position envelope including rounding, motion and tow
([#1090](../far-groups-plan.md) uses about 369 m aft). As in
[#2087](../../theories/failed/sea-floor.md) use the NOAA 15 arcsecond
grid. Request z from the cell containing the interpolated position
±128 cells on each axis (indices floor of 240 times degrees above
15° N and east of 165° W). Use cell centers, negative elevation as
positive depth, local equirectangular distances with radius 6371000 m
at the interpolated latitude. No coordinates or raw data committed.

Report extrema and counts at 2, 3, 5, 10, 20 and 24 km. For a plane
continuing under the array use the shallowest center within 3 km,
allowing an extra km beyond the position envelope for discretization.
For a common scatterer use the shallowest within 24 km to cover the
23 km disk. Points outside that disk are ≥21 km from the receivers.
Subtract 500 m from either depth as a stress allowance for relief and
grid error. Also show 0, 1000 and 2000 m. These are assumptions,
not survey accuracy. For phone depths take minima and maxima of
InlineDepth (0–2) and EndDepth (3–5) over 00:41:44–46, widen each
by 1 m and use the least favorable depth differences. They are
proxies at direct arrival. Require complete rows.

## Tests fixed before computing the new limits

Uniform speed c from 1450 to 1600 m/s, straight rays, stationary
reflector, receiver speed U ≤10 m/s. Bound each center error e by
0.25 ms as in #4058, including channel timing uncertainty. Also show
0, 0.15, 0.5, 1 and 2 ms. Use a separation bound L of 43 m between
any front and rear phones at their direct receptions, allowing 42 m
simultaneously (nominal span 40.50 m) plus 1 m for motion. Check the
observed interphone spans plus 2e stay below 0.1 s. Use all nine
front/rear comparisons per pair. Require a consistent model on all.
Count failures on the two disjoint long baselines 0–5 and 2–3 too.
These share emissions. An unbroken bound is inconclusive.

For same-phone measured gap g, freeze the receiver at direct reception.
Let p be the excess reflected path length there. Receiver displacement
gives (c−U)(g−2e) ≤ p ≤ (c+U)(g+2e), in SI units. For each front
and rear comparison take the lower ratio q of front to rear excess
using c=1450 for both. Also check the sum of the direct and image
distances is larger in front even after timing error and motion
(see derivation in the report). Otherwise do not use that comparison
for the plane test.

1. For a single fixed specular plane, the ratio of excesses cannot
   exceed the ratio of perpendicular phone clearances when the sum
   check holds. If the plane slopes by at most θ and extends beneath
   the receivers, the latter ratio is at most
   1 + (B + L tan θ)/H, with B the positive part of maximum rear
   depth minus minimum front depth, H the minimum vertical clearance
   at the rear. Reject if q is strictly larger. Primary θ = 0°.
   Also show 15°, 30°, 45°, 60° and 80°, and the minimum angle
   needed to escape this bound. A distant tangent plane may cut
   through the water when extended and need not obey the chart limit.
2. For one common fixed point X anywhere on the bottom, distance ≥K
   from the segment between direct receivers, the difference between
   square roots of excesses is ≤ L/√(2K). Compare the front lower
   root minus rear upper root to this bound at c=1450 (least
   restrictive when positive). Use K = lesser of 21 km and the
   wide-area minimum depth less allowance and maximum phone depth.
   Report the largest K that could work. Different scatterers at
   different receivers and arbitrary reflection sequences are outside
   this comparison.
3. Separately bound how far *above the bounce depth* the source
   could be, given direct range ≤5, 10 or 20 km at phone 5.
   Use p_max there at c=1600. For a bounce H or more below that
   receiver and range ≤D, report p_max(2D+p_max)/(4H), using the
   wide-area clearance. Verify D+p_max/2 ≤21 km. No sighting range
   is a known range to this source. Report no unconditional altitude.

Check formulas on synthetic specular and scatter paths. Independently
rebuild the decisive gaps, depth summaries and bounds. Keep a failure
under the looser model visible even if the primary model fails.

## 27 December · after the first calculations

The simple plane failed at 0.25 ms, with a weaker result on marks
2 and 3. No unconditional common-point bound broke. After seeing
these results, we also computed a conditional version using the same
5, 10 and 20 km range caps. With p5 the upper excess on phone 5,
the bound on the difference of square roots is multiplied by

    sqrt(1 − (K − p5/2 − L)/(D + L)).

Use L = 43 m also from phone 5 to every other direct receiver,
including within its own cluster. For the conditional height and
range tests use the same wide-area K with the deepest possible
phone of either cluster. Report the lower range necessary to clear
the refined inequality. This is a sensitivity check on known data,
with no assigned source range. Verify the inequality on synthetic
paths in addition to the original checks.
