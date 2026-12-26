# T-2914 · Forecast every eligible window

[Result](../../theories/failed/second-click-forecast.md) · [#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914) · @weals-theater with OpenAI Codex · 25 December 2026

## Decision trail

1. [Primary plan before scoring](https://github.com/weals-theater/whales2human/blob/840d89883f6358738824abf3f5c422049c834900/experiments/second-click-forecast/plan.md) ·
   [local copy](plan.md) · [scores](scores.txt) · [independent reconstruction](recount.txt).
   **Failed.** We required at least +0.01 bit per issue plus stability checks.
2. [After seeing the largest error](https://github.com/weals-theater/whales2human/blob/52f5380ff6f86a7c9ac55f6960fd752bcc49425d/experiments/second-click-forecast/leverage-plan.md) ·
   [shared inputs](leverage.txt). Both sources give the same direction.
3. [After seeing a positive start component in a sensitivity analysis](https://github.com/weals-theater/whales2human/blob/93c5d5e8a77a479f9b73c190184281c0bc2202a9/experiments/second-click-forecast/start-plan.md) ·
   [start transfer](starts.txt). Unstable at home.
4. [After seeing both May gains](https://github.com/weals-theater/whales2human/blob/d12af1c40fa583c78723af935412033d42fc4aa6/experiments/second-click-forecast/location-plan.md) ·
   [count versus placement](locations.txt). The location gain changed sign.

These are sequential exploratory diagnostics on spent dates. No test of
significance, progress claim or new biological sample. See also the
[earlier slope result](../../theories/current/coda-contour-contagion.md)
and [its May transfer](../../theories/failed/coda-contour-may-transfer.md).
A reader of that work should distinguish forecasting a change among
selected triples from assigning probabilities to all four outcomes here.

## One probability per decision

For example, a listed, usable, lengthening opening has probability R×U×L.
An early start has probability R×(1−U). An unlisted start has probability
1−R. We verify all four probabilities sum to one and that log losses
factor exactly for each observed outcome. Scales and logistic fits use
the training rows eligible at each stage. U is a target with retrospective
checks. No such flag goes into a predictor.

Of 3,933 S19A series, 3,028 belong to the 13 scheduled views. Of 1,878
other-role starts, 18 lack the opening, 907 collide, 512 lack qualifying
prior B, 13 fail attachment and 141 fall inside the lock. This leaves 287
forecasts in 79 recording/bout blocks, with 183 distinct first starts.
Seventeen are early, four disputed, one incomplete. The [prefix test](prefix.py)
reissued every prediction with later marks removed and sensor values from
0.5 s before A blanked. Switching gap order changed all 287 signs while
leaving all baseline inputs fixed. This tests recorded annotations and
processed sensors, with retrospective attachment and role labels.

* The conditional L loss rose from 0.88519 to 0.94837 bits on the 161 usable
  cases with equal weights for their ten groups. No L fit had a positive
  sign coefficient. This alone cannot establish opposition or avoidance.
* At fixed logits for the 22 unresolved starts, evaluate each of the two
  L outcomes independently and sum the smaller or larger weighted gain
  per row. The limits are sharp for this calculation. R plus L ranges
  from −0.04321 to −0.03618. There is no refit or assumption about the
  104 unlisted windows.
* Joint gain was −0.17726 with five groups after linking known wearers,
  −0.06556 without 061b and −0.03367 with every marked opening usable.
  On 273 shared cases the fresh sign lost 0.04521 bits and the older
  sign lost 0.02097. Within-block rolls could move 186 rows. Of 199
  rolls 180 matched or beat the original, with median −0.02304.
  Two clock shifts, movement flags, a 2 ms dead band, continuous contour
  and dropping motion are in [scores.txt](scores.txt).
* Fixed-design checks planted only the direction label among known usable
  starts. At a=0, .10, .25 and .50 the L-only rule passed 14, 124, 198
  and 200 times in 200 trials, or 15, 104, 196 and 200 without 061b.
  No fits failed. These rates cannot estimate sensitivity to a listener
  response. Weak effects remain unresolved.

## A large change with an unchanged sign

S19A line 3462 and S01 line 3368 match uniquely in REC and decimal onset.
Their mean opening intervals are 0.0005 and 99.79 ms. The S01 gaps equal
the S19A vector after omitting two sub-ms values. Both shorten. Both models
already see the log pace, but each learns its own weight. Extrapolation can
therefore dominate their difference.

For this case the loss increase was 2.64013 bits. At the training mean
of the standardized direction input the expanded fit already lost 2.20359.
The direction term accounted for the remaining 0.43654. This attribution
depends on that reference. Even reversing the sign at fixed slopes could
change this row by at most 1.76036 bits. The derivative of binary loss
in bits with respect to the logit has magnitude at most 1/ln(2).
Multiply by the change in logit at each reached stage and sum.

Across all rows the same split is −0.02448 and −0.01618 in gain.
Replacing the four common A features for that issue alone changed mean
gain from −0.04066 to −0.00578. Averaging over 24 orders assigns +0.03416
of the +0.03488 change to log pace. Clipping test inputs to training ranges
gave −0.01180. Rebuilding just that series gave −0.00667 and removing
sub-ms gaps in 39 complete series gave −0.00678. No issue or target
changed. These versions diagnose sensitivity. Only audio could adjudicate
the marks.

An initial local mirror check used the absolute slope in the reversal,
giving +0.05305 instead of −0.00419 bits on average for observed versus
reversed. An independent implementation caught it. The corrected
[code](leverage.py) verifies signed reversal against direct predictions
and uses absolute slopes only for the bound. No primary scores changed.

## Count versus placement

After gap removal the R gain of +0.01173 by group became −0.00355 by row,
−0.06660 with recorded wearer links and −0.01531 after dropping 134a
(two issues). Of 104 unlisted windows, 64 had a later known-role start
in the same block at or after the horizon. Restricting evaluation to
all 222 issues with that support gave −0.01700. This selection itself
uses future marks. The other 40 have uncertain follow-up.

We froze the acoustic versions without movement and transferred R alone.
The 17 May clips contain 399 rows. From 171 A starts we lost 10 to short
openings, 82 to collisions, five to history, 11 to clip edges and ten to
the lock. There were 25/31 marked starts on 20 May and 20/22 on 23 May.
For both training versions every one-clip deletion left the two-date
average gain positive. The worst values were +0.00741 and +0.01196.

Within each clip take the coefficient of t^k in the product of
(1−p + p t) for all forecast probabilities p, where k is the observed
count of windows with starts. This gives the probability the product
forecast assigns to the count. Dividing its probability of the observed
pattern by that coefficient gives the conditional probability of the
placement. A common log-odds shift within a clip cancels because every
possible placement has k starts. We verified each May calculation by
enumerating those placements. This diagnostic uses k only after scoring.

| Panel and training version | Count gain | Placement gain | Total R gain |
|---|---:|---:|---:|
| 2014–16 with movement, original | +0.01096 | −0.01760 | −0.00664 |
| 2014–16 with movement, shortened vectors | +0.01280 | −0.00106 | +0.01173 |
| 2014–16 acoustic, original | +0.00551 | −0.02015 | −0.01464 |
| 2014–16 acoustic, shortened vectors | +0.00814 | −0.00100 | +0.00714 |
| May acoustic, original | +0.01413 | −0.00221 | +0.01193 |
| May acoustic, shortened vectors | +0.01827 | −0.00225 | +0.01601 |

Rows reuse forecasts. Rounding can affect the last decimal. In 2014–16
use REC and Bout within tag as blocks. In May use clips and equal date
weights. The original acoustic model's predicted rate in May barely moved
(65.928% to 65.932%, observed 85.777% by date). Improving the distribution
of counts per clip need not change the overall predicted rate much.
Only 23/79 home blocks and 3/12 scored May clips varied in both outcome
and sign. Even at constant sign, refitting the common coefficients can
change placement. Clip selection, partial annotation and shared state
remain plausible explanations.

## Replay

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1, SoundFile 0.14.0.
From the repository root use an external directory D. Download original
inputs from the linked sources, retaining their filenames. No manual
labels or network calls in the scripts. Keep the files outside the checkout.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise
  and Diamant, [aab40e2 CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  in D/S19A. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  Project CETI, [7228c8e CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  in D/S01. Overlapping Dominica Sperm Whale Project records.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.,
  [v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2), 13 MAT files
  for the [selected tags](plan.md#files-and-grouping) flat in D/S06.
  [Names and hashes](../behaviour-labels/inputs.sha256). Credit T-1632 for
  coverage and movement flags and @nekutsy for the T-2712 scheduler.
* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
  Gruber and Diamant, DSWP. Place the 27 [launch XLS files](../inputs.sha256)
  and corresponding [FLACs](../may-audio.sha256) in D/S04. Only 17 FLACs
  required under the [sheet rules](start-plan.md). Only lengths are read
  after hashing. Separate reuse terms for the external tables and clips
  are unclear. No source material redistributed.

```sh
D=/path/to/inputs
E=experiments/second-click-forecast
export OPENBLAS_NUM_THREADS=1
python3 -IB "$E/score.py" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -IB "$E/recount.py" "$D"
python3 -IB "$E/prefix.py" "$D"
python3 -IB "$E/leverage.py" "$D"
python3 -IB "$E/start.py" "$D"
python3 -IB "$E/location.py" "$D"
```

Expect 287 prefix checks, all signs reversed and zero endpoint error.
Other expected outputs are linked in the decision trail. Small rounding
differences can occur. A separate Codex agent reconstructed the primary
panel and fits from the rules in [recount.py](recount.py), including
calendar dates for cross-tag flags. The losses, bounds and grouped gains
agreed within 1e−8. A second check independently selected May issues
and verified the count split with a different optimizer and direct
enumeration using the same home inputs. These are computational checks,
with no independent field validation.
