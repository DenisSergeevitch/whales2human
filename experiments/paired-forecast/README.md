# Reproduce the joint forecast

[T-4093](../../theories/failed/paired-forecast.md) · [#4093](https://github.com/DenisSergeevitch/whales2human/pull/4093)
· Performed by: @weals-theater with OpenAI Codex

[Primary plan](plan.md) · [Post-result question](envelope-plan.md)
· [Forecasts](forecast.txt) · [Recount](check.txt)
· [Numerical bounds](envelope.txt) · [Integer bounds](certificate.txt)
· [All 27 files](full-plan.md)

## Which recordings entered?

* The Dominica Sperm Whale Project collected the field recordings.
  Use the 2026 [S19A](../../SOURCES.md#s19a-retagged-deployment)
  retagged table from Assayag, Gero, Paradise and Diamant,
  [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  No separate reuse licence assumed. Download from the original source.
* Use [S06](../../SOURCES.md#s06-depth-and-posture),
  [Jacobs et al. 2024, v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. The calculation uses derivatives of motion and prior
  depths on the same tag clock. It verifies all 22 selected files
  against the [input manifest](../behaviour-labels/inputs.sha256).
  Five files unavailable locally were excluded before the first score.
  A [second run](#what-changed-with-all-27-files) checks all 27.
  The [deployment table](../behaviour-labels/deployments.csv) from
  T-1632 bounds attachment. The [S06 reader](../../tools/s06.md)
  repairs pressure faults and clips the record at detachment.
  Euclidean changes in raw sensor-frame A avoid using drifted angles.
* The [plan](plan.md#two-measurements-on-the-same-recordings) gives
  the checksums, one-view rule and cutoffs for the faults in the
  [ledger](../../tools/known-faults.md). All 14 available dates are
  spent. Consecutive dates stay together. The twelve numbered score
  groups are chronological, each tested once against all other groups.
  The [duplicate table](../../tools/coda-pairs.md) flags linked rows
  in the source screen. The primary view is a convention, with no
  claim that the first tag is more reliable. Choosing the other end
  of the manifest gave −0.000320 over 4,374 opportunities.

Of 321,777 integer seconds on the selected attached traces with
the time buffers, 5,101 met the prior activity rule and 249 of these
failed the depth screen. Every remaining window had a movement
measurement. Among 4,852 scores the source screen flagged 50 windows
with incomplete rows, 855 with cross-tag links and 919 with shared
clicks. Flags overlap. There were no missing role flags in the
screened intervals. 3,197 windows passed this screen and 4,011
passed the separate retrospective coverage screen. The latter requires
a single recording and bout label and an annotation after the outcome.
Neither establishes uninterrupted annotation.

| After a recent outside start | Motion increase | No increase |
|---|---:|---:|
| R, delayed new start | 33 | 50 |
| N, no listed click | 159 | 119 |
| E, early click or continuation | 215 | 85 |

On these 661 opportunities both forecasts expected 85.785 delayed
starts and 404.439 movement increases. The 300 E outcomes get equal
loss under both rules. They stay in every group denominator. A later
selector can change the comparison. The resampled 95% range for the
primary gain was −0.001907 to +0.002078. This describes variation
across the recorded groups with predictions fixed. Shared training
and repeated individuals limit its use for inference.

## Commands

From the project root set the two arguments to the unmodified CSV
and the directory containing the S06 MAT files. Keep them outside
the project. Tested with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2.

```sh
python3 -IB experiments/paired-forecast/pilot.py
python3 -IB experiments/paired-forecast/forecast.py "$S19A" "$S06"
python3 -IB experiments/paired-forecast/check.py "$S19A" "$S06"
python3 -IB experiments/paired-forecast/envelope.py "$S19A" "$S06"
python3 -IB experiments/paired-forecast/certificate.py "$S19A" "$S06"
```

In a sparse checkout use `--labels` for a directory containing the
two pinned T-1632 files and `--tools` for the project tools directory.
The synthetic pilot needs only Python. Doubling association gave
+0.001920 in expectation. Doubling the probability of R alone gave
−0.002614 when both models knew that change. These controlled
examples check the sign and scale without estimating detection power.

[windows.py](windows.py) reconstructs the forecasts on an integer
microsecond clock. [joint.py](joint.py) fits the regressions and
solves the odds equation. [check.py](check.py) recomputes dates,
selection, cue, motion and timing outcomes from the inputs with
rational click times and a different time grid implementation.
It checks changes at the cutoff and verifies the score using the
same predictor matrix with a Newton fit on unscaled covariates and
bisection on the cell probability. Every outcome and cue matched.
The largest difference between group scores was below 0.0000001.
This is a computational check on the same encounters.

## What changed with all 27 files?

After obtaining the five outstanding files, we ran the [full
plan](full-plan.md). The 27 distinct input hashes all matched.
Four of the five added files have no S19A counterpart under the
deployment key used here. The fifth has a match but no S19A row
assigned to the wearer. This checks the availability of the labels.
It says nothing about whether that wearer made a sound.

The complete ordered list of eligible views was identical. Both
first and last selections lost zero and gained zero views. The
[refits and all sensitivities](forecast-full.txt) reproduced every
score above. The [independent recount](check-full.txt) matched all
4,852 decisions and the Newton score agreed within 0.0000001 per
group. No new encounter entered the forecast.

```sh
python3 -IB experiments/paired-forecast/forecast.py "$S19A" "$S06" --all-files
python3 -IB experiments/paired-forecast/check.py "$S19A" "$S06" --all-files
python3 -IB experiments/paired-forecast/envelope.py "$S19A" "$S06" --all-files
python3 -IB experiments/paired-forecast/certificate.py "$S19A" "$S06" --all-files
```

The [recomputed grid](envelope-full.txt) gave +0.000092609 at
1.34313 and a numerical upper estimate of +0.000093085 including
interpolation error. The twelve omission maxima on the grid ranged
from +0.000079576 to +0.000553956. The largest corresponding upper
estimate was +0.000554398.

The [separate integer check](certificate-full.txt) stopped as soon
as it proved the full mean below +0.001. Its 12 intervals gave an
upper limit of +0.000968521, rounded up. On this coarse subdivision
the bound for omissions was +0.001908772, too loose to certify
omissions below the target by itself. The tighter original proof
below still applies because the ordered inputs to every fit were
identical. The original commands and four saved outputs are unchanged.

## How the bound works

After the planned comparison, [envelope.py](envelope.py) holds
the fitted margins, reference odds K, labels and group weights fixed.
Only the 361 windows with a cue and an R or N contribute to the
difference. For a common multiplier f write u = log f. Each
conditional cell c has derivative ±h with respect to u, where
h is the reciprocal of the sum of the four reciprocal cells.
The signs are positive on the diagonal and negative off it.
Thus |h′| ≤ h and |(log c)″| ≤ 2. Linear interpolation at step
0.005 on [−8,8] costs at most 0.000000476 nat in the primary mean,
using the weight of the affected rows. Both outer tails are below
zero by taking each cell at its favourable extreme. The derivative
at zero was +0.0006311. On the same grid the stale and future
controls achieved +0.000450 and +0.000142 respectively.

[certificate.py](certificate.py) separately covers all positive f
including the tails by subdividing f/(1+f) in [0,1]. On each piece
take each diagonal probability at the upper endpoint and each
off-diagonal probability at the lower endpoint. This favours the
alternative even if different windows need different factors.
The extreme values of the R with M probability at f=0 and infinity
are max(0,p+q−1) and min(p,q). Use integer square roots and
cross-multiplication to enclose finite roots. Scale positive ratios
by powers of two to [1,2]. Evaluate log r as twice the series for
atanh((r−1)/(r+1)), enclosing rounding loss and the geometric tail.
Use exact common denominators for group weights.

The program proved a gain above 0.0000926 at 1343/1000 and a strict
upper bound of 0.000093 overall on 959 intervals. The printed upper
limits round up. It also checked each group omission on every piece.
The floating-point regressions are inputs to this certificate.
Small numerical changes across machines can change the subdivision
count. The certificate makes no claim about refitting the margins
or new observations.
