"""T-4992. Recheck fixed Track decisions from published counts with standard Python.

Read each pair of rows as N, V. Tests below invert binomial tails directly.
The last calculation adds alarm uncertainty after seeing the results.
"""
from math import exp, lgamma, log, log1p


def upper(k, n, tail):
    """One-sided Clopper-Pearson upper probability via P(X <= k) = tail."""
    if k == n:
        return 1.
    left, right = k/n, 1.
    log_comb = lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)
    for _ in range(50):
        p = (left+right)/2
        term = exp(log_comb + k*log(p) + (n-k)*log1p(-p))
        total = term
        for j in range(k, 0, -1):
            term *= j/(n-j+1)*(1-p)/p
            total += term
            if term < 1e-19:
                break  # Downward ratios below one for p >= k/n.
        if total > tail:
            left = p
        else:
            right = p
    return (left+right)/2


def lower_gain(n, g, l, tail):
    return 1-upper(n-g, n, tail)-upper(l, n, tail)


def recount(rows, n):
    for name, row in zip('NV', rows):
        a, b, g, l, target = row[:5]
        assert a-b == g-l and g+l <= n
        lo = lower_gain(n, g, l, .05/4)
        assert abs(100*lo-target) < 5.01e-6
        print(name, 'difference_pp %.5f lower_pp %.5f' % (100*(a-b)/n, 100*lo))


# Columns: first hits, second hits, gains, losses and reported lower limit (points).
# Main study rows add total background alarms and weak-pair background alarms.
PRIMARY = [(1091, 522, 640, 71, 8.25325, 50, 20),
           (659, 302, 430, 73, 4.86463, 51, 23)]
JITTER = [(319, 164, 209, 54, 5.33643),
          (182, 107, 116, 41, 1.80634)]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    print('Track minus M')
    recount(PRIMARY, 6000)
    print('Common minus independent, Track')
    recount(JITTER, 2000)
    print('Post-plan: eight simultaneous one-sided limits within primary panels')
    for tag, (_, _, g, l, _, overall, weak) in zip('NV', PRIMARY):
        q = .05/8
        lo = lower_gain(6000, g, l, q)
        w, s = [upper(k, 6000, q) for k in (weak, overall-weak)]
        print(tag, 'lower_gain_pp %.5f upper_weak_FP_pct %.5f upper_strong_FP_pct %.5f'
              ' upper_equal_mix_FP_pct %.5f' % (100*lo, 100*w, 100*s, 50*(w+s)))
