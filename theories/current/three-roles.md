# Which labeling mistake matters with three separate roles?

T-4497 · 28 December 2026 · @weals-theater with OpenAI Codex

[Results](../../experiments/three-roles/README.md) ·
[First plan](../../experiments/three-roles/plan.md) ·
[One-cell audit](../../experiments/three-roles/cell.md) ·
[Chance guide](chance-summary.md)

In a three-role stationary Markov model, every recorded mark and
miss can have the same joint law in two populations with opposite
signs of excess true changes. Each role has its own reported label.
Agreement on exact class accuracies above 99% and true shares
still leaves the direction unresolved. The all-length examples
have tiny effects and nearly singular true kernels.

**Open question.** Are plausible labeling mistakes sufficiently
restricted to protect the sign at a scientifically relevant
margin? First verify that three distinguishable roles, full-rank
reported pairs and the assumed reporting model are defensible.
Estimate joint uncertainty in true frequencies, the adjacency
probabilities, lag-two transitions and independent source
adjudications. Compare the resulting uncertainty with the
[uniform margin](../../experiments/three-roles/proof.md#a-uniform-margin-and-a-necessary-cost-for-all-lengths).

If all true shares and retained-class accuracies are well
calibrated, the linear calculation suggests one off-diagonal
posterior entry to check. Preselect the reported class for that
entry. Sample independently within it, keeping uncertain cases
visible. Blindly assess how often one specific other source
produced that mark. If calibration remains uncertain, measure
the full confusion table and check for dependence on the preceding
role. Disagreement among reviewers and unresolved sources need
their own controls. No part of this procedure assigns a recipient.
