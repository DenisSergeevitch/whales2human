# Can six receivers put a Hawaiian click inside 5 km?

27 December 2026 · @dKosarevsky with Codex · [T02](../../theories/current/shared-rhythm.md) · [Joining guide](../../theories/current/joining-summary.md)

[#4218](https://github.com/DenisSergeevitch/whales2human/pull/4218)
found that, **if** the direct path to phone 5 is at most 5 km, two
of three assignments to a single bottom scatterer fail a timing bound
at 250 µs per pick. No independent range was available. For marks
1 and 2, the possible direct arrivals, can curvature supply that cap?
Test mark 3 as well. This reuses the same marks. A constraint derived
from their timing could be combined with #4218 under common assumptions
but would not independently validate it.

[#1758](../prefix-geometry.md) fitted moving sources on a bent cable to
other, earlier marks in this minute. [#3547](../curvature-bound/README.md)
bounds finite-range corrections on other baselines when directions
are given. Here fit an unknown bearing and emission time for each of
three marks. Compare exact spherical and plane arrivals on all six
phones and test whether a **single** small cable bend can imitate
curvature for several bearings at once.

## What is already known

One [S08](../../SOURCES.md#s08-hawaiian-array) HICEAS 1706 Sette block,
DCLDE 2022 release. Detections 59 and 60 overlap, with both sperm whales
and rough-toothed dolphins. [#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
selected these peaks ≥15 ms apart. [#4039](https://github.com/DenisSergeevitch/whales2human/pull/4039)
and [#4058](https://github.com/DenisSergeevitch/whales2human/pull/4058)
tested species and surface returns. All six center times, their order,
local depths, spacing and signal quality are known. The chord formula
and a synthetic bend construction including a 5 km numerical sweep
were examined before this plan. No new fits to the measured marks yet.
All channels and metadata belong to this same reused encounter.
Exploratory measurement audit, no holdout, award of a progress check,
species inference, listener response or count of sources.

| Input | Subset | SHA-256 |
| --- | --- | --- |
| 1706_20170719_004046_861.flac | 19 July 2017, 00:40:46.861 UTC, 60 s, six-channel 500 kHz PCM16 | d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda |
| DCLDE2020 DetectionData.xlsx | 1706_Array, row 3, UTC interval and columns G/I/K/M/O/Q | ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c |

## Recover the three six-phone vectors

Use zero-based channels throughout. Repeat the [#4218 matching rule](https://github.com/dKosarevsky/whales2human/blob/cf4aaa15e8474c65028e31f3645f1d6b63fa51aa/experiments/phantom-bottom/plan.md#recover-arrival-times).
Phone 5 and 3 peak seconds respectively are (58.241314, 58.241540),
(58.271170, 58.271592), (58.286688, 58.287268). Filter [54.9,60)
with order 4 Butterworth 2.5–15 kHz, SOS forward and back. Use signed
cosine over 800 samples centered on 5 to match 0 and 1, on 3 to
match 2 and 4. Search every sample ±31 ms except ±1.2 ms on 4,
earliest maximum. Check levels and rails before matching because of
[July front faults](../../theories/current/hawaii-center.md#found-after-the-result-faulty-front-phones).
Require nonzero RMS, no absolute sample ≥32767 in the cuts and
cosine ≥0.50. Stop on any mismatch with the known sample centers.

As a competing clock within each mark, center every other channel on
its best match to phone 5 within ±250 µs of the inherited center.
Keep the same filter, length and gates. Report shifts and any failure
without replacing the primary picks. Also repeat with each phone
omitted in turn, retaining range relative to the original phone 5.
No learning across marks. A matched wave need not be direct.

## Decision and controls

Freeze the nominal straight array. Measure s from phone 5 toward 0,
at 0, 1, 1.96, 38.52, 39.52, 40.50 m. Assume one spherical front
per mark in homogeneous water and a static array during reception.
All clock, motion, propagation and picking discrepancies must fit
the stated tolerance for an interpretation at that tolerance.

For each mark use the smallest **maximum absolute pick error** E
over free epochs and bearings at fixed range R from phone 5. Half
the spread after subtracting model times removes epoch. Bisect the
bearing where the largest increasing pair residual meets the largest
decreasing one, checking the endpoints. Report R = 50, 100, 200,
500, 1000, 2500, 5000, 10000 and 20000 m and the plane limit.
Use 1500 m/s, repeat at 1450 and 1600. Retain the 250 µs error
per pick from #4218. Show 2, 10, 25, 50 and 100 µs sensitivities.
None is a measured calibration. Provide a necessary lower range from
the departure below the endpoint chord allowing 2e on each departure.

An upper bound of 5 km requires exclusion of **all** R ≥ 5 km
throughout 1450–1600 m/s and a feasible shorter path, stable to
realignment and omissions. One admissible longer path defeats the cap.
If nothing fits, report mismatch. Use the departure from the chord
to bound the change from plane error continuously by
max s(L−s) / [4 c (R−L)], L = 40.50 m, R > L, with consistent units.
For straight-array sensitivity compare the actual maximum with one
extra midpoint. Report what timing could resolve a difference.

Test a common bent array preserving each segment length. For reference
range R0 = 1, 2.5 and 5 km put y = −s(L−s)/(2R0), adjust x for segment
length and choose plane directions separately to approximate straight
array spheres at any R ≥ R0. Report maximum node offset, angle, actual
shortening, analytical uniform error and checks on the fitted bearings
and synthetic paths, including both endfire signs. This tests an
alternative geometry with unknown bearings, without asserting a real
bend. Check recovery on ideal spheres, plane rejection when detectable
and an endfire failure. Independently reconstruct picks and bounds.
Replay from the repository root with Python and a fresh external cache.

## After the first scores on 27 December

At 50 µs the inherited second mark admits a short path and excludes
5 km, but moving to a single reference shifts phones 2, 3 and 4 by
92, 90 and 92 µs. A 10 km fit then needs only 13 µs. An inspection of
the phone 5 cosine at the inherited centers showed negative values
there for these three channels. Report those values. Is this reversal
special to choosing phone 5? Use each of the six phones as the reference
in turn. Keep that phone at its **inherited** center, align the other
five to it within the same ±250 µs and use the same cuts and gates.
Score every passing set, flag any skipped set. Report the largest
absolute change of any pairwise delay across references and each set's
plane, 200 m and 10 km errors at 1500 m/s. Keep the 50 µs comparison
as a sensitivity check only. No independence between the six controls.

Since #4218 uses the inherited centers, also propagate the phone 5
alternative through the primary horizontal-plane and conditional
5 km point-scatter inequalities of that study. Keep all its constants
and 250 µs error per pick. Compare assignments and identify any changed
verdict. No new choices about the recorded arrivals or species.

## Analytical checks after fitting

Some tight tolerances admit no grid point. A separate derivation after
scoring showed a four-phone condition for ruling out a straight-array
sphere even **between** the grid points. Compare normalized departures
below each subchord, allowing for their shared endpoints. Show the
strongest necessary error floor over all 15 quadruples, including
the weak cases. Also spell out the continuous plane bound for whole
intervals of ranges allowed by the observed errors. These are post-fit
algebraic diagnostics on the same timing vectors.
