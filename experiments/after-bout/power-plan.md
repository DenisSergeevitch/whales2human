# Why is the planted loss hard to detect?

T-4933 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Additional, after scoring.** The main 130-date comparison had
466 active direction-bins against 447, with an upper tail of .91323
in the predicted direction. Earlier comparisons alone gave 247
against 207, later comparisons 219 against 240. The 2023 diagnostic
gave 215 against 225. The [planned](plan.md) trials found 3–6 alarms,
82–118 detections at 10% and 591–726 at 20% in 2,000 trials per
cell. I know all those results. I have not evaluated the following
expectations. The original decisions stay fixed.

## Signal, assignment and allowed bias

Use only the main dates, both placements per date, the same activity
counts, all three assignment rules and loss chances 0, .10, .20.
Measure a **fall** as positive here, reversing the sign of the
reported contrast. For a given assignment let A be the assigned
slot count, C the other slot count. If direction j has aⱼ active
bins in the assigned slot, erase it with independent probability r.
Then X = C − A + L with L = Σ aⱼ Iⱼ the number of active bins erased.
Get L's law by multiplying (1−r)+r z^aⱼ across directions. Average
over which slot was assigned using the [same probabilities](plan.md).

For each cell report totals over dates in active direction-bins.

* U = Σ E(C−A), shift from choosing one slot more often.
* S = Σ E(L) = r Σ E(A), mean contribution from the planted loss.
* B = Σ (2p−1) E|X|, where p is the date's rounded upper probability
  from the main analysis. At a realized absolute difference |X| the
  most adverse permitted null has signed mean (2p−1)|X|. Recompute
  that allowance **after** the losses. B bounds an expected shift,
  not a maximum possible observation.
* M = U+S−B. The all-fair reference with no allowance would compare
  U+S to zero. Also report the square root of Σ 4p(1−p) E(X²)
  for the scale of ordinary fluctuations around the adverse mean.

## What repeating this fixed design would do

Consider independent copies of this numerical panel with the same
fixed background counts, independent new assignment and loss draws,
separate date and week labels per copy. This is an artificial repeated
experiment, **not** a way to add evidence by copying a record and
not a forecast for new whales. Keep the .025 test threshold fixed.
If M > 0, its tail gate passes with probability tending to one.
If M < 0, that probability tends to zero. The true sum minus the
conditional adverse mean grows linearly by the law of large numbers.
Under the reference convolution the variance grows at most linearly,
so any fixed nonzero gap eventually dominates its fluctuations.

For the full rule also require positive expected X totals in each
season, overall and counting only assignments where the earlier slot
is the comparison (zero contribution otherwise). A single omitted
week has bounded size. The lead check needs a strictly **negative**
margin M computed for paired pre-onset drops, without planted edits.
If any required sign is strictly reversed the full rule tends to
fail. If an exact boundary alone decides, report an unresolved limit.

As a design diagnostic, for each assignment rule find the first
loss probability in integer basis points (0 to 10,000) meeting the
strict expected signs for the tail and separately for the full rule.
Use monotonicity. More erasure can only increase X, and
X−(2p−1)|X| is increasing. The lead does not depend on r.
Enclose the assignment probabilities on a rational grid to check
signs. A threshold is a limit for this particular planted loss
model and fixed background. It is not an estimate of a field effect
or a claim of 80% detection with a finite sample.
