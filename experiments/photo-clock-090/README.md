# A photographic check of seven forecasts on March 31

T01 · @dkandrov with Codex · 2026-12-26 · local exploratory follow-up
to [#3385](https://github.com/DenisSergeevitch/whales2human/pull/3385).
[Plan](plan.md) committed at 6f672a3ef before recalculating depth.

**No new independently synchronized pair qualified.** The 57 entries
in the [Jacobs et al. v2 catalogue](https://data.mendeley.com/datasets/msvscjgtfp/2)
include 30 synchronized array files dated April 13, 2018 and 27 tag
files dated 2014–16. Their dates do not intersect. I checked the
[request register](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[earlier archive audit](https://github.com/DenisSergeevitch/whales2human/pull/1476),
DataCite (18 dataset records including versions in the search below),
Project CETI repositories and two DSWP listings on Hugging Face.
Each listing had 1,501 WAVs and no pressure files. The [logger study](../paired-evenness-archive.md)
does not supply verified paired tracks. This screen can miss releases.

DataCite query with resource-type-id=dataset on 2026-12-26

```text
("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (DTAG OR "multi-sensor" OR "multi-tag" OR "bio-logging" OR "codas" OR "simultaneous tagging" OR "acoustic tags" OR "acoustic tag" OR "suction cup" OR "suction-cup")
```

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
| Other camera, depending on direction | 3 or 4 | 3 or 4 | 3 | 3 or 4 |

With one camera clock, all four fast openings preceded a stay and all
three slower ones a return. At 2061 B was rising at 0.99–1.04 m/s
at 888–892 m. A long stay below 10 m is compatible with that ascent.
The only speed error disappears in one direction of the camera shift.
The 48 alternative offsets lose coverage of the original comparison
because B can be shallow. The script prints every row and abstention.
Offset counts are scenarios, never independent trials.

After scoring, allowing each cluster its own camera at a common
140–159 s separation recovered exactly the union of those 53 offsets.
The [#332](../../theories/current/calf-stay.md) rival, predicting a stay
when descending ≥0.9 m/s **or** deeper than 50 m one second before
click one, tied sound throughout. That rule was chosen on reused data.
Also checked afterwards, only one matching dive per tag preceded 2061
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
