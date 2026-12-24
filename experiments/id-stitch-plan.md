# Can two local assignments recover two three-click tracks?

After #1472 and #1470. We saw four-mark results and fifth-mark
continuation with grouped history. Here the two tracks are unknown.
Using Remote channel one and six supplied marks through mark six +3 ms,
can two local assignments be linked without splitting a single row?
No known caller, receiver, or continuation past the sixth mark is assumed.

Use #1472 at 9690e2b8d with the same S04 training, all 33 S62R
files, deduplication, 14 groups, features and 0.80 cutoff. Use every
six consecutive annotated marks for which both windows 1–4 and 3–6
occur in the 2564-window Remote test set, regardless of the middle
window. Define a positive as any two worksheet rows three times each
in any order, including patterns impossible for the rule. Count how
many positives are representable with both ends ABAB or ABBA.

Emit only if both ends predict a partition. Map 1–4 to ABAB or ABBA,
then make marks 3 and 4 the local A and B of the second window and
extend to marks 5 and 6. Compare the entire six-mark partition up to
label exchange. Row labels and middle windows never enter decisions.
Compare timing + level + shape to timing + level, timing alone and
early shape. Count correct, wrong including single-row splits, withheld,
distinct correctly recovered file/row pairs and F1 = 2 hits divided
by proposals plus positives. Require at least 30 positives and 20
full proposals, >=90% precision and >5 percentage points F1 gain
over timing + level, positive gain on omitting each recording group.
Report earliest nonoverlapping six-mark windows per file, greedily
selected before predictions, and gain after restricting to representable
positives while retaining all negatives. Overlap and unknown independence
of recording groups preclude clip-level inference. Shared annotation and
recording conditions may still predict worksheet rows.

## After the 123/132 result

As in the #1472 review, compare level alone and TL at equal proposals.
For each local window take its higher ABAB/ABBA probability, retaining
Other in the denominator. Rank sequences by the smaller of those two
local scores, ties by file and index. Use 132 globally and separately
the original TLS count per group. Report hits, distinct pairs and
single-row splits. These are retrospective budgets.

## Automatic times after scoring annotated windows

Replay #1477 and all #1480 selection arms unchanged. Require both outer
windows to map to the original indices two apart under the original
one-to-one 2 ms matching. Score exact six-mark hits against all 449
positives. Report unaligned proposals, recoverable cases, distinct pairs
and number of groups with hits. No retuning.

## Direct partition ranking after the overlap and automatic results

Post hoc. The two-end representation excludes 138/449 positives. Generate
all ten triples containing mark one and their complements. For each
candidate use the same local log amplitudes and pairwise shape similarity
as #1472. Pool within and across the two proposed rows separately. Use
mean and maximum absolute log level difference, mean and minimum shape
similarity in each pool. Timing consists of mean and maximum absolute
log ratio of the two consecutive intervals within each proposed row,
plus the mean and maximum log of those four intervals in seconds.
Fit binary logistic regression using the #1472 S04 training domain with
the same two-window eligibility criterion. Each candidate gets one vote.
Only exact matches to two triples are positive. Standardize on training,
unit L2 penalty on slopes, free intercept. Choose highest logit, earliest
combination on ties. Compare timing, level, timing plus level and all.
No tuning. Rank files together for 132 proposals, separately take the
same counts as TLS within each group. Compare exact hits to 123 and
distinct pairs to 65, gains and losses against the original hit set,
newly accessible hits, single-row splits and deletion of each group
holding the group budgets fixed. These budgets are diagnostic. Do not
recommend unless both budgets improve hits and pairs, and the group
budget hit gain survives all group omissions. Reused data only.

## Direct ranking on automatic events

After seeing direct ranking on annotated marks, freeze that fit and
compare all models on the #1480 learned-filter events at 130 proposals
pooled and per original six-mark group counts. Retain all 449 reference
positives and the previous 2 ms matching. Report gains and losses versus
44/130 and omissions under matched group counts. Do not select thresholds.
