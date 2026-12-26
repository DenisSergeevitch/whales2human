# A photographic check of seven forecasts on March 31

T01 · @dkandrov with Codex · 2026-12-26 · [#3385](https://github.com/DenisSergeevitch/whales2human/pull/3385)
· [Plan](plan.md) committed at 6f672a3ef before recalculating depth.

**The seven March 31 scores can be recovered using photographs, but
all seven require later dives to align the tags.** This is an exploratory
check on seven of the twelve [original decisions](../stay-clock-support/).
The outcomes were known. No new pair or independent device clock was
available for this test.

## What can be checked without shared sound?

On 2015-03-31 I estimated each tag's time separately from photographs
and pressure. This replaces the original clock fit only. The seven
openings were selected previously using a retrospective alignment.
The [published photo check](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)
also used sound. Here only wearer IDs come from that table. The code
uses its depth and photograph routines without its joint fit.

Three of four fluke clusters for 090a and three of three for 090b
matched dives, out of seven depth-defined dives per tag. Three integer
starts each give five distinct relative offsets from −1452 to −1448 s
(090b time minus 090a time). An independent enumeration of ordered
assignments gave the same starts. Direct median slices and run lengths
confirmed the speed and visit classifications.

| Clock assumption | Eligible | Sound correct | Prior speed correct | Speed or depth correct |
|---|---:|---:|---:|---:|
| Same camera time, all five offsets | 7 | 7 | 6 | 7 |
| Same, omit 2061 | 6 | 6 | 6 | 6 |
| Two cameras, −1611 to −1588 s | 3 | 3 | 3 | 3 |
| Two cameras, −1312 to −1289 s | 4 | 4 | 3 | 4 |

With one camera clock, all four fast openings preceded a stay and all
three slower ones a return. At 2061 B was rising at 0.99–1.04 m/s
at 888–892 m. A long stay below 10 m is compatible with that ascent.
The only speed error disappears in one direction of the camera shift.
The [camera ambiguity](../dive-order/two-cameras.txt) matters.
With the first 24 alternative offsets only lines 2061, 2398 and 2472
remain, all fast. With the other 24 only 2061, 2067, 2100 and 2227
remain. In every exclusion B is at most 10 m deep at click five.
These changes in the sample preclude a comparison of accuracy across
camera assumptions.
Offset counts are scenarios, never independent trials.

After scoring, I assigned each original photo cluster to either
camera, subtracting 0 or the same integer gap (140–159 s) from its
first timestamp. For each gap and tag I retained all assignments with
the most one-to-one matches under the planned rule, then crossed
the resulting starts between tags at that gap. The union gave exactly
the same 53 offsets. This does not resolve camera identity.
The [#332](../../theories/current/calf-stay.md) rival, predicting a stay
when descending ≥0.9 m/s **or** deeper than 50 m one second before
click one, tied sound throughout. That rule was chosen on reused data.
Also checked afterwards, counting a match only when both the photo and
the 10 m marker precede click one, one match per tag preceded 2061
and 2067 and two preceded each other opening under the common clock.
**Zero** had the required three earlier matches per tag. These are
retrospective scores. Exposure, direct paths, attachment, clock drift
and camera identity remain unverified. No conclusion about a reaction
or a lack of one. A new pair needs independent timestamps through the
event, measured arrivals and comparable prior states at both tempos.

## Reproduce

Python 3.13, NumPy 2.5.5, SciPy 1.18.1. From repository root run
`python -I -B experiments/photo-clock-090/check.py ROOT` with these
files outside the repository. Hashes checked by the imported readers.

* ROOT/photo.xlsx is the Konrad et al. 2018 [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)
  workbook, CC0, DSWP photo identifications.
* ROOT/S06/sw15_090aprh10.mat and sw15_090bprh10.mat come from
  Jacobs et al. 2024 [S06](../../SOURCES.md#s06-depth-and-posture), v2, CC BY 4.0.
* ROOT/S01/sperm-whale-dialogues.csv comes from Sharma et al. 2024
  [S01](../../SOURCES.md#s01-dominica-dialogues), DSWP and Project CETI,
  release 7228c8e. Separate table terms unclear. No inputs redistributed.
