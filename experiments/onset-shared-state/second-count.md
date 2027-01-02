# T-4582 · The report of the second count

28 December 2026. A second agent (Claude Code, Fable 5.2) got the [plan](plan.md), [the plan of T-4217](../onset-bench/plan.md), the tables and [the second program of T-4217](../onset-bench/recount.py). It was told not to open the first program, its tests or any output, and reports that it opened none. It wrote [`recount.py`](recount.py) and [`recount.txt`](recount.txt). What follows is its report in its own order, shortened and lightly reworded. Its tables of counts are left out, because `recount.txt` has them. The numbers quoted here are in `recount.txt`, except those of the two probes named at the end. [What the page did with it](../../tools/onset-state.md#the-second-count).

## The expectations of the plan in its count

1. Nothing moved in part 1: fails. On 2022 and 2024 E2 in `hour`, and D, E, E2, F for E, F for E2 and G in `day`. On 2023 C, E2, F for A, F for E, F for E2 and the rule of T-3274 in `day`.
2. `minute` at ±1: comes out. A, B, C and F for A moved with more found, E and G not moved, G not too generous, D not moved at all. It ran the two cells at ±1 and not the fitted ones.
3. `around` at ±1: half. A, B, C and F for A not moved and G moved, as expected. D and E are not moved.
4. `quarter`: D is moved at −1 (150 of 2,000) and not at +1 (88).

Not expected by the plan: G is moved and too generous in `quarter` (139 and 149 where 91 are found with the beginnings placed evenly).

## Where the plan was unclear or silent, and the reading chosen

1. **`company`, "the number of listeners of the recording".** Taken as the rows of `listeners.csv` with `who` = `listener`. It could be the `whales` column of `recordings.csv`. The two differ in 162 of 361 recordings with a bout of 2022, 123 of 275 of 2023 and 105 of 254 of 2024, and the parts differ a lot. This one can change counts.
2. **Two placed bouts on the same second.** The plan does not say which is "before". The order of the old `begin` is kept. It decides whose gap (C) and end (E) survive. Rare.
3. **E in part 2, "another bout of the recording".** Every placed bout of the unit, counted as a beginning or not, with its new end. It could be only the counted beginnings.
4. **The random moments of B and D** are a real number drawn evenly between 60 and length − 60, as the earlier plan words it. G and the placing use whole seconds, so in part 2 the onsets of the study are whole seconds and those of B are not. The edges differ slightly.
5. **`measure`, which week sits at which place of the fixed draws.** Weeks sorted by their number. The ends of the range depend on it.
6. **`measure`, the score of one draw.** The sum of (*x* − *c*) over the drawn weeks, divided by 12 × the drawn cases. The plan says only "a ratio of sums".
7. **"The twelve single steps are printed too."** Nothing says what. Printed: for each step the share active at the onsets, the share by chance, the difference and its range.
8. **The fitted strength, which cases.** Every listener of a recording, weighted by the number of beginnings of its recording. After sixty halvings the result is the middle of the last interval.
9. **A band with a set that has no case** counts on both sides, from note 4 of the earlier plan. The new plan does not repeat it.
10. **G, "drawn evenly".** `int(random() × number of seconds)` for each beginning apart, a whole set drawn anew each time.
11. **A recording with a listener and no bout of its own** is in no group and gets no bouts, in the study and in F. Its week still counts among the weeks drawn. Implied, never said. These tables have none.
12. **Wilson limits** with z = 1.959964.
13. **Easy to miss:** the mean cases of A fall from 1,067 in the reference to 1,029 with the beginnings placed evenly, and the cases of E rise from 589 to 607, because the bouts that are no beginnings are dropped and onsets within 90 s merge.

## What it found wrong or misleading in the design

- **A. G against `minute` is fair by construction.** The chance of a second is a function of the same sum that G matches on, so given that sum the placed second is drawn evenly from exactly G's candidates. "G not moved, not too generous at any strength" could not fail, like F in the reference, and the plan does not say so. The cell that tells something about G is `quarter`, and there G fails at strength 1.
- **B. `around` is not a world where nothing is there.** The onset is placed knowing the listeners' next minute. Its rates are power against a planted persistence, yet the failing rules apply to it unchanged. The reason of expectation 3 does not hold for E: both its windows lie inside the tilted window.
- **C. `day` is one pairing looked at 2,000 times.** On the test set 288 parts, 135 of one recording, 71 of two, 44 of three. The score of E expected under the parts of one day is −0.0180. With the same recordings dealt at random into parts of the same sizes, E averaged −0.0012 with a standard deviation of 0.0072, and 12 of 2,000 were as low: about 2.4 standard deviations, for one of several scores looked at. The development set moves other comparisons in other directions. A second copy of a week gets nothing in a ring of two, and a third gets the bouts of the first, which defeats note 11 of the earlier plan. F gives bouts to every recording, so F compares other recipients.
- **D. `hour`, E2 moved on the test set only** (964 against 864). Not tested: same-hour donors change how many beginnings each recipient gets, and a score that leans already shifts with the weighting.
- **E. `quarter` and `around` are fitted to the excess of the minute.** For `quarter` that gives worlds which the plan's own second measure rules out. It should be fitted to the excess of the quarter, or both shown.
- **F. The cells of the grid that lead are stronger than the tables allow.** The measured excess holds zero on both sets, and β = ±1 in `minute` gives about twice the edge of the test range. The fitted cells should lead.
- **G. "Moved" treats two cells as apart,** but both use the same seeds. A count of pairs, study by study, would be the right test.
- **H. β = 0 differs from the reference of T-4217 in three ways that have nothing to do with a state:** whole seconds drawn evenly, the bouts that are no beginnings dropped, and onsets merged within 90 s. It is also B's own comparison made real, so B is fair there by construction.
- **I. The state pools all listeners of a recording,** so the same β tilts recordings with one listener hardest.
- **J. A check that went well:** the formula of the fit and the worlds agree, although the formula ignores moving and merging. `minute` at +1: +0.0163 by the formula, +0.0165 in the world.

The probes of C and J were scratch files of the second agent and are not kept. `extra.py day` counts C again with seeds of its own and gets 18 of 2,000.
