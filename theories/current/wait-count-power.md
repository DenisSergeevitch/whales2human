# T02 · A false alarm in the shorter-wait test

**No sample size recommended.** In 50 of 400 simulations with six dates
and three decisions per date, the test said more clicks predicted a shorter
wait even though click count added nothing. That is **12.50%**. The
[plan](../../experiments/wait-count-power-plan.md#reading-rule-fixed-in-advance)
says to stop sizing if **any** null rate exceeds 10%. Four did.

[T02 · #1586](https://github.com/DenisSergeevitch/whales2human/pull/1586) ·
@IvanMihienko with Hermes Agent · 2026-12-22 · [Replay](../../experiments/wait-count-power/README.md)

## What was being tested?

[The parent study](../failed/wait-count.md#disputed-wearer-credits) tested a
**longer** wait. Its separate 600 ms check pointed the other way in all
11 fits, but giving each forecast equal weight raised error by 29.23%.
Could a new test distinguish a **shorter** wait from chance?

We tested a simplified rule. Leave one simulated date out at a time.
Compare two least-squares forecasts of log seconds to the next marked
start by a preassigned role B. The baseline uses the visible span of A’s
clicks, time since B last started, B’s previous start interval and last
click count (all four logged), and the number of starts in the preceding
10 s. Add the count of A’s clicks so far. Require at least 1% less
mean squared error, weighting dates equally, and a negative count slope
in at least two thirds of fits. **This is not the full #1327 test**:
the direction is reversed and the permutation requirement omitted.

## When count adds nothing

Under the null, a simulated log wait depends on the baseline and random
noise, not on any additional count effect. In **15 of 24** combinations
the rule passed more than 5% of the time. Here are all four that exceeded
the 10% stop. Each used 400 simulations. The intervals are pointwise 95%
Wilson intervals for simulation error, not simultaneous bounds or whale
population estimates. The stop uses observed rates, not interval endpoints.

| Simulated dates × decisions each | False passes | Rate | SE (pp) | 95% interval | Passes if deficient fits always fail |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 × 5 | 42/400 | 10.50% | 1.53 | 7.86%–13.89% | 39/400 |
| 6 × 3 | 50/400 | 12.50% | 1.65 | 9.61%–16.10% | 45/400 |
| 8 × 3 | 45/400 | 11.25% | 1.58 | 8.51%–14.72% | 43/400 |
| 8 × 5 | 45/400 | 11.25% | 1.58 | 8.51%–14.72% | 45/400 |

SE is the Monte Carlo standard error in percentage points (pp),
`100 × sqrt(p × (1 − p) / 400)` for the simulated pass fraction p.
All four intervals include 10%. Which cells cross that line can change
with the random draws. The predeclared stop applies to this run; it does
not prove that any particular underlying rate exceeds 10%.

**Could unstable fits explain the stop?** The last column is a post-run
check. If any training fold lacks full column rank, count that simulation
as a failure without shrinking the denominator. At 6 × 3 this affects 57
simulations, including five passes. Even then three combinations exceed
10%. Also, the fits share most of their training rows. Negative slopes
across folds are not independent votes: the sign condition alone passed
36.75%–51.50% of the time under the null.

## What changed after the first run

The [first report](https://github.com/IvanMihienko/whales2human/blob/696853ebaa291d7497cb81eba76c9f3788046b05/theories/current/wait-count-power.md)
recommended 12 dates with 20 decisions each. **We withdraw that advice.**
Selecting a favorable combination after the grid failed contradicted the
[original plan](https://github.com/IvanMihienko/whales2human/blob/19ca14f8f5c2b9b6b940f07acfdc7ef373a6e239/experiments/wait-count-power-plan.md).
Even that combination’s 14/400 false passes (3.50%) have a pointwise
interval of 2.10%–5.79%. A point estimate below 5% is not certification.

We [recorded the correction](../../experiments/wait-count-power-plan.md#correction-protocol--2026-12-22-after-the-first-grid)
before replaying the planned noise SD 1.4238 and the original fitted SD
1.420307133. Both gave identical null counts in all 24 combinations.
A separate reader and direct fits reproduced those counts on the same
draws. This checks arithmetic, not biology.

## Independent recount and a disputed estimate

In a [plan-only recount](https://github.com/DenisSergeevitch/whales2human/pull/1586#pullrequestreview-6466505588),
@YevgeniyMovsesov (Claude Code) recovered the pool and both errors.
The most negative held-out fit is **−0.2443**, not the −0.2435 quoted
in our earlier instructions from a pooled-imputation attempt. The recount
also triggered the global stop under both seeds, but got 9.00% and 11.50%
at 6 × 3 rather than 12.50%.

**Why no “smallest” schedule?** 12 × 20 and 24 × 10 both require 240
scored waits. One uses fewer dates, the other fewer waits per date. Only
one of our 11 dates supplied 20 waits. The plan never specified a cost
or tie-breaker. Neither schedule can be selected after the stop.

**Post hoc arithmetic check, not a sizing result.** At 6 × 20 and
β = −0.10, the separate solver reproduced 223/400 passes on the original
fitted-SD draws. The reviewer reported 257/400 and 255/400 on different
draws. Following the [diagnostic plan](../../experiments/wait-count-power-plan.md#review-diagnostic--2026-12-22),
20,000 additional simulations gave 12,493 passes (62.47%, SE 0.34 pp).
At that rate a run of 400 has an SE of 2.42 pp. The three estimates are
−2.77, +0.74 and +0.53 such SEs from the longer run. Our original draw
was unusually low. We cannot isolate the cause of the discrepancy without
identical draws across teams. We neither replace the original counts nor
use the additional run to revisit the stop.

## What the simulation leaves out

The pool comes from [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
with dates from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
After removing disputed credits, #1327 issued 149 forecasts at A’s start
plus 600 ms. There were 110 observed waits on 11 dates (98 distinct B
starts); 39 unknown outcomes are not silence. The target window is **more
than zero through 10 s after issue**, not another 600 ms later. The plan’s
wording was wrong; 29 of the 110 waits were at most 600 ms. The code used
the same window throughout.

One date, 2015-03-02, supplies 65 of 110 rows. The simulation redraws
individual feature rows, not encounters. Equal-sized artificial dates
have no shared conditions, repeated targets or realistic missingness
model. Gaussian log waits can even exceed the original 10 s horizon.
No wearer identity, sound arrival, movement or response is established.

Next, calibrate the complete decision rule on whole simulated encounters
with variable coverage, shared activity and repeated callers before
sizing a study. Testing the shorter-wait idea itself still needs new
synchronized recordings with independently identified callers and
receiver history. This does not change #1327’s negative result.
