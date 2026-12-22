# T02 · Does a pair of transients after a pause predict the next wearer mark?

@weals-theater · 21 December 2026 · exploratory. Both S04 dates, their waveforms,
marks and outcomes have been used. We know #794's change of sign across May
dates and the cost of waiting for a labelled opening. This plan precedes scoring
the new audio feature. #737 and #794 use annotated events, #404 looked for
unmarked trains and #748 studied role labels. Here the candidate comes from
the waveform available at the clock, regardless of any later coda or role.
A pause could distinguish a new exchange from ongoing activity. The stronger
rival is that pulse density, ordinary pairs, level and the wearer's own cycle
already supply the information. Another possibility is a continuation by
the wearer. No source is identified by this detector.

## Opportunities

Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings), May 2018,
the 27 launch XLS in inputs.sha256 and matched mono FLAC in may-audio.sha256.
As in [#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
keep first sheets with all column B roles binary except disputed sw140b 27
and sw143a 8. No extra views. Column E onward is time from clip start,
rounded to microseconds. At every multiple of 200 ms in a clip take the
most recent Focal=1 row start at or before t. Require age 1 to 8 s inclusive
and audio through t+200 ms. Score any new Focal=1 row beginning in
(t,t+200 ms], including clocks without any later mark. A zero means no such
entry. Earlier wearer marks are oracle history, potentially annotated using
later context. The recipient proxy is this sheet's wearer role. The candidate
caller is unknown and could be the same animal. No assertion of reception,
silence, motion adjustment or biological response is possible.

## Single acoustic prediction

Reset at each file. Use signed 16-bit PCM units at 60 kHz, forward zero-state
SciPy butter(3, [2000,24000], btype='bandpass', fs=60000, output='sos')
and sosfilt. At integer j ms report mean square E[j] for 60 samples in
[j-1,j) ms. Starting at j=210 compare E[j] strictly above 16 times the larger
of 1 and the median of E[j-209] through E[j-10] inclusive. The initial
above-threshold bin or a false-to-true crossing is accepted if at least
25 ms since the last accepted crossing. Ignore partial bins.

For a qualifying pair take consecutive accepted crossings 50 to 300 ms apart
inclusive. Require first j >= 610 and second <= t. D means any such pair
with first age in [200,800) ms. R requires that same pair also have no
accepted crossing in (j-400,j). Thus the pause adds a distinction within
ordinary pairs. Z is R evaluated at t-1000 ms, including its release rule.
No later peak search or annotation enters these flags. All thresholds are
fixed engineering choices. Expect a **positive** R coefficient.

## Comparisons and decision

Fit separate logistic regressions on May 20, test May 23 untouched by fitting.
Minimize summed natural log loss plus half the sum of squared slopes,
unpenalized intercept, no scaling beyond that specified. Counts cap at 5.
Age intervals below are left closed, right open.

* H has an intercept, 14 half-second one-hot bins for wearer age from 1 s
  (include 8 s in last), preceding inter-start gap capped at 10 s divided by
  10 s (1 if missing), observed gap within 0.5 s of age inclusive, wearer
  start count in [0,8) s and wearer click counts in [0,200), [200,800) ms.
* B adds to H the accepted crossing count and log(1+maximum E)/20
  (zero if empty) separately for each of those two ms windows, and D.
  Primary comparison B+R against B. Also compare H and B+Z on the same clocks.
* Diagnostics only. Add to both B and B+R an oracle indicator for any
  Focal=0 start aged [200,800) ms. Tabulate R against that indicator,
  including positive targets. Reverse the date direction as sensitivity.
  Refit excluding both sw140a 15 and 16 (competing credits in #202/#794).
  Also score fixed predictions separately with no wearer click in [0,1000) ms,
  with a sheet entry of either role in [t+200 ms,t+10 s] (retrospective coverage
  check), and thinning eligible clocks greedily from earliest per file with
  spacing >= 1200 ms. Recompute R requiring the second by t-20 ms as a timing
  guard, refitting its coefficient and the rest. No selection among variants.

Primary gain = 1000 times mean log probability of the observed outcome
under B+R minus B. Require at least +1 nat per 1000 on May 23, positive
training slope and a win over H and B+Z. Failure retires this prediction.
Require at least 10 R clocks on each main day or call it underexposed.
For a candidate also require positive gains on reversal, every deletion
of one test clip and the ambiguity, timing, coverage, thinning and
wearer-activity checks. Otherwise call any apparent gain inconclusive.
Report clip deletion ranges and date breakdowns as influence checks.
Two reused dates cannot support population uncertainty. No tick-level tests.

Run python3 -I experiments/pulse_reset.py DATA with DATA/S04. Report file
flow, clocks, events, exposures, hits, losses and individual misses. Check
prefix invariance and independently reconstruct the central counts and score.
A result needs new dates with localized sources, continuous coverage and
synchronized movement before any listener interpretation.
