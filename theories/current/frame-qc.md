# Which rotations should trigger a check of the tag frame?

**T-904 · [#904](https://github.com/DenisSergeevitch/whales2human/pull/904) · Measurement audit · @weals-theater with OpenAI Codex.**
We can recover the rotation applied during processing of [S06](../../SOURCES.md#s06-depth-and-posture).
Its physical cause is unresolved. On the later panel, a persistence check
detected 380/384 abrupt 20° rotations inserted on quiet data. Spreading the
same rotation over four one-second bins gave **1/384** at the same 15° cutoff. Near sharp motion, a paired follow-up
found only **5 new flags in 963 copies**. A quiet output cannot clear a turn.

## What is observable

[Johnson](../../SOURCES.md#s18-tag-fields) and the
[Biologging Tools Project](../../SOURCES.md#s90m-orientation-methods) distinguish
tag-frame acceleration and magnetic field (A, M) from their converted versions
(Aw, Mw). The tag axes are forward, right, up (left-handed). We use a numerical orthonormal
basis F from the two vectors, as in the [plan](../../experiments/frame-qc/plan.md).
The rotation C = F(Aw,Mw) F(A,M)ᵀ maps tag coordinates to published body
coordinates. Check both vector residuals and reject nearly collinear pairs.
Each converted pair is derived from the same instrument.

For a fixed C, body motion rotates the two frames together. The amount of
rotation of the triad over an interval is then invariant to which frame we use.
A change in C establishes a change of conversion. It might be a fitted or
interpolated correction. It cannot date a mechanical slip. If a mount changes
and the old C stays in use, this diagnostic misses it. For example, on a
level, constant-depth stretch, a yaw rotation of the tag about gravity and
the same yaw of a rigidly tagged body can give identical A, M and p. A
second copy of those channels calculated with the old C adds no information.
The [synthetic unit test](../../experiments/frame-qc/tests.py) constructs this case.

All 27 sw* files have the nine fields in the [inventory](../../experiments/frame-qc/tables/recordings.csv).
None includes an attachment log, OTAB, quality mask or verified sharp-turn labels.
The archive description gives 23 deployments and 16 whales. We count files and
dates and make no one-file-one-animal assumption. File seconds from sample
zero are sufficient here. The study uses no sound, identities or cross-tag clocks.

## A change can disappear between endpoints

At a one-second grid, no usable adjacent pair changed C by ≥1° in either
panel. The [additional slow-change check](../../experiments/frame-qc/drift-plan.md)
was specified after early inspection and before later scoring. In 5/16 early
and **6/11 later** files C moved over 1° from its first valid value.
There were [41 and 19 continuous stretches](../../experiments/frame-qc/tables/runs.csv)
of ≥10 successive changes >0.01° each. Gaps can split a stretch. The audit
includes the surface and all complete seconds before the release cut. These
counts are processing intervals. No count of physical incidents follows.

On sw16_133a from 17,084 to 20,187 file seconds, C ended only **1.87°**
from its starting orientation. At 19,546 s it was **179.50°** away.
See the [subsampled path](../../experiments/frame-qc/tables/example_path.csv).
This is an excursion in the applied matrix. A path length of 358.69° does
not establish a complete revolution of either the instrument or its wearer.

A separate [submerged comparison](../../experiments/frame-qc/tables/impact.csv)
uses first samples of seconds inside complete tiles at ≥10 m. When C varies
by >0.5° within a tile, how often does using converted instead of tag triads
change a net rotation magnitude by at least 1°?

| Separation | Early, varying C | Later, varying C | Early / later, remaining tiles |
|---|---:|---:|---:|
| 10 s, three pairs per tile | 5/1,431 | 0/396 | 0/22,872 and 0/12,219 |
| 39 s, one pair per tile | 37/477 | 15/132 | 0/7,624 and 0/4,073 |

On sw16_133a 18,640→18,679 s, 70.98° in tag coordinates became 73.81°
after conversion, a 2.83° difference. The largest 10 s difference was
1.106° early and 0.728° later. These are full sensor-triad comparisons.
Neither is an error estimate for heading or proof that a correction is wrong.
The difference is bounded by the change in C, which explains the small
values by construction when C is nearly constant. A separate SVD fit agrees
with the triad map to <0.000004° on tested seconds.

## The blind check

We used 16 complete early files and held all 11 later files apart, seven
dates per panel. These dates were already used in the project. This is a
within-archive QC check, with no new biological sample. The 40 s windows
do not overlap. Discard the first 40 s, partial tails and post-cut time.
Of 12,496 / 8,542 complete windows, exclude in order 1 / 5 with missing
values, 4,258 / 4,310 shallow, 136 / 22 with poor geometry, zero with failed
conversion fit, 477 / 132 with variable C, zero bad second summaries.
That leaves 7,624 / 4,073. No confirmed tag-off times were supplied. We
applied the nine W02 release buffers as precautions.

Only A and M enter either score. Look at the 21 integer boundaries from
10 through 30 s in each tile. J is the orientation jump between two two-second
means. P also requires two four-second blocks on **each** side to agree
within 6° and every cross-side angle to reach the cutoff. Thus P ≤ J by
construction. The question is how much synthetic sensitivity survives that
restriction. P needs up to nine seconds of future data and cannot support a
real-time prediction. This scan leaves gaps between tile centres.

A sharp control is a ≥30° forward-axis change in 6 s from head and pitch.
For a stronger subset, depth must reverse by ≥2 m each way over five seconds
per side with ≥3 consistent steps per leg. Pressure independently supports
vertical motion, never attachment stability. Counts on intact windows
are **apparent false alarms under a no-insertion control**. An actual slip
could coexist with a turn.

On copies of quiet windows (one-second triads within 8° of the first, no sharp
turn), rotate both vectors by one Q from a hidden boundary onward. Three axes
per base, alternating signs, unmodified time, depth, body channels and motion.
The rotation is constant within seconds, so applying it to means is exact.
The four-second ramp uses 1/8, 3/8, 5/8 and 7/8 of the angle in the four
transition bins. The step and ramp persist to the end of the copy.
The [code](../../experiments/frame-qc/audit.py) checks orthogonality through
the Gram matrix, determinant, inverse and both conversion scenarios. The
corrected C becomes C Qᵀ. Recomputing body vectors under the stale C leaves
that map unchanged. Copies do not model attachment dynamics or impact.

| At the frozen 15° cutoff | Early J | Early P | Later J | Later P |
|---|---:|---:|---:|---:|
| 20° step on quiet windows, hit within 2 s | 645/645 | 621/645 | 381/384 | 380/384 |
| Same rotation over four seconds | 4/645 | 3/645 | 1/384 | 1/384 |
| Quiet originals, any flag | 0/215 | 0/215 | 0/128 | 0/128 |
| Sharp originals, any flag | 1,408/1,448 | 24/1,448 | 650/669 | 6/669 |
| Of those, pressure reversals | 55/55 | 0/55 | 17/17 | 0/17 |
| 20° step in sharp windows | 4,156/4,344 | 49/4,344 | 1,929/2,007 | 24/2,007 |

Only 20 early and four later P flags lay within 2 s of a qualifying sharp
centre. Reversals span seven and six dates. Zero flags on 17 cases leaves
uncertainty. A bootstrap of all-zero dates cannot resolve it.

The planned point targets passed on both panels. Giving each date equal
weight, stable-step recovery was 96.12% / **94.70%** (later 95% date
bootstrap 85.18–99.86%, omission range 93.82–99.37%). Sharp flags fell
from 97.34% to 1.73% and from 96.95% to **0.78%** (later bootstrap
0.26–1.32%, omission 0.60–0.90%). The later paired reduction was 96.18
percentage points (95% bootstrap 95.13–97.17). Seven dates are sparse,
possibly sharing individuals. Only 128/4,073 later windows were quiet. Three
dates have just one each, two files have none. The 124/128 bases with all
three axes detected and four with two hits give 380/384. A missed z step
on sw16_103a at 18,172 s scored 14.695°, leaving 2/3 that day. This is
why the pooled fraction is higher than the date mean.

| Later P cutoff | 20° abrupt /384 | 20° ramp /384 | Flags /669 sharp originals |
|---|---:|---:|---:|
| 5° | 384 | 384 | 38 |
| 10° | 384 | 242 | 17 |
| 15° | 380 | 1 | 6 |
| 20° | 109 | 0 | 4 |
| 25° | 0 | 0 | 4 |
| 30° | 0 | 0 | 2 |

At 5° all 384 ramps register, at the cost of 38 sharp-window alerts compared
with six at 15°. No cutoff was selected on later outcomes.
[Thresholds, both panels](../../experiments/frame-qc/tables/thresholds.csv) ·
[By date](../../experiments/frame-qc/tables/dates.csv) ·
[All 20° quiet misses](../../experiments/frame-qc/tables/misses.csv).

### Why a turn is the wrong time to trust this filter

A [post-score pairing](../../experiments/frame-qc/tables/paired.csv) compares
the identical ±2 s search on each untouched original. The planned sharp-tile
injection need not land on the turn itself. Restrict to boundaries within
2 s of a sharp centre. Of 963 later copies from 321 tiles, P fired on eight,
including three already flagged on the original. **Five new flags** remained.
J fired on 948, including 888 already flagged. In the early panel P added
four and removed four in 1,962 copies. This is descriptive, using the same
data. Different axes on one window share their unmodified control.

On sw16_133a at 22,266 s, P reached 159.64° on the original. All three
20° insertions at 22,265 s also registered. None added a flag. On sw15_091b
at 28,901 s the forward axis changed 99.95°, depth moved +2.79 then −2.92 m,
J reached 55.43° and P stayed zero. [Examples](../../experiments/frame-qc/tables/examples.csv)
are locators for review, without slip labels.

## Next test

For each future motion endpoint log the maximum excursion of C within its
window, possible release, missing samples and whether results survive a
fixed-conversion sensitivity check. Send persistent steps for review. Avoid
automatic corrections or exclusion. Preserve the original analysis.

Collect new whole deployments with synchronized video or a separate rigid
reference, independently observed quiet attachment, slips and turns with
and without concurrent slips. Keep the calibration table, sensor validity,
time uncertainty and observer disagreement in the [validation schema](../../experiments/frame-qc/validation.csv).
Blind raters to flags. Freeze event matching and scan continuously. Report
event recall by magnitude and duration, false flags per verified stable hour,
turn-specific errors, timing error, coverage and abstentions by deployment.
Recomputing the released frame from the same sensors cannot supply those labels.

[Commands and provenance](../../experiments/frame-qc/README.md) · [Source credits](../../SOURCES.md#s06-depth-and-posture)
