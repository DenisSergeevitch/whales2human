"""Finite exact checks of signed phase counts and the six-period-length bound."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from random import Random


def folded_phases(L, H, z):
    out = Counter()
    for loc, weight in ((z - H, 1), (H - z, 1), (z + H, -1), (-z - H, -1)):
        periods, a = divmod(loc, 2 * L)
        out[a] += weight * (-1 if periods % 2 else 1)
    return {a: w for a, w in out.items() if w}


def check_phases():
    source_count = pair_count = 0
    max_cancel = Counter()
    for L in (3, 4, 7, 12, 31):
        for H in range(1, L):
            phases = {z: folded_phases(L, H, z) for z in range(1, L)}
            for z, phase in phases.items():
                source_count += 1
                assert set(phase) == {(-p) % (2 * L) for p in phase}
                assert {abs(w) for w in phase.values()} <= {1, 2}
                assert {p for p, w in phase.items() if abs(w) == 2} == (
                    {0} if z == H else set()
                )
                assert (1 not in {abs(w) for w in phase.values()}) == (
                    z == H and 2 * H == L
                )
                if z != H:
                    assert len(phase) == (2 if z + H == L else 4)
            for a, b in product(phases, repeat=2):
                if a == H or b == H:
                    continue
                for sign, required in product((1, -1), repeat=2):
                    # Equal ranges are excluded. The sign of d is fixed by
                    # the ranges; each distinct d can match at most one x.
                    result = set()
                    for p, v in phases[a].items():
                        for q, w in phases[b].items():
                            delta = q - p
                            shift = (-delta + L) // (2 * L)
                            d = delta + 2 * L * shift
                            if not -L < d < L or d * required <= 0:
                                continue
                            if v + sign * w * (-1 if shift % 2 else 1) == 0:
                                result.add(d)
                    pair_count += 1
                    limit = 5 if sign == 1 else 6
                    assert len(result) <= limit, (L, H, a, b, sign, required, result)
                    max_cancel[sign] = max(max_cancel[sign], len(result))
    print(
        "single-fold checks",
        source_count,
        "signed phase-pair cases",
        pair_count,
        "max offsets",
        dict(max_cancel),
    )


def radical(n):
    """sqrt(n)=q sqrt(d), where d is square-free, exact integer factors."""
    q = 1
    d = n
    p = 2
    while p * p <= d:
        while d % (p * p) == 0:
            d //= p * p
            q *= p
        p += 1
    return q, d


def atoms(L, H, z, R, theta, sign, cap):
    span = (H + cap) // (2 * L) + 3
    for n in range(-span, span + 1):
        for u, w in ((z + 2 * n * L, 1), (-z + 2 * n * L, -1)):
            x = abs(u - H)
            if x > cap:
                continue
            q, d = radical(R * R + x * x)
            coeff = sign * w * (-1 if n % 2 else 1)
            # With integer onsets, equality of irrational arrival times
            # requires equal radicand and onset. Integer arrivals can have
            # distinct delays and onsets, with rational amplitude sums.
            key = (theta + q, 0, 0) if d == 1 else (theta, q, d)
            yield key, Fraction(coeff, q * d), x


def classify(L, H, z, R, theta):
    if len(set(R)) != 1 or len(set(theta)) != 1 or 3 * H != 2 * L:
        return False
    d = z[0] - H
    return 0 < 3 * d < L and sorted(z[1:]) == sorted((H - d, d))


def test_bound(L, H, z, R, theta, P, A):
    # Use the shortened threshold X' without any floating-point square root.
    # The original rational X bounds all possibly coincident paths needed here.
    X = Fraction(A + P) + Fraction(P * P, 2 * L)
    end = X + 6 * L
    cap = (end + P + A).__ceil__()
    B = max(Fraction(0), Fraction(P * P - L * L, 2 * L))
    sums = defaultdict(Fraction)
    selected = set()
    for i in range(3):
        for key, w, x in atoms(L, H, z[i], R[i], theta[i], 1 if i == 0 else -1, cap):
            sums[key] += w
            offset = x - A - 6 * L
            if offset <= 0 or offset * offset <= P * P + B * B:
                selected.add(key)
    found = any(sums[key] for key in selected)
    assert found != classify(L, H, z, R, theta), (L, H, z, R, theta, P, A)
    return found


def main():
    check_phases()
    rng = Random(29122026)
    counts = Counter()
    for _ in range(6000):
        L = rng.randint(3, 18)
        H = rng.randrange(1, L)
        P = rng.randint(1, 10)
        A = rng.randint(0, 6)
        z = tuple(rng.randrange(1, L) for _ in range(3))
        R = tuple(rng.randint(1, P) for _ in range(3))
        theta = tuple(rng.randint(0, A) for _ in range(3))
        if rng.randrange(3) == 0:
            theta = (theta[0],) * 3
        found = test_bound(L, H, z, R, theta, P, A)
        counts["nonzero" if found else "classified"] += 1
    # Include all exact classified depth triples on these integer layers.
    for L in (6, 9, 12, 15, 18):
        H = 2 * L // 3
        for d in range(1, L // 3):
            assert not test_bound(L, H, (H + d, H - d, d), (3, 3, 3), (2, 2, 2), 5, 7)
            counts["classified"] += 1
    print("exact integer sample checks", dict(counts))


if __name__ == "__main__":
    main()
