# T-3114 · A shared-depth surface bound leaves all three short pairs

**The planned prediction failed.** Among 336 covered short pairs, 108 fit
a flat surface return at the reference buoy. Three pass the four separate
buoy budgets, and all three pass the new common-source bound at ±1 ms per
arrival. The bound also vetoes zero of 166 selected controls whose three
nonreference gaps were replaced by zero. These checks cannot validate
the path of any of the three pairs.

@SeiOkami with OpenAI Codex · 25 December 2026 ·
[#3114](https://github.com/DenisSergeevitch/whales2human/pull/3114) ·
[First plan](../../experiments/recheck-common-surface-source/plan.md) ·
[Replay](../../experiments/README.md#t-3114--common-surface-source-across-four-buoys)

## What the bound tests

[T-2905](https://github.com/DenisSergeevitch/whales2human/pull/2905)
asks whether a direct mark and its surface return could give each buoy
its observed gap. We use the same spent [T-1469](../current/s09-3of4-pace.md)
[S09](../../SOURCES.md#s09-whalesonic) tracked clicks and nearest supplied
geometry. The additional condition follows from the flat-mirror model.
For a shared source depth z, buoy depth h and direct-to-reflected excess
δ, the mean of the two path lengths is 2hz/δ. The mean path lengths at
two buoys can differ by at most the buoy baseline, and z must be at least
half the largest excess. If that lower bound and the interval for each
h/δ imply a range difference larger than the baseline, the orientation
fails. The comparison tolerates constant between-buoy offsets because it
uses only gaps measured on a single buoy at a time. The bound does not
construct a source position.

[T-2591](https://github.com/DenisSergeevitch/whales2human/pull/2591)
shows that one gap admits multiple source ranges. The four-buoy
constraint here uses a common depth rather than the bearing or elevation
contrasts on a compact array in
[T-2812](https://github.com/DenisSergeevitch/whales2human/pull/2812).
[T-2826](../current/canyon-ray.md) constrains a different family of paths
on a deep Gulf array.

## Three counterexamples to complete rejection

These are line numbers in the published TSVs, including their headers.
A positive margin is required for a veto. The maximum is over six
buoy pairs. The reverse orientation fails the original per-buoy budgets
in all three rows.

| Click table | Lines | UTC date | Track IDs | Mark gaps A, B, C, D (ms) | Nearest geometry (s away) | Largest lower bound minus baseline (m) |
| --- | --- | --- | --- | --- | ---: | ---: |
| Ordinary | 493, 1253 | 2023-12-24 | 37, 172 | 7.5, 0.5, 25.5, 0.5 | 38.239 | −241.490 (AB) |
| Zero-window | 4083, 4133 | 2024-01-02 | 890, 894 | 0.5, 27.5, 27.5, 0.5 | 68.890 | −218.035 (AB) |
| Zero-window | 4097, 4160 | 2024-01-02 | 890, 894 | 1.0, 27.0, 27.0, 0.5 | 3.835 | −236.979 (AB) |

The published timing allowance admits gaps down to zero at two buoys
for each of the three pairs. It leaves their mean paths weakly constrained.
Each primary witness also uses geometry measured seconds away from its
marks. The 108 reference-compatible pairs come from 40 segment-specific
track pairs. All 108 have different track IDs within a pair, and three
same-track opportunities already fail the reference check. Ordinary
table counts are 233 covered, 80 reference, 1 local and 1 linked.
Zero-window counts are 103, 28, 2 and 2.

| UTC date | Covered | Reference | Four local budgets | Linked bound | Reference after omitting date | Local and linked after omitting date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-07 | 5 | 0 | 0 | 0 | 108 | 3 |
| 2023-12-24 | 158 | 73 | 1 | 1 | 35 | 2 |
| 2023-12-29 | 56 | 0 | 0 | 0 | 108 | 3 |
| 2024-01-02 | 98 | 28 | 2 | 2 | 80 | 1 |
| 2024-01-04 | 14 | 6 | 0 | 0 | 102 | 3 |
| 2024-01-11 | 5 | 1 | 0 | 0 | 107 | 3 |

Of 15,301 exported marks, 1,786 lack complete arrivals. Thirteen
otherwise eligible pairs on 2023-12-11 have no matching geometry and
are omitted. The eight-date T-1469 panel also includes 2024-01-08, which
contributes no covered short pair. We report date omissions because
pairs reuse tracks and marks. The samples and published outcomes were
already used.

## Timing, geometry and planted controls

All timing and geometry cases use the same 336 covered pairs. Radii bound
independent position shifts of individual buoys, with the corresponding
depth and baseline envelopes from the plan.

| Timing allowance per mark (ms) | Geometry radius (m) | Reference | Four local budgets | Linked bound |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 28 | 0 | 0 |
| 0 | 1 | 85 | 2 | 0 |
| 0 | 5 | 176 | 31 | 30 |
| 1 | 0 | 108 | 3 | 3 |
| 1 | 1 | 128 | 6 | 6 |
| 1 | 5 | 198 | 49 | 49 |
| 3 | 0 | 164 | 22 | 22 |
| 3 | 1 | 182 | 39 | 39 |
| 3 | 5 | 261 | 73 | 73 |

At exact times and 5 m radius, one local pass has a zero-only range-excess
interval. The script skips the corresponding ratio comparisons. The
timing stresses are sensitivity settings rather than verified recording
errors. The only additional vetoes occur with no pick error and added
geometry allowance.

In all 277 geometries both source placements yield a reference gap
in (0, 40] ms. Zero centroid plants and 166 directly-below-reference
plants reach 25 ms, the original picker floor. All 166 selected true
returns pass. Replacing their three nonreference gaps with zero creates
166 splices that still pass both screens. The controls show that the
filter accepts chosen mirror returns and that these splices offer no
additional discrimination at the primary settings. Raw audio was
outside this comparison.

A separate script rebuilt opportunities using a sorted timestamp join
and checked the bound in higher-precision decimal arithmetic by cross
multiplication. It reproduced the exclusions, margins, control counts
and all nine timing/geometry totals.

## Next check

Use independently timed and ordinal-matched waveform arrivals on
continuous records, together with current buoy geometry and an
independent source-depth estimate. Evaluate a same-position fit or
falsification only after testing whether the reference picker can see
those reflections. The present outcome concerns the incremental veto
on selected hunting-click annotations. It does not estimate echo rate,
decide the number of sources, or test behavior or communication.
