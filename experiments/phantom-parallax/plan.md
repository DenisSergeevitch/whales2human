# Can motion of the array put a Hawaiian click within 5 km?

27 December 2026 · @dKosarevsky with Codex · [T02](../../theories/current/shared-rhythm.md) · [Joining guide](../../theories/current/joining-summary.md)

[#4226](https://github.com/DenisSergeevitch/whales2human/pull/4226)
could not supply a 5 km cap for the bottom-scatter question in
[#4218](https://github.com/DenisSergeevitch/whales2human/pull/4218)
from wavefront curvature. Try parallax. First test the short trains
containing the three marks. Then ask what it costs a moving point
initially within 5 km to explain the later bearings after the ship turns.

[#1090](../../theories/failed/distant-groups.md) already used the whole
encounter to estimate positions of *groups* A, C and D with swimming
priors, constant velocity, shared angle errors and an 80 km cutoff.
Here use new 1 Hz navigation. Replace the first leg by **one** of
the three marks at a time. Let an apparent source change speed and
direction between later legs. Bound the minimum speed needed for a
near track, give explicit rivals and test wrong associations. No prior
on distance. The fixed windows were selected on this day, so this is
an exploratory stress test of an association, not a held-out forecast.

## Inputs and exposure

One reused [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 1706 Sette
encounter spanning 18–19 July 2017, DCLDE 2022 release. Group windows,
previous distances, median directions, target delays, file and table
locators, short train spans and overlap results, navigation coverage,
speed, heading and local displacement summaries are known. No new
parallax scores yet. All views share one block. No listener test,
silence inference, biological replication or translation progress check.

| Source or procedure | SHA-256 |
| --- | --- |
| [#1090 clicks](../far-groups-clicks.csv) | daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39 |
| [#1090 codas](../far-groups-codas.csv) | 826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60 |
| [#1090 ship](../far-groups-ship.csv), [S1090S](../../SOURCES.md#s1090s-samos-ship-track) | 627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7 |
| [#1090 navigation and membership](../far_groups.py) | 0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d |
| [S08 FLAC manifest](../far-groups.sha256) | 4d2fdaa877f3c9b1e15ab521b4498bdd43126f07e321ad2d3451a8159ceb9bd7 |
| [NCEI 0165987](https://www.ncei.noaa.gov/archive/accession/0165987) v3.3, Furuno-GP170-GPGGA-RAW_20170719-000001.Raw | 134a287ad881e7e3c40f699ec211ebd3a20e0d81a58b82f421d9de9af4ffa468 |
| Same, GP150-DEGGA-RAW_20170719-000001.Raw | 63decf5f449200571a7878ea59c3270d990426d322b04617bf821711eed71c24 |

Recompute from the derived delay tables, not new audio detection.
Run [the original table check](../far_groups_clicks.py).
[Front faults](../../theories/current/hawaii-center.md#found-after-the-result-faulty-front-phones)
matter. [#4226](https://github.com/DenisSergeevitch/whales2human/pull/4226)
checked levels on this minute. Hold the 2 minus 3 baseline in the
original detector. Its time reference is phone 3, including with the
two independent anchors in #4226. The detector already used delay to
build runs. No new independent assignment. Rough-toothed dolphins
and sperm whales overlap and the later trio failed redetection at
4–15 kHz in [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908).

## Clocks and motion

Use 19 July UTC seconds after midnight. Header is line 1. In mark
order use click lines 2593–95 in 1706_20170719_004046_861 and coda
lines 510, 508, 509 (respectively lines 431, 429, 430 in [#3133](../../theories/current/overlap-local-delay.md)).
Join start plus cumulative printed gaps by time alone. Require a unique
click per mark within 0.000050(1+k)+0.0000005 s at zero-based index
k, no reuses, strict order and target included. Stop on failure.
[The detector](../array_codas.py) omits file suffix milliseconds.
Keep that clock for membership. For navigation add the suffix of each
click's file and of the file containing each later start, using
whole-second file starts ≤ time < start + 60.

Take GP170 GGA fixes by internal UTC at 1800–7200 s inclusive.
Strip NUL padding. Require NMEA checksum, fix quality 1, distinct
ordered seconds and no gap over 2 s. WGS84 local east and north
at the mean latitude (a = 6378137 m, eccentricity squared
0.00669437999014). Work in water moving at −0.36 east and +0.04
north m/s per #1090. Subtract that drift, interpolate linearly in
time and cumulative distance. Follow the track 350.31 and 386.87 m
back in arc length for phones 2 and 3. Use their midpoint and rear
to front heading. Report only relative summaries. Repeat with GP150,
GP170 without current and the original #1090 SAMOS Array.at model
(its half-minute centering is assumed). No actual cable pose measured.

Flat water-plane bearing as in #1090. Cone angle from the forward
axis is acos(−c times delay in seconds / 36.56 m), c = 1538 m/s.
Subtract from array heading on port and add on starboard. Use the
nominal plane projection throughout. Ignore elevation and refraction.
Results describe horizontal paths from the array midpoint. They
cannot by themselves bound slant distance from phone 5.

## Comparisons

1. **Within a train.** Fix a stationary point along each critical
   port bearing at 200 m, 1, 5, 10 and 20 km. From every other
   receiver midpoint and axis in that train project the new unit
   direction onto the axis, multiply by −36.56/c. Score the maximum
   absolute lag residual including the anchor. Pass at ≤0.50 ms
   (two 250 µs picks in #4218). Also show 0.10 ms and frozen heading.
   Report train displacement, errors and rival fits. These are
   examples of feasibility. Failing a chosen anchor fit cannot exclude
   that range.
2. **Longer association.** Reuse the exact [#1090 windows and rules](../far-groups-plan.md#exact-rules)
   via its pinned Array, read_calls and members. Keep coda or three,
   stray ≤8 and absolute delay strictly below table maximum less
   0.4 ms. Use each group's listed side and inclusive azimuth windows
   within half-open time legs, no extra turning filter. Determine the
   target's candidate label by its train membership on leg 1. Require
   a unique label to emphasize one match. Always show all three
   alternatives. Exclude every other first-leg observation from the
   fit. On legs 2, 3, 4, 5a, 5b, 5c with a listed group, take the
   recomputed median azimuth at the mean corrected start time for
   those same members. No reclassification with new headings.
3. **Primary comparison.** Require the same moving point to be within
   ±5° of each azimuth, independently on each leg. This total tolerance
   is an assumption motivated by the 3° and 5° heading scenarios in
   #1090. Compare launch ranges ≤5 km versus ≥10 km at the target,
   and no range constraint. Minimize the maximum speed over successive
   emission positions. No turn penalty. Use 2 m/s as a stated movement
   budget for comparison, never a biological maximum. Also compute a
   conservative lower range at 0 and 2 m/s. If an alternative survives,
   disclose it. No compatible path at any range means model mismatch.
4. **Try to break it.** At nominal settings cross all three marks
   with A, C, D. For the label matches remove each later leg in
   turn, swap the side independently for every observation (including
   the target, recompute opposite-side medians), freeze the midpoint
   while retaining headings, use 3° or 8° instead of 5°, repeat with
   the other navigation models and c = 1450 or 1600 m/s separately.
   Report if a near track survives or a distant track breaks. A label
   mismatch or unknown source continuity blocks individual ranging.

## Numerical guarantee

Use linear programs in metres. Each position lies in a bearing wedge
from the receiver at reception. For a lower bound let the projection
along the first wedge axis be ≤5000 for near or ≥10000 cos(tolerance)
for far. Minimize w, the largest component of any step per reception
second along 64 evenly spaced directions from east. Let V be the
largest receiver chord speed between these observations. True emitted
speed must be at least w / (1 + (V+w)/c) by the triangle inequality
for changes in travel distance. For a budget U, constrain w ≤
U(1+V/c)/(1−U/c) and minimize initial projection for a range floor.
A stationary source has U = 0. Positive minima are conditional on
these directions, positions and continuation.

For witnesses require ≥1 m projection at each observation, and initial
projection ≤5000 cos(tolerance) or ≥10000 as applicable. Take the
minimizer, verify Euclidean distances, angle residuals, strictly
increasing emission times (reception minus range/c) and actual
segment speeds. Report lower and upper speeds, with uncertainty if
they straddle the budget. Independently check the decisive geometry,
table joins and counts. Keep one coherent contribution.

## Implementation notes, 27 December, before parallax fits

Use the GP150-labelled DEGGA feed as a second ship log. The label
does not verify a receiver model or antenna offset. Three consecutive
position repeats on GP170 each have distinct times. Keep all fixes,
including repeats. For zero drift collapse equal cumulative distances
before interpolating identical points. Unwrap bearings around the
first observation before taking each median. Define a witness far
from the origin only by the actual Euclidean range check. The
first projection ≥10 km suffices for that check. Use all 2^n side
assignments on the nominal navigation for the near test, n including
the target, with no change of members. Report the most permissive
bound and whether the 2 m/s decision changes. For an infeasible
stationary model report no range. No reassignment between groups
across legs. Also show the no-translation control by setting all
midpoints to the first one and leaving all angles unchanged.

## After scoring the leg medians

At 2 m/s and ±5° the near test failed narrowly for all three nominal
associations. At ±8° all three near alternatives passed. A change of
navigation or an omitted leg could also reverse a decision. A separate
geometric proof suggested using just two later legs (5a and 5c for D,
2 and 3 for A) and weighting their inward normals by 0.8 and 1. This
was chosen after the scores. Keep the primary results and challenge
the key assumption that one point can explain a whole direction group.

1. For nominal matches at 2 m/s, bound both endpoints of the distance
   interval in the median model. Maximize the initial projection with
   the same outer speed constraint and divide by cos 5° for a ceiling.
   Exhibit feasible ranges by optimizing projection in each direction
   with ≥1 m axial distances and w ≤ 2 cos(π/64)(1−V/c)/(1+2/c).
   Check actual speeds at retarded times. These outer limits may be
   loose. A point between them need not have been located there.
2. Replace each later median by **every** contributing run in time
   order, at its own corrected start and recomputed bearing. Leave
   the first leg represented by its single mark. Use the same GP170
   track, current, sound speed, nominal side, 2 m/s test and 5°,
   then 8°. Stop on tied timestamps. If no track can fit at any
   distance, look for a short contradiction. For adjacent disjoint
   wedges with center difference d > 2 times the tolerance, the
   earlier range is at most (receiver displacement + allowed point
   displacement) / sin(min(90°, d−2 tolerance)). Use the same
   Euclidean reception speed cap as in the outer bound. Propagate
   each ceiling back to the target by triangle inequality. Print the
   tightest. Report a fit only with a verified witness. This tests a
   strong one-point reading of groups, not a way to confirm identity.

## After the individual-run check

The full A series failed at 5°. An independent check found that
[coda lines 699 and 701](../far-groups-codas.csv) alone can contradict
a single moving point. Project the receiver step onto the normal
pointing into the first 5° wedge from its edge nearest the second.
If the two wedges are separated, use the projection lower bound
on source displacement. Check this same pair on each navigation
and sound-speed variant. Use the same start-time convention even
though the lag is a run median. At 8° the full D check straddled 5 km.
Try the pre-existing near speed test there as well, reporting a
straddle if still unresolved. For the median side swaps also count
distant and unrestricted solutions at 2 m/s.

## After the side and pair checks

The 699/701 contradiction disappears on the DEGGA feed. Repeat the
all-run check at 5° with that feed, without current and on SAMOS.
Hold membership fixed. The original D near check at 8° gave a speed
bracket of 1.979 to 2.004 m/s. An independent implementation then
found a near witness by replacing the common conservative step budget
with individual travel times. Verify it directly. Minimize initial
projection with 7.999° wedges and 64-direction step budgets
1.999 cos(π/64) times the gap in reception times. Solve once more
using emission gaps of that first fit. Accept the path only after
checking its actual distances, bearings, emission order and speeds
against 5 km, 8° and 2 m/s. This searches for an example only.
