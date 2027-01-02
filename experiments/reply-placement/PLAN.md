# T-1943 · Where a missed reply falls in a bout

2027-01-02 · @Shetalin with OpenAI Codex · exploratory reanalysis

At the later deadline, check whether any recognized reply started from
the onset of the wearer's coda through its half-cycle deadline, inclusive.
Does a missing start help locate underestimates in a forecast of the
next ten seconds of tag motion? Perhaps whole bouts have both more missed marks
and more motion than the model expects. Keep the number of misses in each
bout and check their positions.

**Order of decisions.** This public record follows the local calculations.
We knew [@ormeilu's result](../../theories/failed/reply-deadlines.md)
including the leverage of 115b. We first specified how to count ambiguous
starts, then how to score them after checking that some could affect the
comparison. After seeing the scores we added complete date removal with
refitting and considered all positive increments. After seeing a common
interval for the half-cycle rule we added the within-bout comparison for
that rule. The 1° example illustrates the interval. None of these stages
provides independent confirmation or changes the earlier failure.

## Rebuild the same cases

Use the [original plan](../reply-deadlines/plan.md) and
[implementation](../reply-deadlines/score.py) at
[85d4fe70](https://github.com/DenisSergeevitch/whales2human/tree/85d4fe709a205f403c463261b3b968cf19998873/experiments/reply-deadlines).
Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
on Dominica Sperm Whale Project recordings as released, without the
[later row repairs](../s19a-rows/README.md), and Jacobs et al.'s
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Check [SHA-256](../inputs.sha256)
before parsing. Use one tag per date by suffix. All dates are reused.
Exclude every other tag, partial view, excerpt and reannotation. No
cross-tag or uncertain joins. No independent reserve.

| Year | Month-day and tag suffix |
| --- | --- |
| 2014 | 04-16 106b, 04-24 114b, 04-29 119a |
| 2015 | 03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a, 04-01 091b, 04-07 097a, 04-10 100b |
| 2016 | 04-12 103a, 04-24 115b, 05-12 133a |

1. On each tag order by TsTo in seconds then CSV line. A is the wearer
   (Focal 1), a possible listener after its own coda. For each A starting
   at s take all starts in [s−60,s) as history. End is start plus the sum
   of the first nClicks−1 ICIs in full precision. Require history and A
   to share Bout with binary Focal, Whale present, distinct starts,
   at least two clicks and all required gaps present and ≥15 ms. Reject
   any prior end ≥s. Require two earlier A and an earlier other (Focal 0).
2. B is the local Whale label of the latest earlier other. In history
   take adjacent A then B pairs with a positive gap from end to start.
   Require two. Set R to the mean of the last two such gaps. Set H to
   one quarter of the interval from the second-last earlier A end to
   the current end e. Require the last two prior A ends and e to increase,
   and both delays in (0,10] seconds. Stop if the acoustic screen differs
   from the published 160 cases. Two tags with zero cases, 106b and 133a,
   need no motion file.
3. Forecast at **t = e + max(R,H)**. Consider all nonwearer starts of
   label B in this Bout in [s,t], including overlaps. At t, score both
   deadlines by the earliest recognized **start**. A miss means none
   at or before e plus that delay. An answer recognized after the earlier
   deadline can still count for it. The parent also checked ends by each
   separate deadline. That changes the event.
4. Allow recognition anywhere from first through last click. Use every
   positive interval for these replies, including short ones. Stop on
   incomplete replies in this replay. Check first, second and last click
   separately. For exact bounds, one recognition time per marked row
   governs **all** its uses and both deadlines. Sort its distinct decision
   times before its end. Recognition can hold at any suffix including
   none or all. At or after its end it must hold. Enumerate the product
   across rows. The number of assignments gives no probabilities.
   These are limits on retrospective labels. Future ends constrain the
   enumeration only. No detector, caller identity or hearing is verified.
5. Use raw M and p in file seconds from sample zero at 10 Hz with zero
   offset. Bound wear by [deployment estimates](../behaviour-labels/deployments.csv),
   the file and a lower limit of 5 s. Require [s−60,t+10) inside, including
   the 2908 s upper bound for 115b. Use ceiling indices on both ends
   of half-open intervals. Require finite p and M on [t−30,t+10), and
   p ≥5 m on [s,t). Count shallow exclusions. Stop on any other loss
   or undefined angle, or if the date and flag counts fail to reproduce.
   This complete-case check uses follow-up availability.

## Score and try to break the result

Split [t−30,t+10) into four consecutive 100-sample blocks. The angle in
degrees between first- and last-ten-sample means of M is the outcome in
block four. Model X uses block three's angle, mean p and last minus first p,
counts of A, B and other history rows, R, H and e−s. For a retrospective
control predict block two from block one with the same acoustic features,
including two cases where block two ends after s.

For each date fit on all rows of other dates. Standardize by training
means and population SDs (use 1 for zero SD). Minimize summed squared
errors plus 10 times the sum of squared slopes, intercept free. No clipping.
Mean squared error first within date then equally across dates defines
the averaging E below. Check the original 5° scores, then remove each date
in turn **before** fitting and scoring. This gives 12 panels including
the full panel. No model selection or retuning.

For residual u = outcome − X and miss indicator m, adding a fixed a > 0
degrees saves a E[m] (L − a) over X where L = 2 E[mu] / E[m].
Require positive miss mass. Find the smallest L across panels and recognition
assignments separately for H and R. A nonpositive minimum defeats any
uniform gain. Also compare both clocks at 5° on the same assignments.
The original requirement of five dates with disagreement and both
directions concerns the two clocks head to head.

For H alone set p to the miss fraction in each tag × Bout among scored
cases for that assignment. Moving the same number of increments uniformly
without replacement inside each group raises expected loss by a C relative
to placing them on the misses, with C = 2 E[(m−p)u]. A second comparator
adds a p to every prediction in that group. Its excess loss is a C − a² V
where V = E[p(1−p)]. Both use whole bouts offline. Keep constant groups
with zero contribution and their original weight. Require C > 10⁻⁷ in
every panel and assignment for a stable placement advantage. Require V > 0
to interpret C/V, the exclusive upper endpoint against the second comparator.
The 1° example needs both L for H and C/V above 1° in every case.
Flag fewer than five dates containing a mixed group. Check the formulas
directly at 1° and 5°. Use the earlier outcome to probe movement already
under way. Report all ranges as sensitivity, without a significance claim.
