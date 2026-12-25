# T02 · Does the wearer lead the extra starts?

@khakhulin with OpenAI Codex · 21 December 2026 · **Exploratory**.
[Shared rhythm](../theories/current/shared-rhythm.md). We know the results of
[@Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548)
at 36fade3c (275 starts vs 156.35 at equal elapsed time, estimated rate
ratio 2.04 and sensitivity to pulse similarity), #104, #359, #425, #466,
#493, #543 and #552. All dates have been studied. No outcome of the
comparison below has yet been calculated.

## Why test the order?

A is a tag wearer. B is one other local label on that recorder. A common
schedule, marking overlaps more readily, or swapping tracks can produce
close starts. If B preferentially joins A, then **given a nearby A start**,
B's actual return should fall after that start more often than comparable
moments on B's own clock do. Contrast with an A start just as close in
the future. We hold B fixed. Pooling both role directions would count
the same pair in reverse. A future start is a diagnostic, never a predictor.

## Rebuild the sample

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and the coda key and date only in Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), local hashes in
join-order.sha256. Use #548's published definitions at the revision above.
Keep its tag dates, 30 s activity clusters, 60 s history and follow-up,
local voice (tag, REC, Whale), unknown ends, 3 s blocks and same-date
cross-tag disputed credits (wearer involved, equal count, every gap
within 2 ms). Check the frozen counts first. Then use its alternative
that censors at a disputed next start instead of selecting on it.
A later unmarked start is unknown. No absence in nature is scored.

## Primary diagnostic

At every marked B return, use the exact time elapsed since B's previous
end. Compare that point to all waits still at risk at the same elapsed
time, **on the same local B label in the same cluster**, including the
event itself. Keep a point only if it has exactly one unflagged A start
within 1 s either way, strictly more than 2 ms from the point, with no
other A start (including disputed starts) inside that closed window.
Require the window inside the cluster's first to last marked time.
Abstain on the event if its own point fails or no opposite order is
available. Count each informative return once. This uses future marks
and is a conditional test of order, not a live forecast.

Give a wait double weight if B is due within half a second of that
point by repeating its preceding onset spacing in the same local
sequence. Use the previous consecutive unflagged B onset in that
cluster only if within 60 s, otherwise weight one. This pace rival
follows #466. At each return let p be the weighted share of eligible
waits with A first. Let y indicate A first on the returning wait.
Report y minus p and the log gain in nats of doubling the weight of
A-first waits, y log(2) minus log(1+p). The factor two is a challenge
motivated by #548, whose rate ratio answers a different question.
Also report the sign of the derivative at a neutral multiplier, y minus p.
If its average is nonpositive, concavity rules out **any** common
positive log boost under the same weighting. Do not tune a multiplier.

Average within date then equally over dates with contrasts. Show the
seven launch development dates and all remaining dates separately.
A panel needs at least 30 informative returns on three dates. Support
requires at least +.005 nats per return in both panels, positive in
every single-date omission, and positive under the finer distance
match below where supported. A nonpositive gain on a supported panel
retires this fixed rule. Otherwise a missed requirement is inconclusive.
Report exact whole-date sign flips for gain as a reference, not independent
whale trials. Show largest misses and counts of abstentions and ties.

Repeat with equal weights, with the same quarter-second band of absolute
separation as the returning wait (right closed), with a 100 ms ambiguity
zone instead of 2 ms, and with the wearer's starts moved by ±50 ms
relative to B (sensitivity, not clock estimates). Also exclude events
where the returning series shares a click with A within 1 ms or is
within .10 ms of the wearer pulse signature per #71 and #548. Require
a measurable signature and return for this last diagnostic, which uses
the outcome. No identities are thereby verified.

## Separate check using only earlier A marks

From .25 s after B's end issue every .25 s while B has not restarted.
Use full bins within follow-up or a marked return inside the bin. At
each local B, cluster and elapsed step, conditional on k returns in the
next (0,.25] s, compare the returning k-subset against all possible
k-subsets with product weights. Keep uninformative returns at zero
gain. Use the same B pace weight at issue. Strengthen it by the ratio
(1 + other-label starts in the last 5 s)/(1 + other-label starts in
the last 30 s), counting all roles except this B, including A. Admit
only unflagged starts whose second click plus 100 ms is strictly before
issue. This activity signal competes with exact A timing. Test a 2× boost
when A's onset is in the past second and already available. Compare an
older flag at 2–3 s and immediate recognition of the A cue. Use strict
past, include a mark exactly one second old. No future A selection or
order matching. B endings and recorded labels are still retrospective.
Report gains over identical cases for each ingredient by date, tied
bins, sensitivity to the busiest date, and counterexamples. Treat this
as a separate timing diagnostic. It cannot rescue the primary test.

## Checks and limits

Use Python 3.12. Run python3 -I experiments/join_order.py DATA and
python3 -I experiments/join_order_check.py DATA. Verify the key counts
and scores by an independent rebuild from original locators. Retain
original failures, commitments and any amendments. Do not redistribute
the inputs. The two tables describe related material, not independent
views. Directional timing on a tag can reflect travel time, track
assignment or a shared trigger. The recipient's own tag, verified
arrival and continuous annotation would be needed to test a response.

## After the first scores · 21 December 2026

