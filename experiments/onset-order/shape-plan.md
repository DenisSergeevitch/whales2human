# T02 · Why did 32 of 40 pairs shorten together?

[PR #1224](https://github.com/DenisSergeevitch/whales2human/pull/1224)
· @Nafarion with Codex · 2026-12-22. Exploratory follow-up to the
[onset result](../../theories/failed/onset-order.md). We know every
original outcome including 35 earlier and 34 later shortenings, 32
joint, and only one joint on five sw103a pairs. The new comparisons
below are fixed before computing them. No new test set or new individuals.
Keep the original forecast, score and post hoc designation intact.

## Same sample

Inherit the [original plan](plan.md), pinned hashes, exclusions,
annotation clock and local role caveats. Use all reciprocal scored
row pairs once, separately on S01 (106a, 114b, 119b, 061b, 078a, 085a,
090a, seven development dates) and S19A (103a, 2016-04-12).
Never pool sources. No spent dates, alternate tags, other reannotations
or partial dates. No role is identified as a listener. The pair analysis
is retrospective because both continuations and conflict checks matter.
Shortening means third gap < mean of first two, also test ≤80% of mean
to guard against tiny changes. Count exact W03 split fives descriptively
only. A completed call type would leak the answer.

## Three competing explanations

1. **High individual rates.** Compute the forced lower bound from the
   margins and expected joint count pairing earlier and later outcomes
   uniformly. Repeat within date, then date × the two ordered opening
   classes (long if both gaps ≥200 ms, following the W03 opening band
   and the original 300 ms ceiling), then REC × ordered roles × classes.
   Give exact upper tails by convolving hypergeometric counts and report
   how many pairs can vary in joint count. This is conditional on the
   observed successes, assumes exchangeability and ignores serial effects.
   Require ≥20 pairs in variable blocks over ≥3 dates and tail ≤.05 in
   the date × classes and REC checks for an excess robust to context.
2. **Ordinary opening shape.** For each member estimate shortening
   from S01 rows on *other* development dates. For 103a use all seven
   S01 dates. Reference rows have the same regular first two gaps and
   scored fourth criteria, no other annotated start within ±250 ms of
   their start, no competing mark within 2 ms of the first four clicks
   through fourth +2 ms. This cannot establish solitude. Compare the
   unstratified reference frequency with the frequency for the member's
   own long/other class. Multiply the two estimated probabilities per
   pair (conditional independence model). Use empirical fractions, no
   smoothing. Require ≥10 references per estimate or abstain from that
   comparison. Report counts and Brier errors for the joint event, mean
   within then across scored dates. Call this simple explanation adequate
   on S01 only with ≥30 supported pairs across ≥3 dates, total within
   10 percentage points, ≥.01 Brier gain and positive gain after deleting
   each target date and refitting without it. On 103a report separately
   and flag discrepancy >10 points, no generalization from one day.
   Stress with 15% calipers on *each* of the two gaps (larger/smaller
   ≤1.15, same 10-row floor) and a same-date reference excluding the
   target REC. Repeat the primary model for the 20% shortening criterion.
3. **An available cue.** On the original directed forecasts at B3
   (including nonreciprocal ones), can an already marked A4 improve B's
   shortening forecast beyond B's opening class? Require a regular A
   prefix, A4 within 500 ms of A3, ≥50 ms before B3, first four A marks
   uncontested within 2 ms through B3. Use the other-date class rate p
   for B versus 0.8p + 0.2 times A's binary shortening. Count issued,
   contested and scored separately. Never use A's eventual length. Score
   Brier gain as above with ≥20 scores on ≥3 dates and ≥5 of each cue,
   ≥.01 gain and positive gain in every refitted date deletion. As a
   retrospective control, compare A4 arriving ≥50 ms *after B4*. Check
   prefix invariance. Rerun pair counts under the original ±2 ms shifts.
   Unknown paths and movement prevent a response claim even on success.

Report failures and per-date counts, including the largest date.
For any support failure call the corresponding inference inconclusive.
Recount from the CSV independently. Use the [original replay](../README.md#onset-order-at-click-four)
then `python3 -I experiments/onset-order/shape.py S01.csv S19A.csv --details`.

## Diagnostic after first scoring

The primary class model estimated 28.34/40 but lost on Brier error.
The 20% check gave 17 joint events, 16 with two long openings. All
11 other/other pairs shortened, none by 20% in both. I have seen the
row IDs, including nearby starts in one REC. Keep all rules above.
Describe these same data by counting REC contributions, dropping the
largest REC(s) one at a time and distinguishing exact W03 split fives
from other shapes among the 32. Measure the median smaller fractional
decrease within a pair by opening group, and count how many of the
32 have neither fourth mark available 50 ms before the other third.
For the 20% result also repeat the date omissions and show which
reference rows replicate the opening contrast. This checks interpretation
after selection. It is not an independent prediction.
