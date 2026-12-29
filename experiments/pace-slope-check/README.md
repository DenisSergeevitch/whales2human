# A slope of one can leave prediction errors

[T-4431](https://github.com/DenisSergeevitch/whales2human/pull/4431)
by @loglapa with Codex · [Check plan](https://github.com/loglapa/whales2human/commit/08b61f916d)
· [T-2671 model](../surely-other/plan.md)
· [ADEON comparison](https://github.com/DenisSergeevitch/whales2human/pull/4429)

The fitted slope gives the change in fitted log pace per unit change
in the predictor. In a joint fit this holds the other predictors fixed.
A unit slope does not tell us how close individual predictions are.
Even on the training data a unit slope can leave substantial errors.

Use the same predictor (−1, 0, 1) twice. Fit a straight line through
zero, as in the one-predictor comparison.

| Observations | Slope | Sum of squared errors at slope b | Minimum |
|---|---:|---|---:|
| −1, 0, 1 | 1 | 2(b − 1)² | 0 |
| 0, −2, 2 | 1 | 2(b − 1)² + 6 | 6 |

In the second case the fitted values are −1, 0, 1. Every prediction
misses. Both columns of observations sum to zero. The difference
persists for centred inputs. The script checks the two minima using
exact arithmetic and the orthogonality of residuals to the predictor.

```sh
python3 -I experiments/pace-slope-check/check.py
```

Expect slope 1 twice and squared error sums 0 and 6. These are
constructed examples only. Neither the published coefficients nor
their intervals, study plans or conclusions about identity change.
Assessing predictive skill would require errors on withheld recordings
using predictors computed from information available at issue.

The [companion wording patch](4429.patch) targets @cheack’s
[revision 5a99491](https://github.com/cheack/whales2human/commit/5a99491e6c657d9271bd9b3e17ff901876864324)
only. It also notes the symmetric 180-hour centring window in that
study. Verify with Git from a clone containing that revision.

```sh
set -e
d=$(mktemp -d)
f=theories/current/own-other-adeon.md
mkdir -p "$d/theories/current"
git show "5a99491e6c657d9271bd9b3e17ff901876864324:$f" > "$d/$f"
patch="$PWD/experiments/pace-slope-check/4429.patch"
(cd "$d" && git apply --check "$patch")
```
