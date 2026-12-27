"""Check the complete problem without solving linear or integer programs."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from model import (S, T, basis, check_row, decode, dot, exchange, interpolated,
                   legal, nuisance, pulse, split)
import packing
import stress


def decision(weights, observed, scale=1):
    """One, two or three normalized rows. Quantize at the two thresholds."""
    def label(w):
        value = 2*10**8*dot(w, observed)
        limit = 10001*S*sum(map(abs, w))*scale
        return int(value > limit)-int(value < -limit)

    levels = list(map(label, weights))
    if len(levels) == 3:
        level = max(levels[0], min(levels[1:]))
    else:
        assert len(levels) in (1, 2)
        level = max(levels)
    return {-1: "second", 0: "neither", 1: "first"}[level]


def exercise(a, b, certs, stress=False):
    """Try both locations, nuisance profiles and errors just inside the open ball."""
    rows = [decode(z, 61) for z in certs]
    controls = basis(a, b)
    # The noise on the difference can be split equally with opposite signs.
    limit = (10001*S)//(2*10**8)-1
    for sign in (-1, 1):
        baseline = [sum((i-5)*x for i, x in enumerate(col)) + sign*(-1)**j*limit
                    for j, col in enumerate(zip(*controls, strict=True))]
        assert decision(rows, baseline) == "neither"
        for arm, other, factor, name in ((a, b, 1, "first"), (b, a, -1, "second")):
            for half in (5*T, 8*T, 10*T, 12*T, 15*T):
                target = pulse(3*S+arm.d-half, 3*S+arm.d+half)
                obs = [x+factor*y for x, y in zip(baseline, target, strict=True)]
                assert decision(rows, obs) == name
                if stress:
                    weak = pulse(3*S+other.d-S, 3*S+other.d+S)
                    both = [10*x-factor*y for x, y in zip(obs, weak, strict=True)]
                    assert decision(rows, both, 10) == name


def candidates(calls):
    stats = Counter()
    full, single = set(), set()
    for i, j in combinations(sorted(calls), 2):
        a, b = calls[i], calls[j]
        if not legal(a, b):
            continue
        stats["spaced"] += 1
        if nuisance(a, b):
            stats["protected"] += 1
        elif interpolated(a, b):
            stats["interpolation"] += 1
        elif split(a, b):
            stats["split"] += 1
        else:
            full.add((i, j))
            if exchange(a, b):
                stats["exchange"] += 1
            else:
                single.add((i, j))
    print("Eligibility and successive exclusions", sorted(stats.items()))
    return single, full


def verify(events):
    doc = json.loads(Path(__file__).with_name("certificates.json").read_text())
    calls = {a.line: a for a in events}
    assert len(calls) == len(events) == 551
    one, whole = candidates(calls)
    bounds = {}
    for i, j, cert in doc["rows"]:
        assert (i, j) in one and (i, j) not in bounds
        a, b = calls[i], calls[j]
        bounds[i, j] = check_row(a, b, cert)
        exercise(a, b, [cert])
    single = list(map(tuple, doc["single"]))
    complete = list(map(tuple, doc["complete"]))
    assert set(single+complete) == set(bounds)
    print("Single-row packing, minimum", f"{min(bounds[e] for e in single):.9g}")
    for i, j, low, high in doc["double"]:
        a, b = calls[i], calls[j]
        assert exchange(a, b)
        small = check_row(a, b, low, (S, 2*S))
        large = check_row(a, b, high, (2*S, 3*S))
        exercise(a, b, [low, high])
        complete.append((i, j))
        print("Two rows", i, j, "minima", f"{small:.9g}", f"{large:.9g}")
    # Both active can cancel completely. These calls admit one common target.
    a, b = calls[106], calls[624]
    assert (106, 624) in single and abs(a.d-b.d) <= 3*T
    center = 3*S+(a.d+b.d)//2
    assert max(abs(center-3*S-c.d) for c in (a, b)) <= 15*S//100
    v = pulse(center-S, center+S)
    w = next(row for i, j, row in doc["rows"] if (i, j) == (106, 624))
    weights = [decode(w, 61)]
    assert any(v) and decision(weights, v) == "first"
    assert decision(weights, [-x for x in v]) == "second"
    assert decision(weights, [x-y for x, y in zip(v, v)]) == "neither"
    print("Single and double row decision checks passed, common-pulse cancellation 106 624")
    result = packing.check(calls, one, doc["single_windows"], single, "One row")
    assert result == (67, 4)
    result = packing.check(calls, whole, doc["complete_windows"], complete, "Full observations")
    assert result == (69, 4)
    stress.verify(calls, doc, one, whole, exercise)
    packing.synthetic()
