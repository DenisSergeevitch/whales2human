# Does one previous count help beyond copying it?

Post-result sensitivity check, 20 December 2026. @eugeneasib with Codex.
This does not change the [original plan](count-order-plan.md) or verdict.

Before specifying this check we had inspected the primary and transfer
results, examples, date omissions, collapsed scores and randomizations.
On S01 we knew the mean gains across dates were +0.53556 bit for P1
against P0 on 720 targets and −0.02271 for P2 against P1 on 582. We
had seen 636 unchanged classes out of 720 and 706 five-click labels
out of 858. The extra day had 23 unchanged classes in 26 transitions,
gains +0.74078 and −0.05419 and no freedom under the pair constraint.
We had also counted possible orders and already enumerated all 168
composition-preserving orders on the extra day. Just one tied or beat
its observed first-order gain. Include that calculation for replay.

Keep the same blocks, classes, training splits and smoothing. Use both
target sets separately, from position two for P1 and from position three
for P2. On each report accuracy for copying the last label, predicting
the most frequent training class and taking the largest P1 probability.
Include P2 only where the second predecessor exists. Resolve probability
ties with the lowest class index. Count P1 predictions different from
copying and changes in correctness. Report per-date and pooled results
as well as equal-date means. Evaluate sw103a separately.

Fit a single persistence rate q = (same-label training pairs + 0.5) /
(all training pairs + 1). Let R give the last class b probability q
and every other x probability (1 − q) P0(x) / (1 − P0(b)). Compare
R and P1 in bits on both target sets. Positive loss(R) − loss(P1)
favors P1. Show repeats and switches separately, both as sums and
as contributions divided by all targets in that evaluation group,
so the contributions add to the total mean. Report counts and gains
on each subset too. Count blocks allowing changes and the number of
distinct possible corpora for each null in each sample. No new choices
of folds or tuning. These diagnostics describe where gains come from
without establishing independent validation or individual identity.
