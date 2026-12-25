# Does a change of opening predict a change of follower?

Local exploratory T02 follow-up by @rtalyutin with OpenAI Codex. Dec 22, 2026.
Previously seen: #302, #1084, source headers, counts and label coverage, and
the summaries of #111, #158, #165, #230, #278, #490, #583, #668 and #1050.
Earlier studies include predicting a follower by resemblance to a candidate
or to the caller's archive. Here ask if a caller breaking its own last
opening pattern predicts a switch away from that turn's follower.
No outcomes joined to this rule before the local plan. No fitting.

## Scope

Read S19A only, CSV SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
from Assayag et al., commit aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93.
Round timestamp and gaps to nearest microsecond, decimal ties to even.
Use exactly one tag per day and never cross Tag/REC/Bout. Other versions
and simultaneous tags are not extra evidence. Use local Whale labels,
not animal names, on all rows regardless of Focal. These are annotated
marks on one recorder. No sound paths, hearing, precise cross-tag timing,
movement, addressee or silence can be inferred.

Development days (S01 overlap), one tag each:
2014-04-16 sw106a, 04-24 sw114b, 04-29 sw119a, 2015-03-02 sw061b,
03-19 sw078a, 03-26 sw085a, 03-31 sw090a.
Separate spent replay with fixed settings, largest available tag by row
count on other dates: 2015-04-01 sw091b, 04-07 sw097a, 04-10 sw100b,
2016-04-12 sw103a, 04-24 sw115b, 05-12 sw133b, 05-13 sw134a.
All used before. No unseen confirmation. No settings selected on replay.

## Prediction and target

1. At focal mark A's third click (any local sender), require both first
   gaps in [15,600] ms. Only these first two gaps enter. Reject any ties
   in starts from 30 s before A onset through click three inclusive,
   and any new onset after A onset through click three inclusive.
   Order by TsTo. Use all preceding starts in the closed 30 s lookback.
2. Take the two most recently heard distinct labels other than A in
   that history. Require both. Find X, the immediately preceding mark
   of this sender in the history. Require a valid opening as for A.
   The very next mark after X must be one of the two candidates, 100 ms
   to 4 s after X's third click inclusive. This is the prior follower F.
   Discard a trial if it fails these requirements. No target information
   enters this construction.
3. Divide each of A's first two gaps by their sum. Compare to X's two
   fractions. If either differs by a factor strictly over 1.15 (as in
   #1084, here applied to the prefix), choose the other candidate.
   Otherwise choose F. Compare against always choosing F and always
   choosing the most recent other label. At forecast time no start
   later than click three is available.
4. Score conditional on the next recorded onset being unique, 100 ms
   to 4 s inclusive after click three and one of the two candidates.
   Never skip a competing mark. Report all exclusions, including repeats
   by the sender and no timely annotation. Count hits per decision too,
   giving neither rule a hit outside the scorable subset. This second
   quantity is yield, not evidence that an unmarked animal was silent.

## Failure and checks

Primary: mean across scorable development dates of accuracy gain over
F, in percentage points. For a useful forecast require +5 points,
a positive gain on every leave-one-date-out run, and positive overall
gain against recency. Require >=30 scored choices across >=4 dates,
with >=10 changes of forecast across >=2 dates. With less support call
it inconclusive. With support retire the rule if any effect criterion
fails. Report a descriptive exact inclusive date sign-flip tail, raw
counts, both cue classes, and omissions including 2 March.

- Check a stale cue by substituting the preceding change X vs Z for
  A vs X. Z must be the immediately preceding same-role mark before X
  in this same 30 s history with valid opening. Compare on common rows.
- Within one group, sender, F and alternative, compare change vs repeat
  rates of switching followers on strata with both cues. Equal strata
  within each day, then equal dates. Also report the greedy first set of
  scored trials with no shared X, F occurrence, either candidate's latest
  occurrence, A or outcome, ordered by A time within group.
- As sensitivities remove marks with starts at or after 30 seconds before
  known release flags, using only development tags with flags (sw106a
  30655, sw114b 23390, sw119a 33470, sw061b 26830, sw078a 35600, sw085a
  34260); and require 300 ms instead of 100 ms after A's third click.
- Assignment audit only. For A and the two latest candidate calls require
  all three initial IPIs positive, range <=0.10 ms within each and all
  three medians separated by >=0.25 ms. Count cases where the next call
  also passes the range check, is within 0.10 ms of the labelled
  candidate, and >=0.25 ms from the other two. Check X and the actual
  prior F occurrence for the same stability as a further restriction.
  No IPI enters a forecast. These screens cannot prove caller identity.
- Require positive transfer, disjoint and within-stratum contrasts
  and an advantage over stale predictions before promoting a passing
  rule. Report missing support. Verify prefix invariance by dropping
  all later marks and independently reimplement case selection and
  prediction. Print all worksheet lines with --cases. Reproduce using
  python3 -I experiments/returning_partner.py ../retag.csv --cases.

### Input correction before scoring

The range inventory after the first plan found IPI 65535, a missing
value documented in S19A / #71. Reject it in the pulse screen. Also
report literal-positive screening alongside it. Use both historical
X and prior F against their respective reference medians with the
same within and cross-role tolerances as for the scored outcome.
