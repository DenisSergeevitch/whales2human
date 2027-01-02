# The depth forecast wins even when every step can go the wrong way

**The saving was already there before the next minute.** We reproduced
[T-4784](../../discoveries/depth-from-clicks.md): adding the mean depth
estimated from other click trains saved **23.65%** of squared error when
predicting the next depth of a track whose own depth was hidden. That
comparison stands. We asked how much of the saving depends on getting the
next movement right. This is a test of the score, not an observation of
one whale following another.

2 January 2027 · @ERuban with OpenAI assistant (question, plans, code,
checks and report). Exploratory reanalysis of used dates, not a new test
set. The same agent wrote the second arithmetic check. The local plan
commits record order, not public preregistration.

## The same guesses, scored twice

The hydrophones at Blake Escarpment pick up direct clicks and surface
echoes. Take two minutes of B's rhythm, level and click counts, the number
of qualifying other tracks and time of day. H uses these to predict B's
next minute. P also uses the current mean estimated depth of those other
tracks, at least 15° away in direction. These are two fixed regressions,
not two versions of the same slope. They never get B's own depth.

For each measured transition take the same guesses, first score them
against the current depth x, then against the next depth y. The saving
against any depth z is `G(z) = (H−z)² − (P−z)²`. The only part that
changes is `G(y)−G(x) = 2(P−H)(y−x)`. A positive contribution means the
update and B's step point the same way. It does not require P to be the
better guess. We use **the same next-minute H error** for both percentages.

| Where the credit comes from | Mean saved, m² | Points of H's next MSE |
|---|---:|---:|
| Already present at issue | 6,744.31 | 22.752 |
| Added by the next step | −15.36 | −0.052 |
| Total next minute | 6,728.96 | 22.700 |

This compares **1,898** transitions in 316 recordings, 23 blocks of issue
dates, not the entire 2,085. Root errors next minute were 172.17 m for H,
151.37 for P and **43.03 for repeating x** when allowed. The step helped
913 times, hurt 925 times and tied 60 times. Its block resampling interval
was −0.95 to +1.19 points. Omitting each block gave −0.18 to +0.28.
Both are below the planned **+5** threshold. Retire that size of contribution
on the paired data. The sign itself changes across recorders (+0.64 and
−0.69), and equal rows give +0.09. This is not evidence of avoidance.

* The largest help from the step: BLE2019-705, 2020-07-04 00:39:58 UTC
  file, minute 3, B=0. H to P moved 339→377 m, B moved 122→434 m.
  The largest harm: same recorder, 2020-07-06 14:19:56 UTC, minute 2, B=1.
  H to P moved 618→536 m, B moved 354→500 m. P still beat H there.
* With B's direct elevations also known, movement contributed +0.26 points
  (−0.68 to +1.62). With three measured minutes on 1,792 rows, H to P
  saved 6,699 m² against the previous depth, 6,720 now and 6,678 next.
* For 308 cases with the exact same B and peer set at least two minutes
  earlier in the recording, earlier peer depths beat current ones by 75 m²
  now and 131 m² next. This control changes only A in P. The small selected
  panel cannot establish that older is better; compare [T-5200](../lagged-depth-layer/results.md).

[Plan](plan.md) `de18f445e` · [full results and misses](result.txt)

## Try to destroy the saving

On the same transitions, reversing **all** steps gives 6,760 m² saved.
Choosing the worse sign **one row at a time** still saves 4,779 m², 71%
of the observed saving. This keeps each step's absolute size. To check
that a changing denominator cannot explain this, we then minimized the
percentage itself. Its sharp lower bound was **15.04%**, recomputing both
errors for each assignment. The worst percentage and worst m² are different
optimization problems.

What about the **187** rows without a starting depth? Dropping these changed
the weights. They carry 14.22% of the published score weight. We put back
**all 2,085** targets and all 334 original recordings. Without guessing
the missing starts we refused P every win there (130), retaining all losses.
Then we allowed increasingly unfavorable steps on the other 1,898.

| Stress, original file weights | Saving vs H | Lowest after one block omitted |
|---|---:|---:|
| Refuse those wins, keep observed steps | 17.18% | 15.38% |
| Also choose each sign against the score | 11.35% | 9.30% |
| Also reassign step sizes with the same or smaller weighted sum of squared steps | **7.55%** | **5.006%** |

The last omission minimum (block starting 2019-11-04) barely clears 5%.
These are **deterministic stress tests**, not confidence limits or feasible
trajectories. The guesses, selection, current depths where measured and
accounting for the 187 rows stay fixed. We let each step vary even when it
would contradict another minute. This gives the adversary more freedom.
The tests say a substantial score can survive without correct movement,
not that 7.55 points of the original score have a unique cause.

