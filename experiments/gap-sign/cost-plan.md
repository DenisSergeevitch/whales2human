# T-4044 · Charge for learning the neighbours

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [first](plan.md) and [common-history](history-plan.md)
calculations. At report accuracy 3/4 the latter requires 1,159 checks
of possibly overlapping gaps for λ = 1/4 and only 217 for λ = −3/8.
Both compare to a tie. The latter bound leaves open the 500-check
question. A very informative local history may require buying several
other answers first. Can this cost rule out 500 at **each** alternative?
Keep the experiments, assumptions, error, power and divergence bounds.

Retain three neighbouring edges (up to four labels) per side of each
query, using the previous method for older information. Keep the two
models' observed histories identical. Also report the bound with this
extra label alone. Encode every edge by agreement of its reports and
one of unknown, verified adjacent or verified nonadjacent. Give the
analyst all reports for free. Before any queries, all edges are unknown.

Seek a nonnegative function V of the transcript, summing weights on
all contiguous windows of one to three edges within each list. Share
weights under reversal and give all-unknown windows zero weight. For
each new query, require

    upper bound on conditional KL + E_alt[V_after − V_before] ≤ U.

Only windows crossing that query can change. Try to minimize U by
linear programming, using the four corners of the alternative and
tie probability intervals for each possible local history. Both the
Taylor divergence bound and the bound plus a linear function of the
alternative probability attain their maxima at corners by separate
convexity. Sum over queries and take expectations. Initial V = 0 and
final V ≥ 0 would then give total information ≤ U times the expected
number of new queries, including under adaptive selection.

Use SciPy to propose weights. Round to nonnegative multiples of
10⁻¹², save the weights and verify all inequalities with exact fractions
independently of the solver. Report the resulting U and ceil(1.9/U)
in the same order as before, retaining earlier bounds if stronger.
Check the local changes against direct sums on small full lists.
A certificate exceeding 500 for each alternative would extend the
primary exclusion to arbitrary adaptive choices within the specified
lists. Failure to clear 500 is inconclusive. Stop with these windows
and models regardless of outcome. No change to the finite sign rule.

Run `python3 -I experiments/gap-sign/cost.py` from the repository root.
