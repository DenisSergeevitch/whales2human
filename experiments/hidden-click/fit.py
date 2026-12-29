"""T-4555. Exact location sets at a given arrival allowance. All units are ticks."""

# kappa = 2 c v/(c^2+v^2), c=1500 and v=4.5
K, D = 6000, 1000009


def level(x, y, sigma):
    """Return the most restrictive passing rule, 4 if all fail."""
    assert len(x) == len(y) >= 2 and sigma >= 0
    # b lies between lo / ld and hi / hd.
    lo, ld, hi, hd = D - K, D + K, D + K, D - K
    constant = affine = True
    twice = 2 * sigma
    width = 2 * twice
    for j in range(1, len(x)):
        for i in range(j):
            u, w = x[j] - x[i], y[j] - y[i]
            assert u > 0 and w > 0
            excess = abs(w - u) - width
            if D * excess > K * (u + w):
                return 4
            if excess > 0:
                constant = False
            if affine:
                if (w - twice) * ld > lo * (u + twice):
                    lo, ld = w - twice, u + twice
                if u > twice and (w + twice) * hd < hi * (u - twice):
                    hi, hd = w + twice, u - twice
                if lo * hd > hi * ld:
                    affine = False
    assert affine or not constant
    return 1 if constant else 2 if affine else 3


def omit(v, k):
    return v[:k] + v[k + 1:]


def slots(x, short, sigma, ends=False):
    """Length of x is one more. Do not pass the removed timestamp or index."""
    assert len(x) == len(short) + 1
    allowed = range(len(x)) if ends else range(1, len(x) - 1)
    return {k: level(omit(x, k), short, sigma) for k in allowed}


def classify(solutions, rule, hidden):
    ids = [k for k, threshold in solutions.items() if threshold <= rule]
    if not ids:
        return 4
    return 2 * (len(ids) > 1) + (hidden not in ids)


def passes_motion(x, short, sigma):
    """Faster short circuit for a large pool of wrong partners."""
    for k in range(1, len(x) - 1):
        match = omit(x, k)
        for j in range(len(short) - 1, 0, -1):
            for i in range(j):
                u, w = match[j] - match[i], short[j] - short[i]
                if D * (abs(w - u) - 4 * sigma) > K * (u + w):
                    break
            else:
                continue
            break
        else:
            return True
    return False
