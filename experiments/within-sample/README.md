# T-4282 · Can a sensor tell which click belongs where inside a sample interval?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short explanation](../../theories/failed/within-sample.md) ·
[First plan](plan.md) · [Scores](score.txt) · [Method](method.md) ·
[Phase follow-up](phase-plan.md) · [Clock follow-up](offset-plan.md)

**Acceleration missed the forecast.** It chose the listed fractions
54.977% of the time against 50.007% shifted. The thresholds were
55% and a five-point advantage. A pulse planted only at the nearest
whole sample scored 100% in the same comparison. Holding the nearest
sample fixed reduced acceleration to 52.139% and the planted pulse
to 49.785%.

The magnetic channel on the same mount reached 59.180%, dropping
to 53.665% with nearest samples held fixed. This is a measurement
diagnostic on reused data. A large score on the first task alone
cannot establish that a tag resolved click times continuously.

## What was held fixed?

[@gulldan in T-2648](../../discoveries/click-imprint.md) recovered
gap order against reversal in 65.26% of search blocks, with
63.51% on the magnetic control. [@ivanbaluta in #4268](https://github.com/DenisSergeevitch/whales2human/pull/4268)
found 62.54% against substitutes keeping pace in three sections.
[#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
and [#4287](https://github.com/DenisSergeevitch/whales2human/pull/4287)
addressed tag choice. [T-3557](../../theories/failed/clicks-without-direction.md)
and [#4235](https://github.com/DenisSergeevitch/whales2human/pull/4235)
tested changes of orientation. Here there is no tag choice,
rotation model or response prediction. See also the
[movement and hunting guide](../../theories/current/listener-summary.md).

Use the same 12 tag views on nine dates as the T-2648 order
comparison. There are 2,005 early calibration blocks and 2,445 late
48-click blocks, separated at each view's wear midpoint with a
60 s guard on each side. All schedules fit in the wear interval
trimmed by 48 seconds at both ends. Segmentation on exact decimal
times and on the earlier binary64 convention agreed on all
[retained blocks](panel.txt).

Write each click time in native samples as n + f with n integer
and 0 ≤ f < 1. Keep **every n** and also the **complete list of
fractions** in each third. Compare the listed placement with 15
alternatives, moving the fractions circularly by one through 15
places within each third of 16. The stricter comparison moves
them only among positions in the same half of that sample. This
also fixes the nearest sample, rounding up at ties.

In 1,760,400 individual position comparisons the first procedure
moves 875,124 to another nearest sample and the stricter procedure
moves none. The mean absolute displacements are 0.332 and 0.151
native samples respectively. The two comparisons thus differ in
difficulty as well as what they preserve.

## Primary results

Use T-2648's signed score on the native three-axis second
differences with weights fitted within each view on earlier
blocks. Each later comparison gives one point for a listed win,
half for a tie. Average rotations within block, blocks within
view, views within date and dates equally. Shift **both** contenders
by ±16 seconds and average those two results. This moves the windows
by whole samples for both 10 and 12.5 Hz. The [full scores](score.txt)
give raw votes and per-date rates. Raw pooled votes weight longer
records more and can change the verdict.

| Signal and preserved timing | Listed % | Shifted % | Lift in points | Lift after dropping one date | Positive dates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Acceleration, cells | 54.977 | 50.007 | 4.970 | 3.993 to 5.711 | 8/9 |
| Acceleration, cells and nearest | 52.139 | 50.370 | 1.770 | 1.228 to 2.381 | 7/9 |
| Magnetic, cells | 59.180 | 49.828 | 9.352 | 6.242 to 10.762 | 8/9 |
| Magnetic, cells and nearest | 53.665 | 49.705 | 3.960 | 2.736 to 4.523 | 8/9 |

The primary misses both margins before rounding. After a date
omission accuracy can fall to 54.015%. Merge the two final dates
and the lift is still 4.884 points. The magnetic comparison
exceeds the first margins, with a large concentration of its
advantage in the last four dates. The magnetic channel shares
the mount. This was a diagnostic and cannot rescue the
acceleration forecast. Neither sensor meets the stricter margins.

Some substitute gaps can leave the search-train band. Keeping
only in-band comparisons leaves 35,512 of 36,675 comparisons
in 2,441 blocks in the first version. Acceleration gives 54.785%
against 49.984%. For the stricter version 36,636 comparisons in
all 2,445 blocks remain. The large numbers of related votes are
not independent encounters.

## Detection controls

Before scoring the sensors we ran all comparisons on synthetic
three-axis noise with exactly the same marked times. Add amplitude
two on the first axis at each mark in selected blocks, with the
placements below. The same noise is used in each arm. These
arbitrary injections check discrimination at one strength.

| Synthetic signal | Cells only % | Also nearest % |
| --- | ---: | ---: |
| Noise | 51.507 | 50.993 |
| Pulse at left sample | 48.952 | 49.270 |
| Pulse at nearest sample | 100.000 | 49.785 |
| Pulse split linearly across neighbors | 99.888 | 88.260 |

Both [control gates](control.txt) passed. This makes the primary
miss interpretable as a failed prediction of this discriminator.
It does not rule out a smaller timing signal.

## Follow-up after the primary scores

A fixed offset between the clocks changes which sample is nearest.
Up to an integer shift this sample is n + 1[f ≥ θ] for some unknown
threshold θ. A sensor responding only to that rounded assignment
can then distinguish fractions that straddle θ even when both
belong to the same half at the nominal midpoint.

Keep both ends of each third fixed. Use every possible permutation
of the 14 interior fractions within each side of θ. In 2,104 late
blocks every such permutation preserves the gap selection band.
This leaves 88,368 movable positions. Using the same fitted
weights, measure the listed score minus the mean over the
permutations, after subtracting the ±16 s controls. These are
**score units per movable position**, with zero indicating a tie.
See [the exact finite calculation](method.md) and [phase results](phase.txt).

| Allowed phase uncertainty | Acceleration | Magnetic |
| --- | ---: | ---: |
| Nominal nearest sample | 0.00643 | 0.02814 |
| Worst common time offset across rates | 0.00108 | 0.02017 |
| Worst separate offset per rate | −0.00076 | 0.01620 |
| Worst separate offset per view | −0.01566 | −0.00338 |

The magnetic contrast stays positive under any one common time
offset, including after dropping one date. It can change sign under
separate offsets for different views. On a whole-millisecond grid,
the first per-view budget permitting a nonpositive aggregate is
**±1 ms for acceleration and ±17 ms for the magnetic channel**.
[All offset checks](offset.txt) include date deletion ranges.
The offset decides which assignments are preserved in this
comparison. It neither shifts the sensor windows nor estimates
the true clock error.

In the [extra synthetic control](offset-control.txt) a pulse only
at the rounded sample with threshold 0.37 scores 0.57005 above
alternatives that preserve the nominal midpoint. Preserving its
actual threshold brings that to −0.00775. The worst per-view
contrast for a genuinely split pulse remains 0.34115. These
checks show why a single convenient rounding convention can be
misleading. An adversarial choice for each view can also exploit
chance variation. The calculations do not identify a quantizer
or explain all possible magnetic effects.

## Replay

Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2. One BLAS thread.
Set `root` to a checkout containing the pinned
[order schedule](../click-imprint/order.py),
[wear bounds](../behaviour-labels/deployments.csv) and
[manifest](../behaviour-labels/inputs.sha256). The code can
read these files from local git objects in a sparse checkout.
Set `table` to the local S429C clall.txt and `folder` to the
directory of S06 MAT files. See [versions and digests](plan.md#inputs-and-split).

* Credit the Dominica Sperm Whale Project and the tag and annotation
  teams. Jacobs et al. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0, [paper](https://doi.org/10.1242/jeb.246442).
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  via Tiago A. Marques at [f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377).
  Separate terms unclear, local use only. [S1821W wear estimates](../../SOURCES.md#s1821w-wear-estimates)
  by @yesetsissenov. No times, identifiers, individual readings
  or raw marks redistributed.

```sh
python -I -B experiments/within-sample/panel.py "$table" --root "$root"
python -I -B experiments/within-sample/verify.py
python -I -B experiments/within-sample/score.py "$table" --root "$root"
python -I -B experiments/within-sample/score.py "$table" "$folder" --root "$root"
python -I -B experiments/within-sample/verify.py "$table" "$folder" --root "$root"
python -I -B experiments/within-sample/phase.py "$table" --root "$root"
python -I -B experiments/within-sample/phase.py "$table" "$folder" --root "$root"
python -I -B experiments/within-sample/offset.py "$table" --root "$root"
python -I -B experiments/within-sample/offset.py "$table" "$folder" --root "$root"
```

[panel.py](panel.py) checks versions and splits.
[score.py](score.py) implements the original plan.
[verify.py](verify.py) independently reconstructs the schedule,
fits and both main comparisons. All [440,100 votes](verify.txt)
for the unshifted and ±16 s tasks agree. [phase.py](phase.py)
and [offset.py](offset.py) implement the two post hoc checks,
including small enumerated examples, direct comparisons and
opposite sweeps of the same phases.

Neither outcome establishes identity, transmission from one
animal to another or voluntary movement. Calibration, filtering,
electrical pickup, mechanical motion and rhythm-dependent timing
remain alternatives. A stronger measurement would synchronize
independent high-rate motion and acoustic recordings and verify
which clicks came from the wearer.
