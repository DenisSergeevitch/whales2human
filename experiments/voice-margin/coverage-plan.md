# Which false or missing comparisons could erase the direction?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory extension after the primary [plan](plan.md) was
scored.** The binary64 count agrees with #1940, 73 to four. With
exact decimals it is 72 to four. On a maximum set of 13 nonreused
comparisons the worst agreement fraction is 11/13 at rate one and
9/13 with rate uncertainty. Seven free changes of joint labels or
eight changes preserving each excerpt's totals can eliminate the
direction under the unknown rate. A 176 μs bound on each recorded
start also suffices without relabeling. I have not yet scored the
deletion, addition or row checks here. Plan and results will be
published together.

Keep the exact reproduction's signatures, classifications and
eligibility windows fixed. These checks describe what happens if
**whole comparisons involving a call** are missing or suspect.
They do not estimate the number of missed calls or establish
whether R2 could have classified a truly missing event.

1. Delete jointly assigned calls with both readings as possible
   false matches. Do not repair them by rematching. Minimize the
   number deleted to attain D ≤ 0. Report separately the minimum
   retaining at least ten nonties across at least two excerpts.
   If this is impossible say so. If deleting all comparisons is the
   only way to remove the sign this should be visible. Use one
   rate q per date and tag pair as before, and compare with q = 1.
2. Instead add hypothetical calls missed on both lists. A new call
   has an arbitrary A/B assignment, its first-tag start strictly
   between the earliest and latest decided starts in that excerpt
   and unconstrained relative offset. Keep starts distinct. Allow
   arbitrarily close times but avoid exact 30-second boundaries
   involving an added call. Any pair within 30 seconds counts as in
   the original test. Give all new A calls a greater offset than
   any B, and all new B calls a lower offset than any A, by more
   than the tie width. This maximizes unfavorable comparisons.
   Find the fewest additions needed to attain D ≤ 0. For a given
   number of new A and B compare all possible choices of a small
   time neighborhood per role, and prove that splitting one role
   across several neighborhoods cannot improve the worst score.
   Use the same two rate variants. No assumptions on assignment
   frequencies, durations or travel paths. This worst case is for
   the graph, not the earliest physical arrival or a rematch of
   source rows.
3. As a sensitivity to [known faults](../../tools/known-faults.md)
   apply the full #4389 screen, then remove held comparisons involving
   a jointly assigned call with a double positive Focal, an ICI below
   15 ms or incomplete click coverage, or a click within 1 ms inclusive
   of another row on the same tag and date. Find shared clicks against
   all rows with computable positions, including unpaired ones. Use
   first click and cumulative intervals until a missing field. To avoid
   clock breaks keep only the later side after 6,432 s on the first
   tag of 2015 day 91 and omit 2015 day 78 in this check. Compare
   original score, distinct support, label and time limits. Repeat the
   deletion and addition tests without reselecting a pulse rule.
   These exclusions do not clean the signatures or verify attachment.

I expect the timing and label sensitivities to differ from the
whole-call limits and at least one of the latter limits to exceed
seven calls. These are exploratory checks. Count no new biological
observations.
