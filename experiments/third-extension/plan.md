# Can a third lag curve extend an optimal pair of curves?

An exploratory follow-up to [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349), 26 December 2026 · @weals-theater with OpenAI Codex.

## Prior exposure and scope

The two conversations off Dominica on 31 March 2015 and both mark
masks have already been scored. Two- and three-path counts, stored
assignments, omitted indices and several lag-window analyses were seen.
The new questions concern nesting over **all** optimal two-path
assignments and the accidental support available on fixed leftovers.
The day overlaps S01 and is spent. No independent split. No caller,
recipient, intervention, forecast, behavioral outcome or translation
claim. A strong rival is that free offsets can match unrelated leftover
clicks. Repeated annotations and echoes remain possible.

Use [the original #3349 selection and score](https://github.com/DenisSergeevitch/whales2human/pull/3349)
without changes. Field records by the Dominica Sperm Whale Project,
[retagging by Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665),
[S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
No separate dataset terms identified. Link only.

Take rows with the same Tag, REC, Bout as lines 2092 and 2377 for
conversation one or 2173 and 2460 for conversation two, header line
one. Accumulate each row from TsTo seconds then ICI1, ICI2 and so on
until nClicks or a missing, nonpositive or nonfinite interval. Sort by
time, row number and ordinal. Use all marks. Repeat after dropping any
mark within 1 ms inclusive of a different row on its tag anywhere in
the deployment. Keep these masks separate throughout.

A pair uses one mark from each tag, at most once across all paths.
For time in ms put t=(A+B)/2 and y=B−A. Within a path every two pairs
obey |Δy| ≤ 2 + 0.006 |Δt|. This corresponds to 0.5 ms movement per
tag and 6 ms/s on lag, neither calibrated. Free omissions. Curves may
cross. No path identity. M₂ and M₃ maximize pair counts with up to two
and three paths. Use [#3349 commit 722ca1f](https://github.com/weals-theater/whales2human/tree/722ca1f4b0b74b90498cc76b8e63bf9900640e8e/experiments/joint-paths)
for all stored assignments. Verify the prior exact counts first. If only bounds
survive, report that gap and abstain from classifications depending
on equality.

## Primary deterministic question

Let P range over **every** two-path assignment of size M₂. Freeze both
paths, including their pairings. On unused A and B indices define
R(P,W) as the maximum count on one new path subject to
|B−A−c| ≤ W on every new measured pair. The primary W is infinite.
Also report 10, 25, 100 and 500 ms, using the old centers
−1449766.4 and −1449674.0074 ms by conversation. These finite windows
apply to the new path only. Use the same unrestricted family of P in
every column. The centers came from earlier pairings and have no clock
calibration.

For each input and W report the certified minimum L and maximum H
of R across P. With D=M₃−M₂, necessarily 0 ≤ L ≤ H ≤ D. At W=∞,
if both sides have omissions, L is at least one. One arbitrary pair is
a guaranteed consequence of the model.

* At W=∞ and H=D there is an optimum of the two-path problem that
  extends directly to an optimum at three. If L=D every optimum extends.
* H<D refutes direct extension even for the best choice of P. Report
  D−H as the gap in achievable count with the two paths frozen.
* Distinguish changes in path membership from lost pairs. If H<D,
  separately ask whether some optimal three-path set contains all
  pairs of some optimal two-path set, allowing recoloring. Use a
  separate witness or infeasibility certificate. If unresolved, report
  the uncertainty explicitly. Do not equate D−H with deleted pairs.
* A finite-window shortfall only limits the added curve. It does
  not answer the nesting question at unrestricted offsets.

Accept lower witnesses by checking distinct marks and every pairwise
inequality. Certify upper exclusions by integer inequalities, exhaustive
search, or both. Use [the certificate protocol](methods.md) for the
two quantifiers. Where a proof fails, retain intervals. A solver timeout
settles nothing.

## Fixed assignments for calibration

Use the already stored unrestricted P from `joint.json` as primary.
Also take the stored two-path witnesses for W=25, 100 and 500 in
`bounds.json`, in that order, retaining only those with verified
unrestricted cardinality M₂. Drop duplicates by unused index sets,
retaining the first. No witness is chosen for the size of R. If
all these masks agree, separately seek an optimum with at least
one primary omission now covered. Report existence, impossibility
or unresolved. Any newly found mask is illustrative only. Calibration
of selected minimum or maximum masks cannot represent all P.

For each retained frozen assignment compare the observed R with two
conditional perturbations of **only** the unused marks. The fixed
matched pairs stay untouched on both tags. The two generators keep
the number of unused marks in each gap between successive matched
marks and are specified below. Work on the selected lists after the
mask. Keep order and source labels. Never rerun row selection after
a perturbation. Use exact integer time ticks of 10⁻¹⁶ ms.

1. Permute the adjacent gaps within each such bracket independently
   on both tags, including both outer gaps. Keep the matched anchors
   fixed. Enumerate the full Cartesian product when at most 4,096
   labeled gap permutations exist. Otherwise draw 4,096 independent
   uniform permutations with replacement.
2. Translate each run of unused marks independently between its
   neighboring matched anchors. Keep every internal distance within
   the run. If the first and last outer gaps sum to g ticks, draw the
   new first gap uniformly in {0,…,g}. Use g minus that draw as the
   final gap. Use 4,096 independent replicates.

In both models leave unbracketed leading and trailing marks unchanged.
Tie positions retain their original order within the bracket.
Report movable and total unused counts on each tag, the number of
unique arrangements and the fraction of replicates identical to
the input. With no possible displacement label the comparison
degenerate. A uniform draw of gap order is a model assumption.
Translation holds run shape fixed and removes the observed phase.
For singleton runs the first model permits reflection and the second
permits all positions in the same bracket.

The primary calibration quantities are R at W=∞ and W=500.
Report histograms, number and fraction at least the corresponding
observed value, and fractions with at least two and at least three
pairs. Show the joint distribution at both widths. Report the same
statistics for the other three widths as sensitivities. Three pairs
are the smallest count giving two within-path intervals. Report
whether **any** feasible triple in each width spans two or more
source rows on each tag, to identify dependence on single-row timing.
This is a support diagnostic only. If D<3, a frozen path reaching
three in the real data is structurally impossible. The comparison
still describes accidental singletons and pairs.

No refit in these conditional perturbations. P was selected from
the complete data, so conditioning on it can bias the leftovers.
A perturbation need not preserve M₂ as an optimum. These frequencies
describe the two explicit generators at a fixed backbone. They are
neither a test of assignment selection nor calibrated significance
levels. Do not combine correlated witnesses, masks or windows into
independent replications. Report Monte Carlo uncertainty only for
simulation error.

## Positive and short-support controls

Run paired synthetic controls on 4,096 independent translated
backgrounds per retained witness. Alternate which tag supplies the
anchor sequence, A on even replicates starting at zero. Use the
same sampled positions for the controls of length two and three.
Use the exact control recipe and random streams in [methods.md](methods.md).
Measure the maximum count and the **minimum** number of planted pairs
among all maximizers, without relying on any one tie break. A planted
path always passing its own feasibility test only checks construction.
Recovery of its allocation is a stronger diagnostic.

The primary recovery statistic is the fraction of three-pair injections
with at least two planted pairs present in **every** maximizing
residual assignment at 500 ms. Report the unrestricted analogue,
the corresponding two-pair statistics and both no-injection baselines.
If no-injection sequences often reach the count or planted pairs are
lost to alternative maximizers, retain that counterevidence. There
is no inference about the number of animals.

