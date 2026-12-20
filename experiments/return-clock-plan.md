# T02 · Does a recent entry help time the wearer's next start?

@vezmenov · 2026-12-20 · exploratory · [T02](../theories/current/shared-rhythm.md)

After a wearer B starts, keep a clock in 250 ms steps. Does knowing
*when* another voice A last entered improve the probability that B will
start again in the next step? I expect a short delay while A starts,
then more B returns. The rival is B's own tempo and shared activity.
Unlike [#10](https://github.com/DenisSergeevitch/whales2human/pull/10),
the clock starts on B, with opportunities even when no new A is marked.
No claim of a reply or of a negative observation in an unmarked interval.

## Before scoring

Development only on seven [S01](../SOURCES.md#s01-dominica-dialogues)
dates, tags 106a, 114b, 119b, 061b, 078a, 085a, 090b. Fit on all
development dates for a single frozen transfer to:

- 12 April 2016, sw103a only, from
  [Assayag et al.](https://doi.org/10.1080/09524622.2026.2684665)
  [retagged release](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Only raw starts, gaps, role and recording. No pairing or history fields.
- 20 and 23 May 2018 [S04](../SOURCES.md#s04-may-recordings) launch
  sheets with focal flags, excluding 140b_27 and 143a_8. Verify S01/S04
  against [inputs.sha256](inputs.sha256). No spent S01 dates.

Known: launch results and related PRs including #3 and #10, prior S01
and S04 work in #1, #5, #7 and #11, and Assayag schema, tag, role and
recording counts. The 2016 deployment is absent from S01 and new to our
analysis, also used by other contributors. No transfer score seen here.
No tuning or substitution of dates.

## Forecast

- Within REC or sheet, B = role 1 or Focal 1. Others A, potentially
  different callers. Flag coincident marks from other rows within 2 ms
  of an onset. Discard contested B anchors and returns. Ignore contested
  A entries. This is retrospective assignment before the forecast.
- Require the last B start within 8 s and a next marked B start in
  (0.5, 6] s. Count exclusions. Score B's next **recorded** start only,
  conditional on such a return. At 0.50, 0.75, ... 5.50 s if still
  pending, predict a start in the next .25 s. A return in the last
  quarter-second is the remaining probability mass. No selection by A.
- Baseline logistic hazard uses indicators for the clock step, last B
  period, elapsed / period, clipped to 3, number of B clicks arrived
  in this series, time since latest B click and counts of A and B starts
  in 8 s before the anchor. Include number of A entries since the anchor
  through this step (including ties). Add only indicators for age of the
  latest such A entry in [0,.25), [.25,.5), [.5,.75), [.75,1), [1,1.5),
  [1.5,2) s. Standardize continuous predictors on training ticks, leave
  indicators as-is. Sum negative log likelihood plus 2.5 times sum of
  squared slopes, free intercept.
- Primary gain: baseline minus updated negative log probability in bits
  of the observed return bin, summed over steps per return, averaged
  over returns within date then equally over dates. Also report per-step
  Brier score. Hold out whole dates in development. On transfer rotate
  entire A start trains independently within each recording's B span,
  preserving circular order and keeping actual B clicks and outcomes.
  Recompute both forecasts without refitting, 999 draws (seed 19),
  add-one upper tail. Report individual losses, date deletion, and
  sensitivity excluding returns within 100 ms of an A entry.
- Candidate only with ≥.02 bits saved in development and transfer,
  positive gain on each of the three transfer dates and after the
  100 ms guard, rotation tail ≤.05 and ≥10 returns on each transfer
  date. A nonpositive transfer gain fails here. Lesser gains or support
  are inconclusive. An effect at very short lags could reflect shared
  phase or attribution. Check an independent calculation before reporting.

Replay with Python 3.11+, NumPy, SciPy, xlrd 2.0.2 and external D.

```sh
python3 -I experiments/return_clock.py "$D" --details
```

If timing transfers, the next test needs waveform-confirmed onsets from
new paired tags with independent motion and continuous call coverage.

## Logged after first transfer, before diagnostics

Code dc6ea7f. Development saved .0058412 bits, transfer .0288154 bits
(.07085, .04205, −.02646 by date). Shift tail .010. Removing returns up
to 100 ms after an entry left .02845. The development floor and consistent
direction failed. The largest positive log-odds coefficient is actually in
the first 250 ms, contrary to the proposed short wait.

Probe common phase on those same cases only. Supply both models with an
additional clock that repeats only the A pattern in B's previous interval,
using the same six age bins. Project the pattern forward modulo the last
B period, using no new A times in this projection. Test the extra gain
from real timing alongside that rival. Also break down first-bin outcomes
(age <250 ms), report forecast changes per transfer recording, and
recompute the original score excluding returns within 250 ms of an A
start on either side. Use this last filter as a diagnostic only. Do not
change any decision criterion or use these cases as unseen again.

## Timing audit after the phase diagnostic

The phase adjustment left .00236 development and .02445 transfer bits.
A second reconstruction flagged one non-focal start within the last
2 ms of a development tick and none in transfer. Retrospective conflict
screening for such an entry could access a mark just beyond the tick.
Re-estimate both original models with the same 2 ms reporting delay for
all post-anchor A counts and age indicators in both sets. Keep elapsed
age relative to the forecast time. Count affected ticks. No decision
change. Caller attribution and eligibility remain retrospective.

## Before the two-tag correction

At [review](https://github.com/DenisSergeevitch/whales2human/pull/19#pullrequestreview-6430903407)
the maintainer found 30 of the original 523 with a disputed anchor
or return. My earlier competing-mark check was inside one recording.
Follow [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
and [#66](https://github.com/DenisSergeevitch/whales2human/pull/66).
Before selecting the seven S01 views, flag both role-1 rows for equal
length ≥4 clicks and all corresponding gaps within 2 ms on different
tags that day. This conservative screen allows chance matches.

Preserve each recording and the original timeline. Among formerly scored
trials abstain first for a disputed anchor or immediate next B start,
then for **any** disputed B in the 8 s count history, which includes
the previous period. No replacement or bridging. Show why each is lost.
Refit both date-held-out and pooled models including the phase and delay
diagnostics. Retain the same 133 transfer returns, features, controls,
weighting, penalty, seed and thresholds. Compare old and revised estimates
and recount independently. All outcomes already seen. No fresh holdout.
