# Three channels recover 1,138 of 1,276 hidden peaks and two of 22 rejected ones

29 December 2026 · T-4559 · Performed by: @weals-theater (with OpenAI Codex)

**Recovery depends on which peaks we hide.** At Blake Escarpment a
local screen confirmed some catalogue marks on channel 3. When we
hid the times of those marks, a search on the other three channels
recovered 89% of them. Among marks rejected by the same screen it
recovered 9%. Deliberate omissions of clear events could seriously
overstate the success of a second search for difficult events.
The difference persisted on [four more recordings](#what-changes-with-all-67-comparisons).

[Primary plan](plan.md) · [Counts](results.txt) · [Matched plan](paired-plan.md)
· [Review plan](review-plan.md) · [Implications](../../theories/current/held-peaks.md)

## What counts as a miss?

We used [@wargoblin's T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326)
three-mark paths from two bottom recorders. Class E has a proposed
direct arrival and a possible return. Class D has two proposed tracks.
Both classes already have paired catalogue marks. We tested a concern
for [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506)
about measuring search performance on deliberately hidden events.
We cannot estimate how many events both catalogues missed.

1. Apply the [original peak rule](../ble-missing-middle/return_wave.py)
   on channel 3 at each mark on one recorder. A failure relative to the
   catalogue can reflect a weak pulse, a wrong mark or a displaced peak.
2. Hide this mark and decision. Predict the time from the two remaining
   marks on that path and all three partner marks at the other recorder.
   Later marks can enter. This is retrospective.
3. Search ±32 samples (2 ms) around the prediction on channels 1, 2
   and 4. Each channel uses the same 16-fold local energy threshold.
   Two or more passes trigger. After revealing the hidden mark, credit
   recovery only if two or more passing peaks fall within 32 samples of it.

With X the queried recorder, Y the other, j the hidden position and
l,m the two retained positions in order, use the rounded prediction

```text
s = (X_m − X_l)/(Y_m − Y_l)
p = round(X_l + s(Y_j − Y_l)).
```

Use catalogue samples throughout, before measuring peaks. This
cancels constant offsets and linear changes in the two clocks.
Changing paths, curvature, noise and wrong links remain.

## Recovery on the original 26 recordings

The [plan](plan.md) reuses the 13 file pairs of [#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991).
Each pair had at least one fully measured comparison. We reopened
all 61 comparisons in those pairs, including incomplete ones. On
channel 3 we reproduced the status of all 488 triplets and the exact
peak times for complete triplets. There were 43 complete comparisons.
Keep the first query per recording and sample in the order of the
plan. The last row below includes overlapping triplets.

| Candidate selection | Channel 3 passed | Channel 3 failed |
|---|---:|---:|
| Unique, both recorders | 1,138/1,276 | 2/22 |
| First recorder | 570/637 | 0/12 |
| Second recorder | 568/639 | 2/10 |
| Interpolate middle | 389/413 | 1/7 |
| Extrapolate either end | 749/863 | 1/15 |
| E, second path only | 170/304 | 2/22 |
| Count repeated appearances | 1,297/1,440 | 2/24 |

Four dates had both outcomes. With equal weight on those dates,
recovery among passes exceeded recovery among failures by **83.63
percentage points**, above the planned 20. Dropping any one date
gave 81.63 to 85.48 points. Pooled recovery among passes was 89.18%
against 50% required. A query 50 ms later triggered 123/1,298 times
(9.48%, ceiling 20%). No displaced query was excluded. The three
gates passed on this fixed sample. There are no independent test dates.

**All 22 rejections in the original panel came from second paths
of E.** There the equal-date difference fell to **43.94 points**.
Sixteen rejections came from 1 November. Of 654 unique class D
queries, 650 were recovered. Channel 3 passed all 654.

## When can the search reach the hidden mark?

As [@lwroo observed](https://github.com/DenisSergeevitch/whales2human/pull/4559#issuecomment-8157950208),
the search and credit windows can overlap only when the rounded
prediction lies **within 64 samples (4 ms)** of the catalogue time.
The [review check](review-plan.md) retains impossible searches in
the original denominators. The last column centers the same search
on the catalogue time. A dash means there was no such candidate.

| 2019 UTC | Channel 3 | In reach | Recovered | Detected at supplied time |
|---|---|---:|---:|---:|
| Oct 28 | Pass | 24/24 | 24/24 | 24/24 |
| Oct 28 | Fail | — | — | — |
| Nov 1 | Pass | 643/678 | 614/678 | 673/678 |
| Nov 1 | Fail | 15/16 | 2/16 | 3/16 |
| Nov 2 | Pass | 230/241 | 216/241 | 241/241 |
| Nov 2 | Fail | 0/1 | 0/1 | 0/1 |
| Nov 5 | Pass | 245/267 | 231/267 | 262/267 |
| Nov 5 | Fail | 1/3 | 0/3 | 0/3 |
| Nov 11 | Pass | 53/66 | 53/66 | 66/66 |
| Nov 11 | Fail | 1/2 | 0/2 | 2/2 |
| **Total** | **Pass** | **1,195/1,276** | **1,138/1,276** | **1,266/1,276** |
| **Total** | **Fail** | **17/22** | **2/22** | **5/22** |

On 2 November, comparison 49, E, path B, the signed errors in order
were −1,199, +623 and −1,298 samples. Channel 3 and the centered
reviewer both passed the first two and rejected only the last. None
could earn credit at the prediction. That day's zero among rejections
alone says nothing about local detection. On 11 November the centered
reviewer found both rejections, including one out of reach.

Outside reach, the centered check detected 79/81 passes and 1/5
failures. Inside reach it detected 1,187/1,195 and 4/17. For second
E paths within reach, three dates (1, 5 and 11 November) have both
screen outcomes. Pooling these paths across **all** dates, even
those with only passes in reach, yields 170/225 versus 2/17 at
the predicted time. These diagnostics use the revealed answer.

## Wrong-cycle check

Shift the unrounded query by half the predicted span of the triple,
toward the next mark (previous for the final position), then round.
For a perfectly periodic triple with affine clocks that lands on
a retained mark. Here 338/1,298 shifted queries triggered and 232
matched a retained neighbor. Removing votes within 2 ms of either
retained mark left 103 triggers and preserved all 1,140 correct
primary recoveries. A trigger can lose one vote and drop below two
without having had two votes at the same neighbor. A neighboring
pulse may be real even when it is the wrong target.

## Same proposed event, different sides

We saved the [matched plan](paired-plan.md) locally after the primary
results and before pairing discordant positions in the 26 recordings.
On second E paths there were 20 positions with opposite channel-3
decisions on the two recorders. No local mark repeats between pairs.
The residuals before rounding satisfy

```text
rX = Xj − Xl − s(Yj − Yl)
rY = Yj − Yl − (Xj − Xl)/s
rX = −s rY.
```

The two timing successes therefore depend on each other. Require
both errors within 2 ms and just nine pairs remain, all on 1 November.

| Reviewer cut | Projected on pass side | On fail side | Centered on pass side | On fail side |
|---|---:|---:|---:|---:|
| 8× | 10/20 | 8/20 | 20/20 | 16/20 |
| 16× | 9/20 | 1/20 | 20/20 | 4/20 |
| 32× | 4/20 | 0/20 | 9/20 | 0/20 |

At 16×, removing each date in turn keeps the sign. At 8× the
projected contrast shrinks to ten points. Lowering the threshold
can admit unrelated peaks. The supplementary thresholds lack
false-alarm calibration. Within 19 distinct mixed triplets on
the same recorder, the mean contrast at 16× was 15/38 projected
and 13/19 centered. Shared noise and mistaken links remain possible.

## What changes with all 67 comparisons?

After the primary analysis we [fixed a supplementary check](https://github.com/weals-theater/whales2human/commit/c02f2aa330d2fcd6d417cb2ec6ef48a131380489)
and read **four more FLACs**. These two file pairs lacked a complete
comparison in T-3326. They contributed 144 occurrences at 136 unique
marks over two previously used dates. All 48 additional channel-3
triplet checks agreed with T-3326. [Full output](extended.txt)
includes the controls and independent replay.

| Added recordings only | Pass, in reach | Recovered | Centered | Fail, in reach | Recovered | Centered |
|---|---:|---:|---:|---:|---:|---:|
| Nov 2, comparisons 37–40 | 89/91 | 87/91 | 91/91 | 3/5 | 1/5 | 1/5 |
| Nov 11, comparisons 66–67 | 36/38 | 36/38 | 38/38 | 2/2 | 1/2 | 1/2 |

The added date differences were +75.60 and +44.74 points. These
two dates alone cannot meet the original three-date requirement.
On 2 November the one recovered rejection was on the first path
of class D (comparison 37). **28 of 29** rejections in the combined
panel were on possible returns.

On all 30 recordings together, recovery was **1,261/1,405 versus
4/29**. The mean difference over four dates fell from +83.63 to
**+74.94 points**, or +71.08 to +79.73 dropping any one date.
On second E paths it was +42.45 points. The +50 ms control gave
142/1,434 triggers. The full sample removes the requirement of
a successful comparison in each file pair. It retains prior
catalogue selection, shared noise and uncertain assignments.

The table already limited how far the full contrast could fall.
A mark in a complete raw triplet must pass. Of the 96 and 40
added marks, only 15 and four could fail. Of those, only 11
and three were in reach. For each affected date allow any number
f of extra failures up to the first bound, no new recoveries among
passes, and the smaller of f and the reachable count as new recoveries
among failures. Minimizing over f separately by date gives an overall
lower bound of +32.66 points ([code](bound.py)). The full-sample
sign was therefore constrained before we read the extra audio.

[@Serouce's #4624](https://github.com/DenisSergeevitch/whales2human/pull/4624)
asks whether a second recorder beats local pace in selected gaps.
Here the target has a catalogue mark on both recorders. We compare
recovery by the outcome of a local screen. The [file list](https://github.com/Serouce/whales2human/blob/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap/pcm.sha256)
shares both recorder timestamps for 12 of our 13 original file
pairs and 13 of 15 overall. Count the dates as reused.

## Replay

Use the [T-3326 input directory](https://github.com/DenisSergeevitch/whales2human/tree/85e8991671f485d55ec349631cdd2e610ecd46b5/experiments/ble-missing-middle)
as TABLES. It must contain `echo-pairs.csv`, `audio.sha256` and
`echo.sha256`. Use the directory of original four-channel FLAC
files as SOUND, following the [T-3326 download instructions](../ble-missing-middle/replay-echoes.md#blake-escarpment).
The primary replay reads only file pairs with a complete raw comparison.
For the supplement take both files from every distinct pair of
`file384` and `file705` timestamps in the table, naming each file
`AMAR<instrument>.<timestamp>.flac`. The programs check table hashes
after CRLF normalization and SHA-256 of each recording before scoring.

From this directory, Python 3.12, NumPy 2.3.5, SoundFile 0.13.1
with libsndfile 1.2.2, assertions enabled.

```sh
python -I measure.py TABLES SOUND
python -I verify.py TABLES SOUND
python -I paired.py TABLES SOUND
```

[Expected output](results.txt) joins the commands with a blank line.
For [the supplement](extended.txt) run the following two commands.

```sh
python -I measure.py TABLES SOUND --full
python -I verify.py TABLES SOUND --full
```

For the earlier table-only bound run `python -I bound.py TABLES`.
It uses the primary date counts above. Expect `8822229933/27015515680`.

[verify.py](verify.py) independently decodes integer audio, sums
strided windows, computes the median via order statistics, rebuilds
the predictions using integer arithmetic and checks affine examples.
It reproduces reach, recovery, centered and displaced counts, aliases
and the date mean. [paired.py](paired.py) shares the main energy
extraction with [measure.py](measure.py). Same author, no new labels.

[University of New Hampshire and JASCO Applied Sciences, 2020.
ADEON Raw Passive Acoustic Data. NOAA National Centers for Environmental
Information](https://doi.org/10.25921/0ysj-0c90). Accessed 28–29 December
2026 under [NCEI access and citation terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Credit the ADEON team, @lemonleks, @wargoblin, @GusevV1987 and @eugeneasib
for the [source chain and recording hashes](../ble-missing-middle/replay-echoes.md).
Only author code and aggregate results, without audio.
