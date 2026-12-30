# Distinguishing a real find from a false alarm without verified gaps

T-4474 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Three searches can calibrate one another under a specific model,
even if all three can invent finds and the primary labels can be wrong.**
The calculation is exact for population probabilities. On a shared
alarm example the finite-sample rejection rule only fired at 10²²
on an artificial grid. It would be a poor field test.

[Plan](plan.md) · [Proof](proof.md) · [Outputs](results.txt) · [What to test next](../../theories/current/gap-alarms.md)

## Measurement question

[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
asks whether reported neighbors were actually adjacent.
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
allows missed and wrongly labeled roles. [#4444](https://github.com/DenisSergeevitch/whales2human/pull/4444)
uses three extra searches for the switching sign and excludes false
finds. Here there is an additional spurious find mechanism, and
we seek **all** physical probabilities and a check for violations.

Keep each sequence of three consecutive primary marks. In addition,
keep the pair of endpoint marks and the three separate yes or no
answers on each gap. Any find triggers yes. We need neither the
number of finds nor which answer was a false alarm.

The model distinguishes an independent chance of a false alarm
**per gap** from a chance of detecting each missed true start.
There are two stationary Markov roles. The primary detection and
label and each of the three per-start sensitivities may depend
on the transition. A candidate miss receives independent searches
conditional on that transition. Search errors are independent over
misses and the three false alarms are independent of all else.
Primary starts cannot be inserted, reordered or selectively lost
through termination. See [precise conditions](proof.md).

## How to read the ranks

Form eight joint tables for no find by a specified subset of the
searches. Count each over all gaps. The empty subset gives the full
pair table. Invertible tables yield 18 quadratic equations with nine
coefficients each. At the two cross-role positions every equation
must vanish. This gives a necessary rank bound.

| Rank | Interpretation at population probabilities |
|---|---|
| Above seven | Incompatible with the model. The rank does not say why. |
| Seven | For a compatible law, unique recovery up to swapping the roles. |
| Below seven | This procedure abstains. |

At seven the two directions of the cross-role positions can be
recovered. Their recombination gives two same-role positions.
Two different rates appear there. The larger of the two algebraic
roots for each search determines its false alarm rate. Scaling the
hidden coordinates then gives the full primary mechanism and all
twelve per-transition sensitivities. The actual roles remain unnamed.
A fitted transition would give the stationary expected
[#3974 excess](https://github.com/DenisSergeevitch/whales2human/pull/3974)
at any fixed length, with no inference about a specific encounter.

## Reproduce

From this directory, Python 3.11+ standard library with assertions
enabled, no downloaded files.

```sh
python3 -I replay.py
python3 -I reject.py
```

[fit.py](fit.py) works on exact fractions, with a quadratic solver
for rational roots. It is an identification demonstration, not a
general estimator on noisy or incompatible input. [replay.py](replay.py)
uses stationary flux and direct first steps to cross-check the
measurement tables. The parameter comparisons allow only the same
common exchange of roles. All six orders of the three channels give
the same outcomes.

| Synthetic law | Rank | Result |
|---|---:|---|
| False probabilities 1/10, 1/5, 1/4 | 7 | All rates recovered exactly |
| No false alarms | 7 | All rates recovered exactly |
| Every sensitivity 1/2 | 1 | Abstain |
| One common alarm with probability 1/10 | 9 | Incompatible |

[reject.py](reject.py) checks whether an entire simultaneous
confidence box excludes rank seven or less. This implementation
of the optional finite test was chosen after the plan. It controls
the probability of a false rejection at 5% or below for one fixed
number of independent gaps. In a deterministic comparison, round
the exact 32 category probabilities to counts at 10², 10⁴, …, 10⁴⁸.
For the common alarm the first rejection was at 10²². Under independent
alarms at the same marginal rates the rule abstained throughout.
These are idealized rounding checks. They do not measure power or
give a required sample size. Applying the rank directly to noisy
tables can reject a valid model.

The calibration can absorb errors attached to each true missed start
into its apparent sensitivity. The [last example](proof.md) explains
why timing and independent acoustic evidence are still needed. No
recordings, observed communication effect or listener forecast.

## Worked example after the main fit

Apply the model to [the two ends of a recorded switch](bridge/README.md).
One exact computation separates adjacency from disagreement of the
hidden roles. In a constructed example, selection and marking each
reverse the expected switching sign, leaving apparent agreement with
the true direction. Includes a direct check by accumulating search
answers. These are illustrative consequences of the same model.