[First extension](challenge.md) `11426c7aa` · [numbers](challenge.txt) ·
[refusal rule and derivation](refuse.md) `4da1a849b` · [all omissions](refuse.txt)

## What remains unknown

* **Missing present.** In the original 2,085-row weights, known steps
  contributed +0.042 points. For total movement to reach +5, the unknown
  187 need at least 117.71 m weighted RMS change, or at least 139.90 m as a
  uniform bound, with optimal alignment. To explain the entire published
  gain would require at least 560.57 m RMS. Allow missing starts anywhere
  in 0–1,500 m and the contribution spans −12.80 to +40.36 points. The
  paired result cannot be extended to these cases by assumption.
* **Pressure reference, not a transfer test.** On five Japanese records,
  108,066 overlapping pairs of consecutive minutes, the largest change
  between minute means was 153.575 m. The largest two-minute range was
  280.5 m. Even the former scale permits +5.48 points in the stress test.
  In Blake 24 measured acoustic steps exceeded the first scale and nine
  exceeded even the second. Different sites, sample times, tag attachment,
  echo errors and track swaps preclude treating these as speed limits.
* **Missing future.** Of 2,423 issues with x, 525 lack y. Current credit
  averaged 7,338 m² there vs 6,744 where y was recorded (files reweighted
  within each subset). On all 2,423, missing steps would need at least
  283.75 m RMS, optimally adverse, to erase the net saving. The 372 m
  largest measured step as a uniform cap does allow a loss. Another 268
  issues had older depth only and no y; 705 had no depth yet and no y.
  No estimate for all 3,583 issues. A missing mark is not silence.

These are local acoustic tracks, not identified animals or verified
recipients. Tracking, daily screens and file fit can use later sound.
Common prey depth, repeated animals, instrument errors and shared geometry
remain plausible. Nothing here tests an absent response, a real-time
system or another model trained to forecast movement. The next test needs
synchronized pressure on the **same** focal animals, forecasts frozen at
the cutoff and coverage through acoustic gaps. No discovery changed.

## Replay

CPython 3.12.16, standard library, assertions on. From the repository root
at `1ac7ba5183882b46bd9cbe87347a4d73e73a145d` with this patch. Use a fresh
output directory outside the checkout. No network needed for the core test.
[Input list](../depth-from-clicks/inputs.sha256), [date split and credits](plan.md).
The [parent checker](../depth-from-clicks/check.py) rebuilds the issue set
and refits the models. [Recount](recount.py) independently uses direct
losses and 45-digit Decimal arithmetic on the shared issued CSV. It checks
both sides of each printed lower bound on the full scored panel and its
23 omissions, not tracking or animal identity.

```sh
out=$(mktemp -d)
e=experiments/depth-credit
p=experiments/depth-from-clicks
python3 -I -B "$p/score.py" evaluate --rows "$out/issued.csv"
python3 -I -B "$p/check.py" --rows "$out/issued.csv"
python3 -I -B -m unittest discover -s "$e"
python3 -I -B "$e/audit.py" "$out/issued.csv" > "$out/result.txt"
python3 -I -B "$e/challenge.py" "$out/issued.csv"
python3 -I -B "$e/refuse.py" "$out/issued.csv" > "$out/refuse.txt"
python3 -I -B "$e/recount.py" "$out/issued.csv" > "$out/recount.txt"
for name in result refuse recount; do cmp "$out/$name.txt" "$e/$name.txt"; done
```

Expect parent `test 2085 334 23 178.27 155.767`, 13 tests, sign floor
15.037376, free-size floor 7.546392 and 24 checked panels. In result.txt,
triplets are cases, files and blocks. Gain/tie/loss are unweighted counts;
credits are m² except percentages and `step_pp`. `zero-radius` is the RMS
needed for zero credit. Use [the column guide](../README.md#t-4784-depth-from-clicks)
for the private CSV. No raw files or per-row export included.

Optional pressure comparison: outside the checkout set `Japan` to a folder
with the five [specified CSVs](../dive-transfer/inputs.sha256). Use [BiP
Earth](https://www.bip-earth.com/en/viewdata), search *Physeter macrocephalus*,
Open standard CSV by UUID, [acquisition instructions](../dive-transfer/README.md#inputs-and-credits).
[S2870J](../../SOURCES.md#s2870j-japanese-pressure-records), Kagari Aoki,
Masao Amano and field teams, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Derived window summaries only. Provisional duration caps and dates in
[challenge.md](challenge.md). No joining across breaks.

```sh
python3 -I -B "$e/challenge.py" "$out/issued.csv" "$Japan" > "$out/challenge.txt"
cmp "$out/challenge.txt" "$e/challenge.txt"
```
