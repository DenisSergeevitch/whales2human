# The two extreme filters can agree and miss both signs

[T-3850](https://github.com/DenisSergeevitch/whales2human/pull/3850)
· @Serouce · 27 December 2026 · [Open measurement question](../../theories/current/listener-rounding.md)

**The pooled one-minute result survives every choice at two rounded
cutoffs. A single direction can still show either sign.** This checks
the [slow-click result](../../discoveries/slow-click-listeners.md) on
the same 2022 and 2024 files. [#3831](https://github.com/DenisSergeevitch/whales2human/pull/3831)
moved the angular grid. This time it stays fixed.

[First plan](plan.md) · [Further checks](checks-plan.md) ·
[Exploratory diagnostics](diagnostics-plan.md) · [Proof](proof.md) ·
[Output](result.txt) · [Verification](verify.txt) · [Sound](sound.txt)

## One recording explains the problem

In AMAR511 on 6 May 2022 at 13:21:10 UTC, look at 39°. The bins
starting at 245 and 320 seconds, on either side of the 305 s split,
have one certain peak each. Two more peaks have loudness printed
as 11.8, exactly the cutoff.
One is at 249.621 s and the other at 320.562 s. A bin is active
with two or more peaks. Hold the other seven uncertain peaks out.

| Allow the earlier peak | Allow the later peak | Active bins before | After | After − before |
|---|---|---:|---:|---:|
| No | No | 1 | 1 | 0 |
| Yes | No | 2 | 1 | −1 |
| No | Yes | 1 | 2 | +1 |
| Yes | Yes | 2 | 2 | 0 |

All 512 choices in that recording give the same 39° centre. The
other seven decisions cannot change these active bins. Thus comparing
just two uniform filters would miss **both** signs. The printed
listener row has one active bin on each side. Neither hypothetical
sign is a new observation of an animal.

## The pooled result

The [individual peak tables](../../tools/whale-minutes.md) round
loudness to tenths and correlation to hundredths. A printed 11.8
or 0.40 can hide a value above the respective strict cutoff. Among
254,496 peaks that survive the fixed screens and can pass both
scalar filters, 5,524 can go either way. A choice holds throughout
its file. Re-select
directions from scratch and compare the 12 bins before each start
with the next 12. N counts start–direction pairs, D sums after minus
before active bins. The score is 100 D/(12 N) percentage points.

| Comparison across 470 files and 512 starts | N | D | Change | Whole-week limits |
|---|---:|---:|---:|---:|
| Printed [T-2038](../slow-listeners/test.txt) | 1,047 | −125 | −0.995 | −2.713 to +0.481 |
| Admit none of the uncertain peaks | 1,038 | −135 | −1.084 | −2.802 to +0.391 |
| Admit all of them | 1,050 | −136 | −1.079 | −2.720 to +0.361 |
| Lowest attainable point | 1,042 | −199 | −1.591 | −3.281 to −0.140 |
| Highest attainable point | 1,046 | −72 | −0.574 | −2.240 to +0.859 |

The **outermost interval endpoints** over all fillings are −3.281
and +0.879 points. Separate fixed fillings attain them. The highest
point does not produce the highest upper limit. Enumerating all
3,072 possible vectors of weekly N verified every draw bound. There
are 54 or 55 contributing weeks. Omitting week 2849, the earlier
of two with 81 printed pairs, leaves endpoints −3.568 and +0.726.
All clear the original small-change rule of ±4 points, 300 pairs
and 12 weeks. The intervals allow zero.

In a supplementary calculation without simulation error, the
largest possible share of whole-week resamples reaching −4 or
lower was 0.330282%. The share reaching +4 or higher never
exceeded 0.000000190%. Both are below 2.5%. These are exact
counts under the [resampling law](proof.md#exact-weekly-tails)
reported with rounding. They do not measure the likelihood of
particular peak assignments.

## Local changes and the six original recordings

A fresh direction within 6° existed for 1,037 of 1,047 printed
cases at the strict reconstruction and for 1,036 under every
choice. Three cases admit opposite signs at an identical centre.
Two file–starts admit opposite totals across all fresh directions.

| UTC file start | Centre | Split | D with none / all | Cheapest masks for negative / positive |
|---|---:|---:|---:|---:|
| 2022-05-06 13:21:10 | 39° | 305 s | 0 / 0 | 64 / 128 |
| 2022-10-17 06:21:10 | 172° | 210 s | +1 / −1 | 5 / 0 |
| 2024-08-17 23:21:24 | 5° | 385 s | 0 / −1 | 131072 / 4194304 |

Only October reverses an already strict sign from the no-optional
baseline. Mask 5 admits peaks at 162.463 and 207.437 s and changes
+1 to −1. No single admission does it. **The actual scalar choices
give zero.** The first peak had loudness 11.7767, below the cutoff.
The second had correlation 0.40413, above it. Other actual admissions
do not change this comparison.

In six files selected in the previous audit, all 5,745 peak rows
match [the recordings](sound.txt) on seconds and the five rounded
fields. Restoring the true scalar choices with frozen geometry gives
the printed file totals in all six. Selection was by earlier outcome.
These checks cannot estimate prevalence.

## Where a decision is fragile

The following annual minima are **exploratory**. Cost starts at
the strict reconstruction and counts additional admitted peaks.
A different cost, reference or detector can give another answer.

* **2024.** D starts at −16. Its range is −51 to +6. It takes 17
  admissions in 15 files to reach +1. With 16 or fewer the best is
  zero. Each file's total gain from its own baseline is at most its
  number of admissions. This bound is relative to baseline only.
  On 11 July at 20:41:24 UTC the first two optional peaks together
  add two units even though neither alone increases D. The positive
  witness is +0.018 points (−2.258 to +1.771). Changing the sign
  does not overturn the four-point decision.
* **2022.** D stays negative, from −148 to −78. With none admitted,
  the lower endpoint is −4.086. With all it is −3.870. Three
  admissions suffice for −3.994 in the original 4,000 draws.
  All 752 cheaper weekly combinations fail. The same three-admission
  change flips the decision in only 15 of 100 further seeds.
  At one million draws both versions fail. The exact lower tail
  moves from 3.083% to 2.754%, still above 2.5%.
* **2022 without random draws.** A different set of five admissions
  brings the exact lower tail to 2.4934%. The best attainable with
  four or fewer is 2.5824%, still above 2.5%. The search excluded
  5,746 remaining combinations costing zero to
  four after removing dominated weekly choices. This is a different
  diagnostic from the frozen 4,000-draw decision. The two minima
  should not be interchanged.

## What would help a replay?

Knowing the two-filter decision for **148 peaks in 101 files**
determines every file's (N,D) in this model. The accepted centres
and 24 activity bits per start need 179 decisions in 112 files.
Each is necessary for a fixed list of individual lookups, certified
by a pair of fillings differing in that bit alone. A future export
could simply retain the detector's admission flag before rounding.

Even allowing all these choices, 10 files cannot reproduce the
printed (N,D) and 31 cannot reproduce the full centres and activity
words. With no optional peaks those numbers are 69 and 99. We kept
every file. Other precision differences remain, including rounded
vector components and caller bearings. This is a conditional audit
of the reconstruction. It cannot bound those errors, correct
[masking](../../tools/known-faults.csv), establish physically possible
waveforms, or identify an individual recipient.

## Replay

Use a checkout containing the parent experiments, Python 3.11+,
NumPy and DuckDB. Tested on Python 3.14.5, NumPy 2.4.6 and DuckDB
2.0.1. Keep assertions enabled. The main check needs just the two
[release files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
`2022.parquet` and `2024.parquet` in an external directory.
From this folder, with `PEAKS` set to its absolute path, run

```sh
d=$(mktemp -d)
python3 -I test_rounding.py
python3 -I verify.py "$PEAKS" > "$d/verify.txt"
python3 -I run.py "$PEAKS" > "$d/result.txt"
diff -u verify.txt "$d/verify.txt"
diff -u result.txt "$d/result.txt"
python3 -I lookups.py "$PEAKS" > "$d/queries.csv"
```

[Inputs](inputs.sha256) are checked before scoring. The verifier
checks all 1,264 boxes and additionally brute-forces 11,267 masks
in 217 small files. The final command writes 179 derived keys and
witness pairs locally. In each file, order eligible optional peaks
by second. Bit zero is the earliest. A set bit means admit. The
CSV gives both masks in decimal and marks the subset needed for N,D.

The optional sound check uses SciPy 1.18.1, Numba 0.68.1 and
SoundFile 0.14.0. Put the six files in the [plan](plan.md)
in `AUDIO`, with the original basenames in the
[sound manifest](../slow-listeners/sha256.csv). Run
`python3 -I sound.py "$PEAKS" "$AUDIO" > "$d/sound.txt"`
and `diff -u sound.txt "$d/sound.txt"`. No hand-tuned peaks.

## Credit and scope

University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
[NOAA NCEI](https://catalog.data.gov/dataset/acoustic-and-environmental-observation-network-in-the-northwest-atlantic-aeon-2021-2026),
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks).
Reused locally on 27 December 2026. Terms unclear, attribution
requested, no warranty. No recordings or source tables redistributed.

@yesetsissenov located the archive. @abarsegov developed the detector
and original tables. @lemonleks released the individual peaks.
@ivan-magda checked [selection](../slow-silence-selection/marks.md).
@sergey-nechaev contributed the earlier [angular projection](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).
See the [question guide](../../theories/current/slow-click-summary.md)
for the earlier results and competing explanations.

@Serouce owns this contribution. Codex designed, implemented and
tested the audit. Terra independently reconstructed the published,
strict and all-admitted baselines from the plan and source files.
