#!/usr/bin/env python3
"""Synthetic date-level calibration for delayed-roles, using NumPy alone.

Run with python3 -I experiments/delayed-roles/calibration.py. No inputs or project modules are read.
Dates are independent. Contrasts have equal expected gains, unit marginal
standard deviations and within-date correlation 0.5. All support and
sensitivity requirements outside the date scores are assumed satisfied.
The first of the three contrasts is the primary contrast. "Any" means
at least one *same* contrast meets every requirement in that row.
"""

from math import comb, sqrt
import numpy as np

SEED = 794
PANELS = 100_000
ALPHA = 0.05
K = 3
MIN_POSITIVE = 5
MIN_MEAN = 0.2
MEANS = (0.0, 0.2, 1.0, 2.0)
COV = 0.5 * (np.eye(K) + np.ones((K, K)))


def tails(dates):
    """P[Binomial(dates, 1/2) >= k], indexed by number of strictly positive dates."""
    return np.array([sum(comb(dates, j) for j in range(k, dates + 1)) / 2**dates
                     for k in range(dates + 1)])


def holm(p):
    """Reject in ascending p order until the first Holm threshold failure."""
    order = np.argsort(p, axis=1, kind="stable")
    ordered = np.take_along_axis(p, order, axis=1)
    cutoffs = ALPHA / np.arange(K, 0, -1)
    passed = np.logical_and.accumulate(ordered <= cutoffs, axis=1)
    reject = np.empty_like(passed)
    np.put_along_axis(reject, order, passed, axis=1)
    return reject


def wilson(hits, total):
    """95% Monte Carlo interval for a simulated pass probability."""
    z = 1.959963984540054
    p = hits / total
    center = p + z*z/(2*total)
    radius = z * sqrt(p * (1-p)/total + z*z/(4*total*total))
    denom = 1 + z*z/total
    return max(0., (center-radius)/denom), min(1., (center+radius)/denom)


def passes(x):
    """Score gates separately for each contrast and then jointly."""
    n = x.shape[1]
    count = (x > 0.).sum(axis=1)
    score = (x.mean(axis=1) >= MIN_MEAN)
    sign = (count >= MIN_POSITIVE)
    # The smallest leave-one-date-out mean omits the largest date gain.
    deletion = (x.sum(axis=1) - x.max(axis=1)) / (n-1) > 0.
    p = tails(n)[count]
    adjusted = holm(p)
    # At n=6,7 no less-than-unanimous sign count meets even alpha=.05.
    if n in (6, 7):
        assert np.array_equal(adjusted, count == n)
    operational = score & sign & deletion
    return {
        "score_only": score,
        "five_positive_only": sign,
        "deletion_only": deletion,
        "positive_and_deletion": sign & deletion,
        "score_and_five_positive": score & sign,
        "all_except_Holm": operational,
        "exact_sign_only": p <= ALPHA,
        "Holm_only": adjusted,
        "all_including_Holm": operational & adjusted,
    }


def print_thresholds(n):
    t = tails(n)
    print(f"# dates={n}, exact one-sided sign tails")
    print("# " + " ".join(f"{k}/{n}={p:.8f}" for k,p in enumerate(t)))
    for rank in range(1, K + 1):
        limit = ALPHA / (K + 1 - rank)
        ok = np.flatnonzero(t <= limit)
        print(f"# Holm rank {rank}, threshold={limit:.8f}, "
              f"minimum strictly positive dates={ok[0] if ok.size else 'none'}")


def rate(hits, total):
    lo,hi = wilson(hits,total)
    return f"{hits}\t{hits/total:.6f}\t{lo:.6f}\t{hi:.6f}"


def run():
    # Verify step-down stopping, equal-p handling, and the strict deletion rule.
    assert np.array_equal(holm(np.array([[.001, .0251, .03], [.005, .005, .005],
                                         [.045, .006, .024]])),
                          [[True,False,False],[True,True,True],[True,True,True]])
    test = np.array([[1.,1.,1.,1.,-4.,6.], [1.,1.,1.,1.,1.,0.]])
    check = passes(np.repeat(test[:, :, None], K, axis=2))
    assert not check["deletion_only"][0,0]
    assert check["five_positive_only"][1,0] and not check["Holm_only"][1,0]

    print(f"# seed={SEED}, independent draws in listed order, {PANELS} panels per scenario")
    print("# NumPy default_rng, multivariate normal by Cholesky, SD=1, correlation=0.5")
    print("# Rates in [0,1]. At mean zero the pass counts are false alarms.")
    print("# Wilson intervals describe simulation noise only. "
          "No real inputs, missing data, tuning or support tests.")
    rng = np.random.default_rng(SEED)
    total = 0
    errors = 0
    print("dates\ttrue_mean\tattempts\terrors\tgate\tprimary_hits\tprimary_rate"
          "\tprimary_lower95\tprimary_upper95\tany_hits\tany_rate"
          "\tany_lower95\tany_upper95\tprimary_false_alarms\tany_false_alarms")
    for n in (7, 6):
        print_thresholds(n)
        for mu in MEANS:
            draws = rng.multivariate_normal(np.full(K, mu), COV, size=(PANELS,n),
                                             method="cholesky")
            valid = np.isfinite(draws).all(axis=(1,2))
            bad = PANELS - int(valid.sum())
            total += PANELS
            errors += bad
            if bad:
                raise ArithmeticError(f"{bad} non-finite panels in {PANELS} attempts")
            print(f"# empirical primary mean gain={draws[:,:,0].mean():.6f}, "
                  f"SD={draws[:,:,0].std():.6f}, "
                  f"correlation(1,2)={np.corrcoef(draws[:,:,0].ravel(),draws[:,:,1].ravel())[0,1]:.6f}")
            for label, passed in passes(draws).items():
                primary = int(passed[:,0].sum())
                any_hit = int(passed.any(axis=1).sum())
                false_counts = f"{primary}\t{any_hit}" if mu == 0 else "NA\tNA"
                print(f"{n}\t{mu:g}\t{PANELS}\t{bad}\t{label}\t"
                      f"{rate(primary,PANELS)}\t{rate(any_hit,PANELS)}\t{false_counts}")
    print(f"# Total panel attempts={total}, errors={errors}")


if __name__ == "__main__":
    run()