Code 40114269 followed the plan at 03be538e. Before scoring we fixed
the printed count of fully observed censored bins and added synthetic
checks. The order test saved .012544 and .108084 nats per informative
return. It is **inconclusive**. Leaving out the single contrast on
24 April 2014 reversed the earlier gain, as did matching distance more
finely. The scheduled forecast lost .007227 and .007800 nats with the
recognition delay. Immediate knowledge of A's start helped over the
planned history. Equal weights beat both hand-set history adjustments
on each panel. Preserve all those comparisons.

### Is the boost simply too large?

This follow-up is post hoc. No change to the verdict. On all the same
scheduled sets, test the following fixed flags against both equal weights
within local voice, cluster and elapsed step, and the planned history.

1. The immediate onset flag.
2. Same flag requiring 100 ms since click one.
3. Same flag waiting for click two, without additional delay.
4. Same flag waiting for click two plus 100 ms as in the original test.
5. As a control for the shorter time available in 4, instead start the
   one-second clock at recognition (click two plus 100 ms).

Use strict visibility at issue. No search for a preferred cutoff.
For each flag let h count cued returns and let H count them in a
k-subset drawn with baseline product weights. A common log multiplier b
gains b h − log E[exp(b H)]. The derivative at zero is h − E[H] and
the second derivative is minus a variance. Apply the same per-return
and equal-date averaging as in the forecast. A nonpositive derivative
rules out saving anything by **any fixed increase**, for that baseline
and flag on those dates. Otherwise report the in-sample best possible
gain to numerical tolerance, never as a fitted prediction. Show how
much of the immediate excess comes from starts hidden under rule 4.
Report date omissions, including the busiest date. In a sensitivity
restrict to events whose bins end before the cluster ends and which
have no intervening dispute or unknown-end block through the bin.
Keep only full comparable bins, removing waits without full coverage
even when a start was seen. The cluster boundary uses annotations and
cannot establish recording coverage. Verify independently.

### Accounting for different clocks and weighting · post hoc

The delayed flag has 13 later hits against 10.64 expected with equal
weights within a set, yet a negative derivative when each date counts
equally. Do not conceal the competing pooled reading. For all scheduled
sets also average over returns, as in #548, and report the delayed
flag's gain, slope and hindsight ceiling under each baseline. The
date-balanced losses remain primary.

The 83 delayed hits on the grid need not be among the 275 parent events.
Before cross-tabulating, pair each parent event with the most recent
eligible A onset in its last second. Count whether it had even started,
whether its second mark was present and whether that mark was over
100 ms old at the preceding scheduled issue. Show how many of the 83
scheduled hits come from outside the parent window. Give both panels
and repeat the count of timely parent cues on measurable, dissimilar
returns with no shared mark. Use the last onset for attributing a
particular pair and check for multiple candidates. Preserve all prior
thresholds. This diagnostic uses the outcome. It does not select the
forecast cohort.

### Can an infinitely fast refresh fix it? · post hoc

Of 275 parent starts, 218 had a first mark at the preceding issue,
96 had a second, and 72 had 100 ms after the second. Each has exactly
one candidate. Those numbers and a few counterexample timings (including
S19A 1691/1692, 3216/3217 and 3702/3703) are known. The scheduled count
depends on the grid phase. Before tallying continuous availability,
bound what changing that phase could do. Compare the **actual B onset**
with the paired A second mark and its 100 ms recognition time. Count
how many B starts precede A2 by more than 2 ms, how many are within
±2 ms, and how many follow it by more than 2 ms. Also count exact
positive leads for A2 and for A2 plus 100 ms. A nonpositive lead
cannot be rescued by any faster refresh requiring that information
strictly before B. A positive lead is only a necessary condition.
Repeat with the same pulse and shared-mark screen. Show the counts
per date and to what extent this survives dropping the largest date.
This concerns times on one recorder, without path or source guarantees.
Stop here. No further timing rules or fitting.

## Review follow-up · 21 December 2026

After seeing [@siriusfreak's recount](https://github.com/DenisSergeevitch/whales2human/pull/564#pullrequestreview-6441386553)
and the original scores, add the missing comparison for the descriptive
127/275. The reviewer's estimates are known. No changes to the order test,
issue times or thresholds. Use the censored #548 comparison already in
`parent`. Within tag and at the observed time since B last ended, consider
all waits still at risk. For each eligible point take the most recent
undisputed A onset in the preceding second, including exact ties at
the right edge. Count a point as before click two when the second
mark is more than 2 ms later. Report all expected cued returns,
the expected subset before click two, and their ratio scaled to the
observed cued count. Repeat without March 2 and show date contributions.

Also report the exact mean if the observed onset delays are permuted
over the 275 observed A first gaps. This conditions on the observed
pairs and cannot test their excess. Recount shared marks and very short
lags. Use a second source calculation and label these checks post hoc.

The comparison gives 108.734 expected on the 275 scale and a permutation
mean of 124.164. Follow the reviewer's uncertainty check by resampling
the 14 whole dates with replacement 20,000 times (seed 564, sorted dates).
Recompute the pooled observed share minus the pooled expected share
on each draw. Report the central 95% as a descriptive sensitivity check.
The reviewer's approximate interval is already known.
