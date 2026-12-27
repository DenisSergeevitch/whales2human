"""Second-dip sensitivity analysis. All comparisons use integers."""
from fractions import Fraction
import json
from pathlib import Path

from model import S, T, R, basis, decode, dot, exchange, legal, pulse, verts
import packing


FULL = (S, 3*S)


def extrema(a, b, cert, first=FULL, second=FULL):
    """Restrict dominant widths only. Both weaker families remain complete."""
    assert legal(a, b)
    w = decode(cert, 61)
    norm = sum(map(abs, w))
    assert norm and all(dot(w, v) == 0 for v in basis(a, b))

    def low(arm, limits):
        return min(dot(w, v) for v in verts(arm.d, *limits))

    def high(arm):
        return max(0, max(dot(w, v) for v in verts(arm.d)))

    return S*norm, ((low(a, first), high(b)), (low(b, second), high(a)))


def score(a, b, cert, first=FULL, second=FULL):
    scale, limits = extrema(a, b, cert, first, second)
    return min(10*m-h for m, h in limits), 10*scale


def reserve(a, b, cert, first=FULL):
    """Largest weaker ratio certified by the two endpoint inequalities."""
    scale, limits = extrema(a, b, cert, first)
    return min(Fraction(10**8*m-10001*scale, 10**8*h) for m, h in limits if h > 0)


def original_reserve(calls, original):
    margins = [reserve(calls[i], calls[j], row) for i, j, row in original["rows"]
               if [i, j] in original["complete"]]
    for i, j, low, high in original["double"]:
        margins.append(reserve(calls[i], calls[j], low, (S, 2*S)))
        margins.append(reserve(calls[i], calls[j], high, (2*S, 3*S)))
    return min(margins)


def bound(a, b, cert, first=FULL, second=FULL):
    gain, scale = score(a, b, cert, first, second)
    assert 10**8 * gain >= 10001*scale
    return gain/scale


def obstruction(a, b, proof):
    """A weighted sum of the two dominance tests is too close to nuisance."""
    controls, positive, penalty = proof
    u = decode(controls, 15)
    families = [verts(a.d), verts(b.d)]

    def totals(entries):
        return [sum(decode(x, len(v), True)) for x, v in zip(entries, families, strict=True)]

    alpha, beta = totals(positive), totals(penalty)
    assert sum(alpha) > 0 and alpha[0] >= 10*beta[1] and alpha[1] >= 10*beta[0]
    combined = [dot(col, u) for col in zip(*basis(a, b), strict=True)]
    for plus, minus, family in zip(positive, penalty, families, strict=True):
        for sign, terms in ((1, plus), (-1, minus)):
            for j, coefficient in terms:
                for k, x in enumerate(family[j]):
                    combined[k] += sign*coefficient*x
    residual = max(map(abs, combined))
    assert 10**8 * residual < 10001*sum(alpha)*S
    return residual/(sum(alpha)*S)


def collision(a, b):
    """Exhibit two indistinguishable dominant locations on complete profiles."""
    x, p = a.d+R, a.p
    f = max(S, b.d-R)
    assert 4*T <= x < p < 5*T and S <= f < 11*T
    assert abs(f-b.d) <= R
    # Amplitudes A and B are dominant. C is the weak signal on the second arm.
    A = (5*T-p)*(11*T-f)
    B = (p-x)*T
    C = (p-x)*(f-S)
    assert A >= 1 and B >= 1 and 0 <= 10*C <= A
    assert not C or abs(11*T-b.d) <= R

    def H(center, radius):
        return pulse(3*S+center-radius, 3*S+center+radius)

    profiles = (H(x, S), H(f, 5*T), H(11*T, 5*T), H(p, S), H(0, 5*T))
    for v, t, u, pace, onset in zip(*profiles, strict=True):
        assert A*v-C*u+B*t == (A+B-C)*pace-(B-C)*onset
    return Fraction(C, A)


def verify(calls, original, single_edges, full_edges, exercise):
    data = json.loads(Path(__file__).with_name("weaker.json").read_text())
    single = list(map(tuple, data["single"]))
    prior = set(map(tuple, original["single"]))
    frozen = 0
    for i, j, cert in original["rows"]:
        if (i, j) in prior:
            gain, scale = score(calls[i], calls[j], cert)
            frozen += (10**8 * gain >= 10001*scale)
    print("Weaker dip, original pairs and weights passing without refit", frozen)
    gains, failures = {}, {}
    for i, j, cert in data["rows"]:
        assert (i, j) in single_edges and (i, j) not in gains
        gains[i, j] = bound(calls[i], calls[j], cert)
        exercise(calls[i], calls[j], [cert], stress=True)
    for i, j, proof in data["blocked"]:
        assert (i, j) in prior and (i, j) not in failures
        failures[i, j] = obstruction(calls[i], calls[j], proof)
    assert not set(gains).intersection(failures)
    assert set(gains) == (prior-set(failures)) | set(single)
    print("Weaker dip, original packing feasible with refitted rows", len(prior)-len(failures))
    print("Original scalar pairs ruled out", sorted(failures),
          "largest obstruction residual", f"{max(failures.values()):.9g}")
    print("New scalar packing, unchanged pairs", len(prior.intersection(single)),
          "minimum", f"{min(gains[e] for e in single):.9g}")
    result = packing.check(calls, single_edges-set(failures), original["single_windows"], single,
                           "Weaker dip, one row")
    assert result == (67, 4)

    # Two measurements as in the plan. For the second new pair subdivide
    # the second-dominant family as well, using a third row.
    complete = single.copy()
    complete.remove((3038, 3048))
    i, j, low, high = data["double"]
    a, b = calls[i], calls[j]
    assert exchange(a, b)
    m = [bound(a, b, low, (S, 2*S)), bound(a, b, high, (2*S, 3*S))]
    exercise(a, b, [low, high], stress=True)
    print("Weaker dip, two rows", i, j, "minimum", f"{min(m):.9g}")
    complete.append((i, j))

    i, j, low, middle, last = data["triple"]
    a, b = calls[i], calls[j]
    assert exchange(a, b)
    m = [bound(a, b, low, (S, 2*S)),
         bound(a, b, middle, (2*S, 3*S), (S, 25*T)),
         bound(a, b, last, (2*S, 3*S), (25*T, 3*S))]
    exercise(a, b, [low, middle, last], stress=True)
    print("Weaker dip, three rows", i, j, "minimum", f"{min(m):.9g}")
    complete.append((i, j))

    blocked = {e for e in full_edges if 1198 in e}
    ratios = [collision(calls[1198], calls[j if i == 1198 else i]) for i, j in blocked]
    lower, upper = original_reserve(calls, original), max(ratios)
    assert 0 < lower < upper <= Fraction(1, 10)
    print("Original 69 certified through ratio", lower, f"{float(lower):.9g}")
    print("At most 68 from ratio", upper, f"{float(upper):.9g}")
    print("Complete-profile collisions on 1198", sorted(blocked))
    result = packing.check(calls, full_edges-blocked, data["windows"], complete,
                           "Weaker dip, full observations")
    assert result == (68, 4)
