# Preserving the second hydrophone pair produced more false tracks

**The directional prediction passed on these reused recordings.** With
equal weight per date, shifting C and D together produced **88.47 false
tracks per hour** versus **14.61** when shifted separately, a 6.06-fold
difference. The paired excess was **73.86 per hour** (95% date bootstrap
interval **12.32 to 147.89**). It stayed positive without 1995, without
the date with most groups, and in every other single-date omission.

Per 100 original tracks the corresponding means were **6.15 versus 0.88**
on the six dates with a denominator, a difference of **5.27** (95%
interval **1.67 to 10.39**). Each rate averages two shifts per arm.
These are counts relative to original output, not percentages of real
tracks known to be wrong.

[The control in #3125](https://github.com/DenisSergeevitch/whales2human/pull/3125)
understates the burden **for a null that preserves both pairs** on this
benchmark. A false track here joins channels that were deliberately
misaligned. The two times can contain the same whale, echoes or correlated
noise. These data cannot say how often the tracker joins two different
whales. Neither the discovery table nor the translation assessment changes.

## Counts and common exposure

The original, unmasked SL shift reproduces **16/1,274** (1.26%) on the
23 groups of #3125 and **1/75** (1.33%) on the two 1972 groups. Together
that is 17/1,349. The parent 1% ceiling failed and stays failed. The new
question is whether the shifted control depends on preserving C-D.

| Run | C and D offsets | Tracks before mask | Excluded | Retained | Clicks before | Clicks retained |
|---|---|---:|---:|---:|---:|---:|
| O | 0, 0 | 1,349 | 266 | 1,083 | 22,165 | 15,867 |
| SS | short, short | 70 | 8 | 62 | 666 | 580 |
| SL | short, long | 17 | 0 | 17 | 149 | 149 |
| LS | long, short | 10 | 0 | 10 | 81 | 81 |
| LL | long, long | 64 | 4 | 60 | 602 | 569 |

Each run retains 2,888.296225 of 3,096.285125 seconds (48.14 of 51.60
minutes). The mask removes 6.72% of time but 19.72% of original tracks.
Each arm has two runs, giving 122 versus 27 retained shifted tracks, or
61 versus 13.5 per run. Pooling time would give 76.03 versus 16.83 per
hour and pooling original tracks gives 5.63 versus 1.25 per 100. These
pooled summaries weight busy or long dates differently from the test.

| Date | Groups | Exposed s | O | SS | SL | LS | LL | Paired/h | Broken/h | Paired/100 | Broken/100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 06-Aug-1972 | 2 | 116.31 | 46 | 7 | 1 | 0 | 10 | 263.09 | 15.48 | 18.48 | 1.09 |
| 20-Mar-1984 | 2 | 70.78 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 21-Mar-1984 | 2 | 194.72 | 18 | 1 | 0 | 0 | 0 | 9.24 | 0 | 2.78 | 0 |
| 15-Oct-1990 | 1 | 398.47 | 155 | 0 | 0 | 0 | 5 | 22.59 | 0 | 1.61 | 0 |
| 19-Oct-1990 | 6 | 589.98 | 731 | 40 | 11 | 8 | 38 | 237.97 | 57.97 | 5.34 | 1.30 |
| 22-Oct-1990 | 7 | 437.51 | 121 | 14 | 5 | 2 | 7 | 86.40 | 28.80 | 8.68 | 2.89 |
| 27-Apr-1995 | 5 | 1080.53 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | undefined | undefined |

Five dates show an excess, two tie at zero. The long hum-prone 1995
recordings yield no original track even before masking. They contribute a
zero to both hourly means and are omitted only from the per-100 calculation.
Zero output is not evidence of silence. On group `s90046f` the paired
cells retain 20 and 15 tracks versus zero in either broken cell. In
`s90043a`, only LL contributes (five tracks). The two offsets do not
guarantee comparable effects on an individual recording.

## How much depends on a single date?

Each entry is the equal-date mean of paired minus broken rates with the
two-sided 95% date bootstrap interval in brackets. The [calculator](summary.py)
weights each unordered resample by its number of orderings, exactly
covering all 823,543 ordered draws for seven dates. No clicks, tracks,
channels or shifted copies count as independent observations.

| Date omitted | Extra tracks per hour | Extra tracks per 100 originals |
|---|---:|---:|
| None | +73.86 [12.32, 147.89] | +5.27 [1.67, 10.39] |
| 06-Aug-1972 | +44.91 [5.31, 101.14] | +2.84 [1.13, 4.60] |
| 20-Mar-1984 | +86.17 [16.45, 165.04] | +6.32 [2.56, 12.05] |
| 21-Mar-1984 | +84.63 [13.36, 165.04] | +5.76 [1.45, 11.91] |
| 15-Oct-1990 | +82.41 [11.14, 163.41] | +6.00 [1.71, 12.05] |
| 19-Oct-1990 (most originals) | +56.17 [5.31, 134.95] | +5.51 [1.20, 11.59] |
| 22-Oct-1990 (most groups) | +76.57 [5.31, 159.11] | +5.16 [1.13, 11.55] |
| 27-Apr-1995 (longest) | +86.17 [16.45, 165.04] | +5.27 [1.67, 10.39] |
| 27-Apr-1995 and 22-Oct-1990 | +91.89 [8.21, 186.42] | +5.16 [1.13, 11.55] |

The biggest hourly contribution comes from less than two minutes in
1972. Removing it leaves a positive contrast. These are empirical
intervals on seven spent dates, with two zero differences and no negative
date to resample. They do not quantify uncertainty over arbitrary shift
choices, independent encounters or whale identities.

## Interpretation and next test

Matching marginal shifts controls which sections of C and D are moved by
each offset. Together they retain shared pulses, dropouts, echoes and
noise as well as click timing. The chosen reference stayed the same
across the five runs in every group. This rules out a change of reference
as the explanation here. It does not isolate whale clicks from common
backgrounds or nonlinear interactions in the detector and track ranking.

Use both nulls when evaluating this tracker. For a direct test of mistaken
identity, score independently localized simultaneous sources on new
synchronized recordings. Count wrong joins and refusals separately, as
suggested by [the fourth-channel check](../../theories/current/id-masterpeak.md)
and [the cross-pair study](../../theories/failed/watkins-track-crosscheck.md).

## What was measured

The tracker combines relative arrival times at four hydrophones into
sequences of at least five clicks. On every run A and B retain their
timing. In SS and LL, C and D move together. In SL and LS they move by
different amounts. Each channel sees the same two offsets in each arm,
so a difference cannot be explained by one channel simply getting a
different distribution of offsets. S is +23.137 s and L is +47.319 s,
applied after filtering, modulo the group's length. O is unshifted.

The [frozen plan](plan.md) (commit `7a015bf4e`) predates the new scores.
The [parent executable](https://github.com/antonakulov/whales2human/blob/247799d6bc4c304267310b596bbdf82bbf53073d/experiments/watkins-joint4-tracker/joint4_bench.py)
defines the tracker, including two details that mattered in the parent's
plan-only recount. The reference can be any of four channels. Two nearby
delay tuples from one other click can supply support. We verified the
[four extracted functions](frozen.py) byte for byte against that file and
pinned the original [filter and detector](../watkins-masters/separate.py).
No parameter fitting or reference fixing. No group was screened out by
the parent's pair trust test.

[Group counts](counts.csv) give the reference, samples, exposed samples,
tracks and clicks before and after masking. Each cell runs on the complete
record. A track is discarded if its first-to-last reference span touches
either 2.1 s guard on each side of a possible wrap, even when the track
has no click inside the guard. The same rule applies to O. This avoids
slicing tracks or resetting the tracker. Long tracks are more likely to
intersect a guard. Global decisions can still depend on excluded audio.
Hours measure available recording time after masking, including hum and
quiet intervals. The denominator for rates per 100 is the number of
retained original tracks, which can itself contain errors.

## Provenance and replay

William A. Watkins and colleagues recorded the audio. WHOI and the New
Bedford Whaling Museum curate the [Watkins Marine Mammal Sound Database,
S63W](../../SOURCES.md#s63w-watkins-database), described by
[Sayigh et al. (2016)](https://doi.org/10.1121/2.0000358).
Use the [wmmsdb archive copy](https://archive.org/details/wmmsdb) for
personal and academic research only. No sound or catalogue records are
redistributed. [Group order](groups.txt) and [SHA-256 pins](inputs.sha256)
are the evaluation subset of #3125 at `247799d6b`. Input columns are
parent cohort, group, date, tape and four ordered file stems. The label
`fresh_1972` is inherited. **All seven dates are reused.** The 23 groups
from [#3021](../../theories/failed/watkins-s63w-waveform-validation.md)
and two from 1972 are exactly the parent's evaluation set. The 14
development groups remain excluded. No independent master, annotation,
animal identity, physical source label or behavioral outcome enters.

@antonakulov with OpenAI Codex, 27 December 2026. Codex prepared the plan,
replay, separate implementation, checks and report. Both runs used local
read-only files. Tested with Python 3.13.15, NumPy 2.5.5, SciPy 1.18.1
and SoundFile 0.14.0. From the repository root, set D to the external
directory containing the 100 verified FLACs. The commands require no
network access. Use fewer workers if memory is limited.

```sh
set -eu
E=experiments/watkins-paired-shift-audit
OUT=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB "$E/checks.py"
python3 -IB "$E/audit.py" "$D" --workers 4 > "$OUT/main.csv"
python3 -IB "$E/recount.py" "$D" --workers 4 > "$OUT/recount.csv"
cmp "$OUT/main.csv" "$OUT/recount.csv"
cmp "$OUT/main.csv" "$E/counts.csv"
python3 -IB "$E/summary.py" "$OUT/main.csv"
```

[Recount](recount.py) verifies the hashes and decodes the FLACs again.
It uses a separate detector and tracker implementation, including a
range tree for tuple support, array slicing for shifts and a Boolean
sample mask. It reads no result files and imports neither [the main
program](audit.py) nor its tracker or detector. This checks implementation
on identical data. It shares the specification and numerical libraries
and is neither a blind review nor biological replication.

The two CSVs were byte-identical for **125/125 group-condition rows**,
including reference choice, exposure, track and click totals before and
after masking. All 100 hashes matched in each implementation. The three
[offline checks](checks.py) passed. Direct enumeration of ordered date
draws also reproduced all reported intervals. No rule changed after
scoring.
