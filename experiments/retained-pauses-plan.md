# Does onset age still win if no next start is required?

T-866 · @weals-theater with OpenAI Codex · 21 December 2026.
Retrospective transfer on previously studied recordings.
[#866](https://github.com/DenisSergeevitch/whales2human/pull/866) and
[#925](https://github.com/DenisSergeevitch/whales2human/pull/925)
conditioned on a marked return within 30 s. In #925 Start beat Prefix
by .02406 bits per gap on seven later dates. I predict this advantage
will survive on two May dates when keeping complete 30 s windows
without another wearer start. The rivals are selection on a future
return, a shared trigger, and a time model calibrated for active bouts.

[#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
and [#864](https://github.com/DenisSergeevitch/whales2human/pull/864)
include terminal clocks 1–8 s after wearer onsets. #516 and #738
study relative hazards. Here freeze the #925 models on earlier dates,
use the **end** grid and score the same predictions with and without
nonreturns. We know published May results, file lengths, roles,
overlaps and #925 scores. No May scores yet for this comparison.

## Frozen inputs and clock

- Train once on Assayag et al. and DSWP [S19A](../SOURCES.md#s19a-retagged-deployment)
  at aab40e2b, the original seven development dates and 991 gaps of
  [#925](https://github.com/weals-theater/whales2human/commit/6ed3088f9ca4e0f67466cf8b95d64705e784205c)
  and [#866](https://github.com/maxoon-netizen/whales2human/commit/1bafb719627750b94bca248476079f5c5cfb7215).
  No recalibration, model selection or May fitting. Preserve training
  scales and gap conditioning.
- Test Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) on
  20 and 23 May 2018. Verify [sheets](inputs.sha256) and [audio](may-audio.sha256).
  Keep #794's 17 files, 399 rows and 228 wearer credits or stop.
  Skip mixed or missing roles and disputed sw140b 27 and sw143a 8.
  The launch split already omits b19/21/26 overlapping views.
- B is Focal 1 and A pools 0 on the same sheet. Treat first-sheet
  times from column five as seconds from file start, nearest 60 kHz
  sample. Use full marks in row order for B end, count and duration.
  Sort rows by start, then row. Exclude B anchors with a subsequent
  B start already at or before this end. Never join files. Grant B
  end and row membership, role labels and timing. A marks must
  strictly precede each forecast.
- Require **30 s of audio after B end** even for early hits. Issue a
  probability every 250 ms from this end until a new B start in
  [t,t+250 ms) or 120 bins. A start exactly 30 s out is outside,
  no 121st bin. A recorded window without a new B label gives an
  all-zero path. This is sequential scoring, not a single forecast
  at the first bin. Audio duration cannot certify annotation completeness
  or silence ([#890](https://github.com/DenisSergeevitch/whales2human/pull/890)).
  No independently identified caller, hearing or movement.
- Compare M0 (B history, elapsed time), M1 (also 30 s A rate and absence),
  Start (M1 plus latest A onset age), Prefix (M1 plus activity estimated
  by a 250 ms pause and provisional ending age), Click (M1 plus latest
  pooled A click age). Use the same age bands as #925. Use available
  history back to file start. No outcomes supplied to any forecast.

## Score and failure

Sum the difference of Bernoulli log scores in bits over each anchor.
Average anchors within each day, then weight the two dates equally.
Primary contrast Start minus Prefix. Require ≥.02 bits per anchor
overall, positive on both dates, and positive over M0 and M1 on
both. Require greater than the 95th percentile of 199 controls shifting
all A starts in each file by one common uniform 25–75% of FLAC length,
wrapping starts, preserving each train, rebuilding Start and Prefix
with models fixed. Use NumPy default_rng(92537) in sorted file order
one draw per file including empty A streams, rounded to samples.
Require ≥10 marked returns per day and ≥2 nonreturns in distinct
files **per day**. Otherwise the selection test is inconclusive.
One joint decision. No independent-bin inference.

Report separately returns, nonreturns and their additive contributions
on the full denominator. Show gains per 1,000 clocks, event and waiting
terms, omissions of each file, largest losses and where winners change.
Repeat with all complete 8 s horizons (32 bins), with right censoring
at each last complete quarter second up to 30 s (separate truncated
windows), and dropping a15 and a16 together for disputed cross-tag
credits. Report how many complete horizons extend beyond the last
mark of either role. Extra checks cannot rescue the main decision.
Reconstruct independently from pinned files. Next need adjudicated
activity and silence with known source assignments on new encounters.
