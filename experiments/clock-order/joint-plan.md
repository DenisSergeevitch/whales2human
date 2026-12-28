# Can one set of templates serve all repetitions in a bout?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up within [#4016](https://github.com/DenisSergeevitch/whales2human/pull/4016).
The [first plan](plan.md) gave one rigid obstruction in 969 comparisons,
zero with separate rates and zero rigid obstructions using the other
type column. Both predictions failed. A pairwise construction also
cannot answer either of the following. Can all overlaps reuse the
same rigid templates? And can the shared pace stay within a limited
range? No joint score has been run. The classification and overlaps
are known, keeping this exploratory.

## Units and predictions

Use the [first plan's](plan.md) retained overlaps after the duplicate
screen. Use every Tag, REC and Bout with at least two retained overlaps
sharing at least one template. A template is keyed by Focal, Whale,
nClicks and type within that block. Use all retained overlaps in
such a block, even those without a matching partner pair. Every
overlap can have its own two onsets and its own shared clock, even
if a row occurs twice. This relaxation makes rejection conservative.
Ignore other rows and absolute offsets across overlaps. Repeat with
the decision tree field throughout as before.

1. At ±2 ms with unrestricted clocks I predict at least one block
   **without** the already known rigid obstruction still fails to
   admit a simultaneous rigid fit. Failure of this prediction means
   zero additional blocks.
2. At ±2 ms allow the latent clock to run anywhere between u and
   2u per observed second, with its own u > 0 per overlap. I predict
   at least two date groups with a block failing this shared fit
   while passing the separate-clock comparison below. Fewer groups
   fail this prediction. Twofold is a sensitivity benchmark. It has
   no measured physiological status.

Use the first plan's main labels for decisions. Report both tests on
all blocks, flag any rejection for which the separate clocks already
fail, and show the two type assignments separately. This is about
annotated timing in known bouts. There is no forecast, independent
sample, recipient or inference about a change caused by hearing.

## Exact decision

Represent a template by positive latent gaps, reused across partners.
Set A's latent onset to zero and allow a free B onset in every overlap.
Let t be the printed mark time in ms, L the latent time (onset plus
cumulative template gaps). Check whether all the following linear
inequalities can hold strictly together.

* **Unrestricted.** Require L_i > L_j whenever t_i − t_j > 2δ in
  the same overlap. Ties at the boundary are unresolved as in the
  first plan. This tests feasibility within δ plus arbitrarily small
  slack. Positive within-role gaps are always required.
* **Range K.** For every ordered pair of distinct marks in the
  overlap set d = t_i − t_j − 2δ. Require
  L_i − L_j > u min(d, Kd). This uses open bounds on the pace.
  The upper bound follows from the reverse comparison. Prove this
  condition suffices with mark uncertainty as well. Unlike the
  unrestricted case, the strict test may fail at an exact equality.
* **Separate-clock comparison.** Keep the same u for both roles and
  the same gap and onset parameters. Drop the between-role
  inequalities. Within the given range the two voices may now vary
  speed independently. This comparison retains the difficulty of
  fitting each template to all of its uses.
* Tabulate the two fits at δ = 0 and 2 ms for K = 1.1, 1.25, 1.5, 2,
  3, 4, 8, 16 and unrestricted. A strict homogeneous system Hx > 0
  is equivalent to Hx ≥ 1 by scaling. Use numerical linear programming
  to seek witnesses. Verify each accepted fit against the rational
  inequalities, each rejection by exact nonnegative weights, at
  least one positive, giving a zero weighted row sum. Mark any case
  without certificates unresolved and withhold the affected decision.
  Monotonicity permits reusing a certificate for nested problems.

This evaluates only the rigid model of the original plan. Changing
the latent scale of each template independently on each repetition
may give a different answer. Keep all original results visible.
