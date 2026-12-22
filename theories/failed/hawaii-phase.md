# T02 · Moving away from an expected click increased error

A 10 ms adjustment away from a second sonar train's projected click
**raised mean absolute error from 138.97 to 140.12 ms** across
387 close forecasts. All three minutes lost. These are repeated
views of one encounter. In another 21 minutes on nine dates there
were **no** eligible pairs. Retire this rule for the tested encounter.
Transfer remains unmeasured.

@vezmenov · [#205](https://github.com/DenisSergeevitch/whales2human/pull/205)
· [plan and decision log](../../experiments/hawaii-phase-plan.md)
· [replay](../../experiments/README.md#hawaii-phase).
[#55](../current/pacific-arrival.md) found just four close cases with
a different detector and three-gap medians. @TeaOwl’s
[#74](../current/hawaii-pace.md) compared pace at any phase. We reuse
its six-phone detector and October subset from [F01](rapid-invitation.md#hawaii).
Development is exploratory. The new minutes are from other acoustic
detections without associated sightings in the survey table.

## The prediction

In the [NOAA S08](../../SOURCES.md#s08-hawaiian-array) recordings,
identify two arrival paths by relative delays across the array.
Use the [same spatial and rhythm checks](../current/hawaii-pace.md#from-sound-to-paths)
as #74 including rejection of nearly fixed offsets. At 30 ms after B,
repeat the last gap in each train. A must have clicked in the last
second and its projection must still be ahead. When projections are
10–100 ms apart, move B 10 ms earlier if already first or later if
second. The target is the first detected B return within two seconds,
excluding returns already underway at the cutoff. The forecast
is about arrival times at the first hydrophone. The animal's own
reception time, species of each pulse and individual identities are
unknown. Moving echoes or another animal crossing the same direction
could alter both eligibility and errors.

## October 28, 2017, detection 266

Of 1,264 scored returns, 34 had an expired A projection, 500 lay
outside both bands and 343 were distant controls. Each near
forecast has a distinct target, but histories and targets overlap.
Errors in ms, with 2017 UTC file starts.

| Minute | Near | B last | Away | Toward | B two-gap mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20:40:27 | 125 | 154.759 | 156.072 | 155.724 | 158.139 |
| 20:41:27 | 135 | 146.820 | 148.195 | 147.450 | 152.892 |
| 20:42:27 | 127 | 115.073 | 115.830 | 116.447 | 120.092 |
| Together | 387 | 138.966 | 140.118 | 139.948 | 143.823 |

172 wins, 215 losses. In the first file B at 2.62129 s was due
at 3.20677, after A's projected 3.13086. B returned at 3.17389.
Moving later raised error from 32.88 to 42.88 ms. At that return
the next B projection was 3.72649, before A's 3.74406. Moving
earlier helped, from 40.12 to 30.12 ms against 3.68637.

Omitting one minute leaves a loss of 1.032–1.345 ms. Rotating
the move signs within minutes gave 139.571 ms on average, with
892 of 999 draws at least as good (adjusted tail .893).
This checks timing conditional on the observed opportunities. It
can break the relationship with B's own pace. The distant cases
(200–400 ms) lost too, 117.075 → 119.278 ms. Neither the 1 ms
saving against the last gap nor the controls passed.

- Moving earlier lost 3.462 ms on 132 cases. Later saved .044 on
  255. Keeping only A leads over 200 ms saved 1.162 on 24, a small
  subset of this same encounter.
- Removing long returns over 1.5 times B's recent mean leaves 316,
  losing 2.328 ms. Masking could hide otherwise regular returns.
  Dropping cases with a detected A-direction pulse within 25 ms
  of either B's last-gap prediction or its return leaves 283,
  losing .452 ms. Both screens use outcomes. Neither can find
  undetected A clicks.
- Recalculating times on phone 4 for the frozen 387 cases gave
  138.961 → 140.166 ms. Six move directions changed. This is
  a geometry check with shared selections.

## Why no transfer score

[File hashes](../../experiments/hawaii-phase.sha256) · [survey IDs](../../experiments/hawaii-phase-plan.md#freeze-before-scoring).
All dates in 2017. Adjacent dates fall within a day of earlier
work. A history needs three pulses. The B column counts eligible
B histories before looking for a separate A.

| Date | Group | Files | Six matches | Rival | Geometry | Kept | Edge | B |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Oct 28 | Development | 3 | 3179 | 494 | 94 | 2591 | 88 | 1373 |
| Sep 05 | Adjacent | 2 | 2 | 0 | 1 | 1 | 0 | 0 |
| Oct 29 | Adjacent | 2 | 52 | 44 | 5 | 3 | 0 | 0 |
| Nov 06 | Adjacent | 2 | 49 | 46 | 3 | 0 | 0 | 0 |
| Sep 27 | Reserved | 2 | 56 | 18 | 20 | 18 | 0 | 0 |
| Sep 28 | Reserved | 2 | 62 | 31 | 14 | 17 | 1 | 0 |
| Oct 22 | Reserved | 6 | 200 | 108 | 55 | 37 | 1 | 0 |
| Nov 18 | Reserved | 1 | 107 | 104 | 2 | 1 | 0 | 0 |
| Nov 21 | Reserved | 2 | 55 | 34 | 12 | 9 | 0 | 0 |
| Nov 26 | Reserved | 2 | 380 | 80 | 23 | 277 | 10 | 35 |

On November 26, 13 B histories had no earlier accepted pulse in the
last second, 21 had none separate from B, and one had a separate
pulse without its own qualifying history. A second scan of the
accepted timestamps and delays reproduced these counts. No reserved
date reached 20 cases in two minutes. Missing marks cannot imply
silence. Prioritize independently tracked pairs with sustained
coverage and measured range to each receiver.

### Reconciliation with #74

The original iterator only counts “no A” when the backward scan
exhausts the list. Reaching the one-second limit exits without a
count. In October it printed two. Rechecking all 1,373 regular
histories finds **27** without an eligible A (14, 6, 7).
Subtract three possible copies, one return already underway and
78 missing returns as well, and 1,264 remain. The same issue hid
all 35 November exclusions. The added accounting does not change
the detector, the iterator, any prediction or the #74 verdict.
