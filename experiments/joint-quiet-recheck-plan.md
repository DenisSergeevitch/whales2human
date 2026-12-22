# Plan: does joint settling survive a pre-level-matched null?

Owner @aklto with Claude Code (recheck lane). Parent:
[T02 · Joint settling](../theories/current/joint-quiet.md), merged in
[#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112).
This plan is committed before any new number is computed.

## Status: exploratory recheck on reused data

I have read the merged page and replayed `recount_quiet.py`. It printed
111 / 92 / 51 and the equal-date rates 42.5% joint, 11.25% shifted (±12 s),
35.625% re-paired and 8.125% for the −4 s check. No other outcome on these
data has been seen. All tests below reuse the same four dates
(2014-04-29 119a/b, 2015-03-19 078b/c, 2015-03-31 090a/b, 2015-04-01
091a/b). This is a sensitivity analysis of a rival explanation, not a
confirmation or a biological replication.

## The rival explanation

The rule is a ratio: post block [2,4) s must fall below 0.8 times the
pre block [−2,0) s on both tags. If the 2 s before an external coda is
unusually busy on the tag (the coda arrives during a burst of movement,
or the tag shakes), the post block will often be lower by regression to
the mean, with no response to the coda. The ±12 s shifted controls do
not hold the pre level fixed, so they cannot exclude this. The low −4 s
rate (8.125%: [−2,0) is rarely quieter than [−6,−4)) hints that [−2,0)
is elevated. Expected direction under the rival: cue pre blocks sit
above the median of the same tag's shifted pre blocks, and pre-matched
controls pass the rule about as often as the cues.

## Units and inputs

Unit: one cue = one disjoint matched external-coda pair (the merged 51),
grouped by date (4 dates). Inputs: S19A retagged CSV (SHA-256 17b37605…)
and S06 v2 prh10 files for the 8 tags (hashes as in `recount_quiet.py`).
Pitch at 10 Hz, onset index ceil(10·TsTo), block change = sum of 19
absolute successive differences over 20 samples, pre = samples
[i−20, i), post = [i+20, i+40). Same release-stop and break exclusions
as the merged replay (constants copied with credit). New code, written
separately; the 51 cue rows are rebuilt by my own selector and must
match the merged row IDs.

## Test 1 (primary): pre-matched joint null

For each cue, candidate controls shift **both** tags by the same δ,
integer seconds, 10 ≤ |δ| ≤ 300. A shift is valid when both windows pass
the same coverage exclusions. It is matched when each tag's control pre
value is within a factor 1.25 of that tag's cue pre value
(|ln(Pc/Pe)| ≤ ln 1.25). Abstain on a cue with fewer than 5 matched
shifts or a zero cue pre value; report abstentions.

Score: equal-date mean of the joint pass rate, cues vs controls (control
rate per cue = fraction of its matched shifts where both tags pass).
Uncertainty: 10,000 draws picking one matched shift per cue; p = share
of draws whose equal-date rate ≥ the cue rate. Report per date and with
2015-04-01 removed.

**The joint settling claim fails this test** if the equal-date gain over
pre-matched controls is below 10 points (the merged plan's threshold) or
p > 0.05. It survives if the gain is ≥ 10 points, p ≤ 0.05 and the gain
stays ≥ 10 points without 2015-04-01.

Diagnostic (also fixed now): the percentile of each cue's pre value among
the same tag's valid shifted pre values (same δ range). Median percentile
above 0.5 on both tags supports an elevated pre block.

## Test 2 (secondary): single-tag cues on other codas, same tags

Different events on the same deployments: codas with Whale > 1 and
Focal = 0 on the 8 tags, 5–40 clicks, positive gaps, not among the 111
matched rows, taking on each tag the earliest coda after ≥ 8 s since the
previous taken one. Single-tag rule post < 0.8·pre against the same
pre-matched shift null (single tag, factor 1.25, 10 ≤ |δ| ≤ 300, ≥ 5
matches). Equal-date gain with the same 10-point / p ≤ 0.05 threshold.
Also report the unmatched (any pre level) ±12 s single-tag gain, so the
size of the regression effect is visible. Same recordings, so this is
not independent of Test 1's dates.

## Closest open PRs (searched before scoring)

Searched open-PR titles and bodies for joint quiet, settling, pitch,
posture, both tags, external coda, shifted controls and #1112/#454. No
open PR rechecks #1112 or tests pitch variation after a coda.

- #809 (@weals-theater): a last-click advantage in wearer activity
  appeared only where shifted controls overlapped another wearer coda.
  Same lesson (shifted controls can mislead); different outcome and cue.
- #576 (@Oyshoboy): buzz length did not improve a heading–pitch
  dispersion forecast. Pitch outcome, but buzz cue, not a shared coda.
- #1098 (@eugeneasib, the #1112 author): chains of search trains versus
  time-shifted recordings. Different outcome; shows shift-null limits.
- #383 (@khakhulin): two-tag click order on the same March 31 pair.
  Same date, different question.

This section was added after the first plan commit and before any new
number was computed.

## What this cannot exclude

Shared stimuli, synchronized swimming and wearer clicking are untouched.
Matching on pre level does not match pitch trend or dive phase. Four
dates, one of which holds one cue, give little power.
