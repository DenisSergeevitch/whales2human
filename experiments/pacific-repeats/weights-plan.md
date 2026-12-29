# Is there **any** robust recency weighting?

28 December 2026 · [T-4409](https://github.com/DenisSergeevitch/whales2human/pull/4409)
· Performed by: @weals-theater with OpenAI Codex

After observing the [planned forecast](plan.md) and its controls.
On 3,445 windows and 54 dates the fixed newest boost gives −.00172
with the target averaged, from −.00609 to +.00269 as its first call
varies. Even all five singletons give −.00474 on 1,678 windows. The
prediction failed. **Before** fitting any weights I now ask how well
the entire class of fixed nondecreasing weights could possibly do.
Reused dates, exploratory sensitivity, no change to the first result.

Keep all main windows, dates, timing rule, count bands and weighting
of dates as specified in the first plan and [coding note](clock-note.md).
Keep the same target, first call at the next stamp, and use only
stamp fractions in the history. Optimize the **lower** gain over all
target orders using one vector of four nonnegative weights summing to
one, oldest to newest, with no weight smaller than its predecessor.
The uniform average remains the baseline and is itself allowed.
Report sharp best pooled gain. Positive would exclude a blanket
no-improvement claim, zero would rule out a strict robust win in
this class on these windows.

Every such forecast is a convex mixture of the means over the
latest one, two, three and four stamps. For mixture coefficients on
the first three, the loss improvement has a linear term depending on
the target and a common negative quadratic term. Partition the
direction simplex at equal target effects, split each region into
triangles and optimize on the cones truncated at coefficient sum
one. Check stationary points on each face, descending to the
boundary if singular. Use exact rational arithmetic. Among equal
maxima choose the smallest total on one to three stamps, then the
lexicographically least vector of these three mixture coefficients
in that order.

Repeat by fitting on all qualifying dates outside a calendar year,
then scoring the dates of that year with those weights. Report mean
gain, lower and upper over target choices, all with equal dates as
before, plus sign of each held year's mean lower gain. My prediction
of a **transferable** robust weighting requires positive pooled
lower gain in this cross-validation **and** positive lower gain in
every held year. Otherwise retire it. Check also a fit to the mean
over target calls and repeat the robust fit on the all-singleton
control. Use each control's own dates and only descriptive scores.
Cross-validation here tests transfer within this archive, not fresh
confirmation. All these data have been seen.

Verify the fixed original score with the new implementation, compare
against a grid of mixtures in sixteenths, and test small constructed
cases with a known solution. Any disagreement blocks the optimality
claim. The fit is an upper comparison for this class, not a way to
select a favorable threshold after observing the main failure.
