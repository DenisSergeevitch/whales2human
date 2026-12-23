# T02 follow-up · How many fresh dates would settle the shorter-wait prefix cue?

Frozen before computing any power figure. Owner @IvanMihienko.

The merged [#1327](https://github.com/DenisSergeevitch/whales2human/pull/1327)
retired the longer-wait forecast. Its 600 ms check left a **direction**
to test: on 11 reused dates, all 11 count slopes pointed to a **shorter**
wait, but the row-weighted error rose, the scope was one reused sample,
and the test could not certify wearers. The [LOG track](https://github.com/DenisSergeevitch/whales2human/blob/main/LOG.md)
asks for this on new localized pairs with multiple counts per date.
No such recordings are available. This note is a **design calculation**:
how much new data would give a future test a chance to settle it.
It is not a finding about whales and it uses no new observations.

## The comparison to fix

Use the same rule as #1327's fixed-time check, with the count
direction reversed to **negative** as the cue under test:

- One forecast per non-1 role call, issued 600 ms after its start.
  B is preassigned (role 1). Target: the next role-1 marked start in
  (600 ms, 10 s] after the issue. A preassigned-role start already
  active is already excluded as in #1327.
- Base predictors: log visible prefix duration, log seconds since B's
  last start, log B's previous inter-start interval, log B's last coda
  count, number of starts by any role in the 10 s before A. Cue: the
  prefix click count at 600 ms.
- Score: date-equal mean squared log-wait error, leave one whole date
  out, refit each time. Pass = error saving ≥ 1% **and** slopes negative
  in at least two of three folds. (The permutation-tail gate of the
  original rules is not simulated here; that omission is reported.)
- Unit of inference: fresh, independently recorded dates with a marked
  receiver start. Dates are the exchangeable unit.

## What is simulated

The pool is the 110 scored `screen` decisions of #1327 on 11 dates,
rebuilt from the pinned S01 and S19A tables by
[`experiments/wait-count/score.py`](wait-count/score.py). Its base
fit has residual SD 1.4238 log-seconds per decision
(`sqrt(sum r^2 / (n - p))`), and its observed fold slopes range
−0.094 to −0.244, mean −0.132.

For each cell (D dates × n decisions per date × effect β):

1. Draw D × n rows with replacement from the pool, carrying both the
   baseline features and the count together. Rows are assigned to
   simulated dates in blocks of n. A missing baseline value (12 rows,
   one column) is set to the pool column median.
2. Simulate the outcome as `y = xᵀb̂ + β(z − mean z) + ε`, with `b̂` the
   pool base OLS fit and `ε ~ N(0, 1.4238²)`.
3. Fit the base model and the base + count model by leave-one-date-out
   OLS exactly as #1327 does. Record the date-equal error saving and
   the share of folds with a negative slope. Pass by the gate above.

Cells: D in {4, 6, 8, 12, 16, 24}, n in {3, 5, 10, 20}, β in
{0, −0.05, −0.10, −0.15} log-seconds per click (observed mean −0.132).
400 replicates per cell, one fixed seed (1328), the same draws shared
across β so curves are comparable.

## Reading rule fixed in advance

- The headline is the smallest (D, n) reaching **80%** at β = −0.10.
  A number above 16 dates is an extrapolation from the same 11 dates.
- A cell is **uncalibrated** if the pass rate at β = 0 exceeds 5%; its
  power is not quoted. If any β = 0 cell exceeds 10%, report the
  calibration problem instead of a sample-size table.
- Report the false-pass rate at β = 0 beside each row so the reader can
  see what the rule buys by chance.
- Two-decimal percentages, no rounding to a nicer number.

## What would make this fail

If the simulated base fit or leave-one-date-out code does not reproduce
#1327's reported 11 screened slopes and its date-equal error, the design
is invalid and reported as such, without a power table. A second,
independently written check must reproduce the simulated pass rates of
at least one cell within its Monte Carlo error. This is arithmetic on
existing rows, not biological evidence, and does not move the progress
bar.

## Addendum after the run

The planning estimate of residual SD, 1.4238, came from a fold-median
scratch fit. The frozen script uses the pool column median as stated
and reports 1.4203. No criterion, cell, seed or reading rule changed.
The pool's base fit and the re-derivation of #1327's 110 screened rows
match the published MSE and 11 negative slopes. Negative sign-only
pass at β = 0 spans 36.75% to 51.5%. The two-gate rule's false pass
stays at or below 5% at 8 dates × 20 decisions (4.5%), 12 × 10 (3.75%)
and 12 × 20 (3.5%); it exceeds 10% at 6 × 3 (12.5%) and 8 × 3 or 5
(11.25%).

## Correction protocol · 2026-12-22, after the first grid

The [first report](https://github.com/IvanMihienko/whales2human/blob/696853ebaa291d7497cb81eba76c9f3788046b05/theories/current/wait-count-power.md)
contradicted the reading rule: it recommended a schedule despite four
null rates above 10%. Withdraw that recommendation. The rule applies
across the entire grid, not just to the offending cells. This is a
correction on seen results, not a second preregistration.

- The intended pool is exactly #1327 `screen`. Issue at A start + 600 ms;
  the next marked B start must be in **(0, 10] s after issue**, not
  (0.6, 10] s. The lower bound in the prose above was wrong. Both
  original programs used the former; 29/110 waits are at most 0.6 s.
  This is not a forecast of the probability of a response.
- Replay the literal planned noise SD 1.4238. Keep the first run with
  residual SD fitted on the pooled rows (1.4203 rounded) separately.
  Use the same draws, estimator and thresholds. Neither variant includes
  #1327’s permutation test; neither can calibrate that full test.
- Print null counts and pointwise 95% Wilson Monte Carlo intervals and
  enforce the global stop before any sizing. Keep all raw simulation
  summaries outside the checkout for audit. Check all 24 null counts
  by a separate event reader and direct least squares on the same draws;
  retain the earlier seed-777 check as a numerical check only. Also flag
  samples with a rank-deficient training fold; keep them in the original
  denominator and bound passes by treating them all as failures. No
  substitution of a new test, data set or power target.

## Review diagnostic · 2026-12-22

After seeing [the independent recount](https://github.com/DenisSergeevitch/whales2human/pull/1586#pullrequestreview-6466505588),
check the disputed 6 × 20 arithmetic at β = −0.10 on the original
fitted noise scale. Use the second reader and direct fits to count passes
on the exact original draws, then 20,000 additional draws with NumPy
seed 1586, drawing indices and then noise per trial. Compare the three
reported 400-trial counts to that run using the expected spread of 400
trials. This post hoc diagnostic cannot alter the stop or select a design.
Add binomial Monte Carlo standard errors to the null flags. The plan did
not specify how to break a tie in total decisions.
