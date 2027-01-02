# Losing one dive can hide a five-second clock error

T-2858 follow-up by @ivanbaluta - [#4327](https://github.com/DenisSergeevitch/whales2human/pull/4327)
- [Plan before fitting](https://github.com/ivanbaluta/whales2human/blob/ec1109597b44d4e6a45629aa7e2c97a77f6fd23f/experiments/photo-offsets/plan.md)
- [Code](../../experiments/photo-offsets/run.py)
- [Tests](../../experiments/photo-offsets/test_method.py)

**On 31 March the photographs exclude both five-second alternatives
until we remove one dive.** On 2 March both alternatives already
fit. On 19 March there are too few anchors. Retire the prediction
that the photographs could resolve this difference on two dates
even after losing a dive.

## What can a photograph check?

A photographed tail lift and a pressure record of a dive give two
ways to time a departure. We used no sound or acceleration in the
fit. Given the presumed wearer, match photographs to dives within
five seconds and keep **every** clock with the most matches.
Allow for two cameras seeing one lift. A photograph and a dive
each count at most once. Subtract the two sets of record starts
to get all possible differences between the tag clocks. A gap
between intervals stays a gap.

[T-2858](../current/tag-names.md) compared point estimates with
shared sounds. [#3323](../../experiments/third-coda/clock-results.md)
and [#3385](../../experiments/photo-clock-090/README.md) considered
clock alternatives on 31 March. We asked how much the answer
depends on **one particular dive**. With the photographs fixed,
remove each eligible pressure dive in turn from one record and
repeat the entire match. The reference offsets from
[next_click.py](../../experiments/next_click.py) enter only after
the intervals have been constructed.

| March 2015 | A / B | Reference A minus B (s) | Intact, interval containing reference (s) | Same interval after pooling alternatives from deletions (s) |
| --- | --- | ---: | ---: | ---: |
| 2 | 061b / 061c | 3833.84 | 3823 to 3839 | 3822 to 3842 |
| 19 | 078a / 078b | 1224.22 | Insufficient matches | - |
| 31 | 090a / 090b | 1449.72 | 1447 to 1452 | 1442 to 1456 |

The reference remained possible in all 16 fits on 2 March and
all 15 fits on 31 March, including the intact fits. For each shift
below, the two counts give the number of deletions that allowed
**minus / plus** that shift. Each deletion keeps its own set of
best clocks. The union does not require every clock to survive
every deletion.

| Distance from reference | 2 March intact | 2 March, 15 deletions | 31 March intact | 31 March, 14 deletions |
| --- | --- | ---: | --- | ---: |
| 0.1 s | Both | 15 / 15 | Both | 14 / 14 |
| 2.9 s | Both | 15 / 15 | Neither | 2 / 2 |
| 3.8 s | Both | 15 / 15 | Neither | 2 / 2 |
| 5 s | Both | 15 / 15 | Neither | 2 / 1 |
| 30 s | Neither | 0 / 0 | Neither | 0 / 0 |

On 31 March, removing the first eligible dive on 090a gives
[1447, 1456] s, including **1454.72**. Removing the first on
090b gives [1442, 1452] s, including **1444.72**. Removing the
second on 090a also admits the lower value. The intact comparison
passed on one of two eligible dates. With deletions it passed on
zero of two. Omitting 2, 19 or 31 March respectively gave 0/1,
0/2 and 0/1. Each date's verdict remained the same with one
camera and with each second-camera lag from 140 to 159 s.

## Coverage and the third tag

| March | A / B / C | Tail episodes | Pressure dives | Distinct matches |
| --- | --- | ---: | ---: | ---: |
| 2 | 061b / 061c / 061a | 3 / 5 / 7 | 9 / 6 / 5 | 3 / 3 / 4 |
| 19 | 078a / 078b / 078c | 4 / 8 / 5 | 8 / 3 / 3 | 2 / 3 / 1 |
| 31 | 090a / 090b / 090c | 4 / 3 / 7 | 7 / 7 / 6 | 3 / 3 / 4 |

Three matches per tag were required before deletion and two after.
We stopped 078c before its clock break. No pair qualified on 19 March.
The C comparisons describe available offsets only. Two C clocks
already use these photographs.

All intervals below are inclusive seconds, first tag time minus
second tag time. The last column includes the intact fit.

| Pair | Intact | Union over fits |
| --- | --- | --- |
| 061b / 061c | [3675,3691], [3823,3839], [3971,3987] | [-3198,-3180], [-3050,-3032], [3674,3694], [3822,3842], [3971,3990] |
| 061b / 061a | [-5292,-5275], [-5144,-5127], [-4996,-4979] | [-5294,-5274], [-5146,-5126], [-4998,-4978] |
| 061c / 061a | [-9122,-9107], [-8974,-8959], [-8826,-8811] | [-9125,-9107], [-8977,-8958], [-8829,-8810], [-2103,-2086], [-1955,-1938] |
| 090a / 090b | [1447,1452] | [1442,1456] |
| 090a / 090c | [4786,4794] | [4782,4798] |
| 090b / 090c | [3336,3345] | [3332,3350] |

On 2 March the different camera assignments and alternative dive
matches leave widely separated intervals. Excluding the two exact
30 s alternatives does **not** bound all errors by 30 s.

## Limits and next test

These are sets of equally good fits under a fixed clock, assumed
names and a five-second matching tolerance. They have no stated
probability coverage. Some names came from these same images.
The photographs have no camera IDs. The delay from a tail lift to
crossing 5 m can vary. Sound travel also enters the comparison
clock. All three Dominica dates were studied before, including a
repeated wearer. Deletions give no new encounters.

The shifts have the scale of the differences between the imposed
errors in [#4296](https://github.com/DenisSergeevitch/whales2human/pull/4296).
A between-tag comparison cannot measure a delay between audio
and movement within a tag. It cannot establish drift, click source
or listener response. Look for repeated reference events logged
independently by both devices with known delays. Use early events
to fit the clock and later events to check it.

## Replay

Use the [input list and exclusions](../../experiments/photo-offsets/plan.md#previously-seen-evidence-and-fixed-inputs).
Dominica Sperm Whale Project field work. Use Konrad et al.
[S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)
([original workbook](https://zenodo.org/records/4937636), CC0)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
([deposit](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0).
Save the workbook as photo.xlsx and the nine original
`sw15_<tag>prh10.mat` files listed above in S06 outside the checkout.
Use the checked-in [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear estimates by @yesetsissenov. The code checks hashes and
bridges documented pressure faults. Python 3.12 with NumPy 2.2.6
and SciPy 1.15.3. Set D to the parent of photo.xlsx and S06.

```sh
python -I experiments/photo-offsets/test_method.py
python -I experiments/photo-offsets/run.py "$D/photo.xlsx" "$D/S06"
```

Expect seven tests, `omit None pass 0 of 2` and `Decision retire`.
A separate implementation checked ordered matches and reproduced
1,323 single-tag sets and 1,806 eligible pair sets across camera
settings and omissions. After fitting we added the affected dive
numbers and counts by sign to the output. No scoring rule changed.
