"""Post hoc, after the third review (26 December 2026). How often would the readings proposed for a next test come out?

    python3 -I experiments/slow-click-guide/power.py > experiments/slow-click-guide/power.txt

A made-up study draws whole weeks of the 2022 + 2024-25 cases until it has the given number of cases. Its counts after the cue
are scaled so that the weeks together have exactly the effect put in. Its 95% range comes from drawing its own weeks again.
- "No drop": the whole range lies within the limit, 5 points or 9.4 points (half of T-1439's size, the line of plan.md).
- "Drop": the effect is -5% or lower and the whole range lies below 0, also without the heaviest week.
Real slow-click bouts only. The added rows of the proposed test bring a spread of their own, so all numbers here are too good."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chance  # noqa: E402

LIMITS, TRUTHS = (0.05, 0.094), (-0.04, -0.10, -0.188)
SIZES = (1047, 2000, 3000, 4000, 6000, 8000, 9000, 10000, 12000, 13000, 14000)


def studies(x, size, pair, count=1000, reps=400):
    S, n = chance.by_week(x)
    S = S[[pair[0], pair[1], pair[0] + 3, pair[1] + 3]]
    ratio = lambda s: s[..., 0] / s[..., 1] / (s[..., 2] / s[..., 3])
    S[0] /= ratio(S.sum(1))                                       # no effect over all weeks
    rng, none, drop = np.random.default_rng(3), np.zeros(len(LIMITS)), np.zeros(len(TRUTHS))

    def span(m):
        return np.percentile(ratio(rng.multinomial(m.sum(), m / m.sum(), reps) @ S.T), [2.5, 97.5])

    for _ in range(count):
        k = rng.integers(0, len(n), int(size / n.mean() * 2) + 60)
        m = np.bincount(k[np.cumsum(n[k]) - n[k] < size], minlength=len(n))
        mid, (lo, hi) = ratio(S @ m), span(m)
        none += [1 - t < lo and hi < 1 + t for t in LIMITS]
        m[np.where(m > 0, n, 0).argmax()] -= 1                    # without the heaviest week
        top = max(hi, span(m)[1])
        drop += [mid * (1 + t) <= 0.95 and top * (1 + t) < 1 for t in TRUTHS]      # an effect scales every ratio alike
    return *(none / count), *(drop / count)


def main():
    x = np.vstack([chance.cases(chance.read(y)) for y in (2022, 2024)])
    for name, pair in (("Baseline: last 20 s before the first slow click (the plan)", (0, 1)), ("Baseline: the 20 s before those", (0, 2))):
        print(f"{name}. Share of 1,000 studies")
        print("   cases   'no drop' when there is none, limit 5 points / 9.4 points   'drop' when it is -4% / -10% / -18.8%")
        for size in SIZES:
            a, b, c, d, e = studies(x, size, pair)
            print(f"   {size:5d}   {a:27.0%} {b:14.0%}   {c:35.0%} {d:7.0%} {e:7.0%}")


if __name__ == "__main__":
    main()
