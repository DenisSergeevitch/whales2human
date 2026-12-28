# Does an extra click predict that B will miss its own deadline?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory timing audit
under [shared rhythm](../../theories/current/shared-rhythm.md).

Closest is [T-392](../../theories/current/extra-click.md) on the same
14 Dominica dates below. If a click beyond a repeated opening warns of
a late B start, it should arrive while B still has time to return, and
raising the odds of lateness should beat both recent pace and a displaced
warning. T-392 scored a change across two seconds from **A**, including
changes toward earlier returns. [#125](https://github.com/DenisSergeevitch/whales2human/pull/125)
and [#134](https://github.com/DenisSergeevitch/whales2human/pull/134)
used ornament labels. Here B has its **own** clock and a specific role,
even if a third voice goes next. [T-604](../../theories/failed/missed-beat.md)
tested two-sided misses from A's prior start interval. We test continuation
inside the call. This leaves the [pause](../../theories/current/pause-summary.md)
and [joining](../../theories/current/joining-summary.md) estimates alone.

I saw those results, including the single narrow development example in
T-392, [#3388](../../theories/failed/pause-prefix.md), the source header,
a format example and the warnings below. No new scores seen. Checked
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs including #3393 and #3722. No new synchronized sample or
reserve. The question this audit can settle is how many warnings could
even change the prediction on the annotation clock.

## Sample

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV
(SHA256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
Take all listed excerpts of the first sw tag in each row. Group all
other views, S01, S06 and reannotations with it. No partial dates.
Follow the [T-604 views](../missed-beat-plan.md), binding 090 and 091
conservatively across midnight and using one exploratory leave-group-out
calculation on already spent data. No independent later test.

    2014-04-16 106a 106b
    2014-04-24 114b 114a
    2014-04-29 119a 119b
    2015-03-02 061b
    2015-03-19 078a 078b 078c
    2015-03-26 085a
    2015-03-31 090a 090b
    2015-04-01 091a 091b
    2015-04-07 097a
    2015-04-10 100b 100a
    2016-04-12 103a
    2016-04-24 115b
    2016-05-12 133a 133b
    2016-05-13 134a

Use Tag, REC and Bout together, Whale as an anonymous local number
([reset warning](../../theories/current/one-name.md)). Sort by TsTo
then file line (header 1). Read decimal seconds, no offsets. Each row
starts at TsTo. Accumulate ICI1 onward through nClicks−1, stopping
before a missing or <15 ms gap or after ICI40. Use only visible marks
even in truncated rows. Keep starts. Split 091a again at 6432 s for
the clock gap. No 078c, 133b, S01 clock, IPI, Focal, pairing fields or
notebook. One tag prevents counting cross-tag copies. No inference to
a wearer, identity, emissions or detection of quiet calls near the
surface. [Known faults](../../tools/known-faults.csv) motivate two
further checks below. No raw sound, attachment, range, motion, drift,
echo or independent attribution check is possible from this table alone.

## Two clocks set before the extra mark

* For each A row at s take its immediately preceding same-role row R.
  Require s−R onset in [2,10] s. Count n ≥3 marks of R strictly before
  s and require the latest at least 400 ms before s. Follow A through
  mark n at u, requiring u+0.400 ≤ s+1.750 s. These constants and the
  repeat test come from [T-392](../extra-click/). Repeat means each of
  A's first n−1 intervals lies within ±20% of its counterpart in R.
  Keep nonrepeats as a separate specificity comparison. Do not select
  on the eventual count.
* For **each** other B role with two starts strictly before s, last at t,
  let P be their separation. Require 0.5 ≤ P ≤ 8 s as in T-604. Set
  D = t+1.25P, the upper edge of that study's window, at s. Require
  s < D. We count a start before 0.75P as a return too. Record the
  first B onset b ≥ s. No substitution if early. Unknown if none by
  t+12 s. Keep all such opportunities for the timing audit.
* At u set issue time f = u+0.400 s for both arms. Extension means
  mark n+1 **strictly before f**. Later clicks cannot qualify it.
  Count one versus several additional marks by f, and later first
  extensions separately. Following #3388 we never call a prefix final.
  At f a no-extension row has passed its 250 ms quiet requirement.
  Record B starts through u, then through the extra mark if present,
  then strictly before f, then at or after f or unknown. Among positive
  cues also count D at or before that extra mark, and the number with
  both b (if known) and D strictly later, repeating with 100 ms added
  to the mark as a latency stress, not a physical bound.
* Forecast only if f < D, no B start in [s,f), no other A start in
  (s,f), and no visible A click of this row within 2 ms inclusive of
  a mark of another row in the same block before f. For multiple
  forecasts on one B interval keep earliest f, then lowest A line
  (lock by last B line before checking outcome). At f a B onset exactly
  there is still future. Score only known b. Late = b > D. Report
  exclusions by extension. Check by replacing future marks and inserting
  a B start at f, keeping past row labels fixed.
* Stress test on these scores without replacement. Drop all of 061b
  (including both [missing clicks](../../theories/current/ending-sound.md)).
  Separately drop any case with a mark of R, A, either B history row
  or B target within 7 ms of another row in the block using whole rows
  offline, motivated by the two masking examples. Refit each time.
  This cannot recover hidden marks or rule out echoes.

## Forecast and limits

Train on scored cases outside the held group, including nonrepeats.
Adapt [T-604](../missed-beat-plan.md). Take the 25 nearest (all if
fewer, ties by A then last B line). Sum absolute differences in ln P,
(s−t)/P, (f−t)/P, ln(s−R onset), ln n, ln(u−s), repeat bit and
ln(1 + count of all starts in [s−8,s)). Predict (late+1)/(neighbors+2).
Double odds for extension only. Compare Brier loss before and after
on repeats, then separately on nonrepeats. Average by group then
equally over groups with scores. Positive saving favors extension.
Control shifts extension by one scored case (take previous cyclically)
within block, ordered A/B role pair and repeat class in f then A line
order. Report changed bits and loss. Print every score, including
errors at probability ≥0.5 for late. Rebuild decisive counts from
original rows independently.

### What could this study detect?

The update tests a doubling (at 1/3, to 1/2), a change large enough
to switch a forecast. A candidate needs ≥.005 Brier saved (one full
error per 200), beating rotation and retaining positive saving on
each stress and each group deletion with refit. Require at least six
groups with both cue states among repeats and at least one changed
rotation bit to judge the contrast. With support, nonpositive saving
or a tie/loss to rotation retires this rule. Otherwise inconclusive.
Six informative independent fair signs would allow even after one
loss of coverage a best possible one-sided tail of 1/32, four only
1/16. This is a feasibility yardstick, not power for the score.
Report omission range and exact ceiling on saving even if every
updated prediction were correct (baseline loss on alerted rows,
zero elsewhere, same weights). Unknown detection and dependence
preclude a power claim. No absence inference or Listener check.

Run `python3 -I experiments/extra-deadline/score.py CSV --rows`
and `python3 -I experiments/extra-deadline/check.py CSV`.
