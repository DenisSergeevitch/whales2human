# Could these recordings detect recurring close starts?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · methods and negative design result · @ZabelinK with OpenAI Codex · 21 December 2026

**Even the best selection of nonoverlapping ten-second forecast windows would detect the specified recurrence effect less than one time in three.** We asked whether the two roles would next start close together more often after a previous close pair, allowing for a general tendency toward close starts. We required 80% detection at 5% false alarms. We stopped before testing the association in these recordings.

The calculation gives the test both probability laws, a choice of windows informed by all available histories and independent fresh draws at those histories. This is a fixed design comparison. The numbers are **not** an upper bound on the information in a real conversation. See the [exploratory sequence and prior work](recurrence-plan.md). The decision to optimize the schedule followed the first power failure. No dates are new.

## The available comparisons

Reuse the screened S19A forecasts of [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) and [#1031](https://github.com/DenisSergeevitch/whales2human/pull/1031). A decision occurs at the end of each occupied 100 ms cell. The two roles are the recorder wearer and all other labels pooled. Reset history after a gap of more than ten seconds. Compare the most recent start of each role in this episode including the current tick. The cue is positive at a distance of 1–5 ticks, negative if farther, inactive for a tie or missing role. Predict the next start of **each** role in ticks 1 through 100 after the decision. Include either order, same-tick starts and absences. The winner may repeat before the other starts.

| Recorder view | Decisions | Close cue | Far cue | Active sections of 47 | Most disjoint active decisions | Most disjoint close cues |
|---|---:|---:|---:|---:|---:|---:|
| Later | 406 | 61 | 180 | 22 | 68 | 34 |
| Alternate on the same dates | 526 | 73 | 214 | 23 | 83 | 39 |

Forecast windows within a section are disjoint at separations of at least 100 ticks. Maxima in different columns can use different selections. A close-only sample could not separate the chosen recurrence multiplier from an unknown general attraction. The simple null below specifies that attraction in advance.

| Allowed decisions | Later power | Alternate power |
|---|---:|---:|
| Earliest disjoint, including inactive | 20.651–20.653% | 24.598–24.600% |
| **Best fixed disjoint selection** | **27.429–27.434%** | **31.370–31.374%** |
| Every decision, independent redraws despite overlap | 60.270–60.273% | 67.110–67.113% |

These are outward-rounded numerical bounds. Earliest-first retains 137 and 170 decisions but only 53 and 69 active. For the optimized result a feasible schedule with 68 and 82 active decisions reaches at least .2742949014 and .3137005872. No fixed selection can exceed .2743319656 or .3137358573, respectively. More efficient timing alone does not close the gap to 80%.

## What can differ between the two laws?

Use the fine first-start forecasts from seven earlier dates. Use the **unconstrained** second-start hazard from [#1031](https://github.com/DenisSergeevitch/whales2human/pull/1031), learned on 1,078 earlier second arrivals in 84,713 risk ticks by current role, first winner and elapsed band since the decision. These forecasts overpredicted participation. The study treats their probabilities as given. Calibration uncertainty can change the result.

For each order let f(i) be the chance of that winner alone arriving first at tick i. Let h(j) be the chance of the other arriving next at tick j given continued absence. On the strict finite triangle i < j the starting mass is

    f(i) h(j) ∏_{i<t<j} (1−h(t)).

Multiply cells with 1 ≤ j−i ≤ 5 by three under the null. Under the alternative multiply them by 3√3 after close, √3 after far and three after an inactive cue. Separately for each law and order, alternately scale rows and columns back to the original totals. Hold the entire remaining distribution fixed. These multipliers act **before** balancing. They are not risk ratios.

Both forecasts agree on the first role and its time, each role's wait including absence, how often each is second and the second time within each order. Even the mean finite lag in an order is fixed by those margins. The association of the two times is free to change. In particular a difference in the **first** forecast alone cannot support this recurrence claim. This goes beyond [#1031](https://github.com/DenisSergeevitch/whales2human/pull/1031)'s equality of the two individual timing distributions. [#902](https://github.com/DenisSergeevitch/whales2human/pull/902), [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002), [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027) and [#1037](https://github.com/DenisSergeevitch/whales2human/pull/1037) study different near-start and lag comparisons. [#783](https://github.com/DenisSergeevitch/whales2human/pull/783), [#944](https://github.com/DenisSergeevitch/whales2human/pull/944), [#995](https://github.com/DenisSergeevitch/whales2human/pull/995) and [#1036](https://github.com/DenisSergeevitch/whales2human/pull/1036) ask other design questions.

## How to check every schedule without enumerating them

Exact decimal inputs here mean the decimal representations of the exported factors f(i)/S(i) and h(j)S(j−1), with S the product of survival through that tick. The [probability calculation](recurrence_power.py) builds two laws P and Q per active decision. All unaltered outcomes can be pooled. To obtain a feasible schedule, maximize the sum of numerical KL(Q‖P) weights by weighted interval scheduling. Evaluate its power separately. A larger divergence need not mean greater power.

1. For r = 513/512 place each outcome in bin k when rᵏ ≤ Q/P < rᵏ⁺¹. Exact integer comparisons settle the boundaries. A feasible test rejects for high sums of k, randomizing at a boundary. For an upper bound allow extra information by splitting each outcome into two with likelihood ratios rᵏ and rᵏ⁺¹, preserving both original probabilities in total. Forgetting the split recovers the original experiment. Under independent draws the split likelihood ratio is r to the sum of the new indices.
2. With remaining likelihood ratio L and z > 0, the minimum null cost of testing is the null expectation of min(1,zL). Rejection costs one, acceptance costs zL. Allow the schedule to adapt to the previous synthetic observations. At each opportunity i choose the smaller of skipping it or taking it and jumping to b(i), the next compatible opportunity. With Pᵢ(k) the split null mass the [recursion](recurrence_schedule.py) is

       Hᵢ(z) = min(Hᵢ₊₁(z), Σₖ Pᵢ(k) H_b(i)(z rᵏ)).

   Carry the next section's value into the prior section, ending with min(1,z). The result lower-bounds the cost for every fixed schedule. With total variation allowance ε = 10⁻⁹ per product law, any test of size at most .05 then has power at most

       1 + ε + (.05 + ε − H_start(z)) / z.

   Evaluate at z = rʲ, |j| ≤ 4096. Round costs down, replace out-of-range values on the left by zero and on the right by the last lower bound using monotonicity. A floating-point search only chooses j. Evaluate its bound with rationals. A fixed schedule is invariant to processing order. Take the smallest valid bound from four orders, forward, reversed, and reversed within sections sorted by increasing or decreasing active count. No separate claim about the best adaptive policy.
3. Histogram probabilities are rounded down in units of 2⁻⁶³. For the feasible test charge all missing null mass and ε against its size budget, and subtract ε from retained alternative power. For a fixed schedule's upper bound use any c ≥ 0 and sum the positive parts of Q−cP over retained split bins, adding (.05+ε)c, missing alternative mass and ε. Integer convolution uses base 2¹²⁸, above the maximum pre-rescaling total 2¹²⁶.

**Balancing error.** Compute positive approximate tables x with integer factors at 2⁻¹⁴⁴ precision. For a feasible table h put residual row errors in the last column and column errors in the first row, reconciling the corner once. Check nonnegativity and include the remaining outcome. For the ideal balanced table y the log ratio log(y/x) is a row term plus a column term and a close-cell term from rounding √3. In the inner product with y−h only the last term can survive, contributing at most 2·2⁻¹⁴⁴. Expanding KL(h‖x) and dropping KL(h‖y) thus bounds KL(y‖x) by Σ(h−x)²/x plus that allowance. The program checks that the sum over decisions for either law is at most 2ε². Pinsker's inequality gives the stated total variation bound, also valid on any subset. This covers numerical approximation conditional on the input factors.

A real stream would update later histories when starts change. Here later histories can already contain earlier outcomes, but none are used to choose the synthetic replies. Overlapping histories, reused dates, pooled voices, retrospective screening and the learned model limit interpretation. No test of reception, intent or language. A useful next design would collect more separated encounters with independently identified callers, then simulate complete sequences with shared resets and within-role rhythms before testing partner persistence.

## Inputs and replay

Use CPython 3.13 with assertions and the standard library. The [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) dependency is explicit. Set `H` to the experiments folder in a separate reviewed checkout at [8aac4ec8](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-roles.md). Four SHA-256 pins in the parent margin_model.py check track_input.py, track_roles.py, track_fit.py and track_credit.py before loading the verified bytes. Set `M` to the experiments folder in another reviewed checkout at [6f8d5684](https://github.com/ZabelinK/whales2human/blob/6f8d5684692b30a04cf1193506408044e851f802/experiments/margin-timing.md) from [#1031](https://github.com/DenisSergeevitch/whales2human/pull/1031). The [input script](recurrence_input.py) pins margin_model.py and margin_pair.py there. No download step.

* [S19A](../SOURCES.md#s19a-retagged-deployment) from Dominica Sperm Whale Project recordings, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), revision `aab40e2` at `$D/S19A/retagged.csv`. The repository lists Apache 2.0. No separate table license identified.
* [S01](../SOURCES.md#s01-dominica-dialogues) date crosswalk by Pratyusha Sharma and colleagues with Project CETI and DSWP (2024), revision `7228c8e` at `$D/S01/DominicaCodas.csv`. No standalone table license identified. Both tables are link only. The reader verifies both digests.

Use [earlier tag limits and replacement views](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-plan.md) and the [conflict screen](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-credit-plan.md). Restore 061b before truncation following [#366](https://github.com/DenisSergeevitch/whales2human/pull/366). Drop both rows of same-date cross-tag matches with equal click count, every stored gap through the first 40 within 2 ms (blank as zero) and either marked focal. This removes 457 of 3,933 entries before truncation, including plausible chance matches. Earlier 2,210 starts in 90 sections yield 2,170 issues. Later 414 starts in 47 sections yield 406 issues. Alternate tags 091b and 100b replace 091a and 100a, giving 542 starts in 47 sections and 526 issues on the **same seven dates**. No other abstentions. Histories and outcomes overlap. The two views are dependent.

```sh
python3 -I -B experiments/recurrence_power.py --test
python3 -I -B experiments/recurrence_schedule.py --test
python3 -I -B experiments/recurrence_input.py --test
python3 -I -B experiments/recurrence_input.py "$D" "$H" "$M"
python3 -I -B experiments/recurrence_input.py "$D" "$H" "$M" 256
```

Allow several CPU minutes. The test suite includes 24 small product comparisons, 100 convolution checks and 15 schedule enumerations. Each data run prints one JSON line per view. Divide `lower_1e10` and `upper_1e10` by 10¹⁰. The outer fields bound the optimum over disjoint schedules. The `witness`, `earliest` and `all` entries refer to fixed schedules. The second grid r = 257/256 gives .2742820618–.2743441508 and .3136852879–.3137502203. Codex wrote the code and analysis. No manual outcome choices.
