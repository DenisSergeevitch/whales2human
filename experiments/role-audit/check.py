"""Check the hard-cap risk frontier from the anonymous graph, using only integers.

The files are witnesses, not solver results to trust. IDs in proof.json index
the graph. Repeated rows in a distribution count with multiplicity.
"""

import json
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb, lcm, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph import edges_of, load_graph

# Character i names vertex ten[i]. At each knot choose a string uniformly.
KNOTS = [
    (F(0), ["246789"]),
    (F(1, 8), ["01235", "02356", "12356", "02359", "02369", "02569", "03569", "13579"]),
    (F(1, 4), ["0125", "2356", "1367", "0359"]),
    (F(1, 2), ["01", "235", "367", "59"]),
    (F(1), [""]),
]
EXTRA = [("027", "169", "34", "58"), ("07", "1269", "34", "58"), ("07", "12", "69", "34", "58")]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def vertices(ten, s):
    return tuple(ten[int(i)] for i in s)


def packing(blocks, bad):
    """Q >= intercept - slope*r. Enumerate every subset of each small block."""
    used = set()
    intercept = slope = F()
    for b in blocks:
        m = len(b)
        require(
            1 <= m <= 4 and len(set(b)) == m and used.isdisjoint(b), "overlap or invalid block"
        )
        used.update(b)
        events = [tuple(sorted(e)) for e in combinations(b, min(2, m))]
        require(all(e in bad for e in events), "missing failure")
        penalty = F(1, 2) if m == 4 else F(1)
        intercept += min(
            k + penalty * sum(set(p).isdisjoint(e) for e in events)
            for k in range(m + 1)
            for p in combinations(b, k)
        )
        slope += penalty * len(events)
    return intercept, slope


def distribution(ten, k, risk):
    if k <= 2:
        return [(F(k, 100), (v,)) for v in ten] + [(1 - F(k, 10), ())]
    for (a, p), (b, q) in zip(KNOTS, KNOTS[1:]):
        if a <= risk <= b:
            u = (risk - a) / (b - a)
            return [((1 - u) / len(p), vertices(ten, t)) for t in p] + [
                (u / len(q), vertices(ten, t)) for t in q
            ]
    raise ValueError("risk out of range")


def exact_risk(k, choices, outside, bad, n):
    """Fill remaining slots by a uniform cyclic shift. Count every missed panel."""
    require(
        all(p >= 0 for p, s in choices) and sum(p for p, s in choices) == 1, "probabilities"
    )
    width = len(outside)
    denominator = lcm(*(p.denominator for p, s in choices))
    rotations = []
    for p, local in choices:
        if not p:
            continue
        extra = k - len(local)
        require(0 <= extra <= width, "infeasible slots")
        seen = [0] * n
        for offset in range(width):
            panel = (*local, *(outside * 2)[offset : offset + extra])
            require(len(set(panel)) == k and all(0 <= v < n for v in panel), "bad panel")
            for v in panel:
                seen[v] |= 1 << offset
        rotations.append((int(p * denominator), seen))

    def missed(e):
        return sum(w * (width - (m[e[0]] | m[e[-1]]).bit_count()) for w, m in rotations)

    return F(max(map(missed, bad)), width * denominator)


def frontier(proof, events, n, forced):
    """Removing mandatory questions costs one slot each and covers all their edges."""
    ten = proof["ten"]
    require(len(set(ten)) == len(ten) == 10 and set(ten).isdisjoint(forced), "ten vertices")
    bad = {e for e in events if forced.isdisjoint(e)}
    blocks = [t for t in proof["blocks"] if forced.isdisjoint(t)]
    outside = sorted(set(proof["cover"]) - set(ten) - forced)
    require(len(outside) == 45 - len(forced) and all((t,) in events for t in forced), "outside")
    lines = [packing(blocks + [vertices(ten, s) for s in variant], bad) for variant in EXTRA]
    shift = len(forced)
    require(
        lines
        == [
            (51 - shift, 53 - shift),
            (F(101, 2) - shift, 51 - shift),
            (50 - shift, 50 - shift),
        ],
        "unexpected packing charges",
    )
    curve = {}
    for budget in range(52) if not forced else (32, 48, 49, 50, 51):
        k = budget - len(forced)
        r = max((a - k) / b for a, b in lines)
        choice = distribution(ten, k, r)
        require(exact_risk(k, choice, outside, bad, n) == r, f"open bound at {budget}")
        curve[budget] = r
    require(curve[48] > F(1, 20) >= curve[49] and curve[50] > 0 == curve[51], "cutoffs")
    return curve


def checked_cover(rows, events, n):
    cover = set(rows)
    require(len(rows) == len(cover) == 51 and cover <= set(range(n)), "cover size")
    require(all(cover.intersection(e) for e in events), "uncovered failure")
    return cover


def quotas(g, proof, events, goals, cover):
    """Equal quotas, and equal quotas together with the ten forced questions."""
    group = g["group"]
    cells = [{i for i, v in enumerate(group) if v == j} for j in range(4)]
    balanced = checked_cover(proof["balanced"], events, len(group))
    require(all(len(s & balanced) <= 20 <= m for s, m in zip(cells, g["sizes"])), "padding")
    pairs = proof["disjoint"]
    require(
        len(pairs) == 18
        and len(set().union(*pairs)) == 36
        and all(
            len(e) == 2 and tuple(e) in events and set(e) <= cells[1] - goals for e in pairs
        )
        and len(goals & cells[1]) == 2,
        "twenty disjoint requirements",
    )
    # q random slots out of each padded cell attain the disjoint lower bound.
    width = len(pairs) + len(goals & cells[1])
    equal = [F(width - q, width) for q in range(width + 1)]
    require(F(1, len(pairs)) > F(1, 20), "forcing both singles should exclude q=19")
    weighted = proof["weighted"]
    require(
        len(goals & cells[2]) == 6
        and len(weighted) == 15
        and all(tuple(e) in events and set(e) <= cells[2] - goals for e in weighted)
        and max(Counter(i for e in weighted for i in e).values()) <= 2,
        "weighted bound",
    )
    plans = []
    for j, cell in enumerate(cells):
        target = cell & goals
        if j == 2:
            options = [target | set(p) for p in proof["design"]]
        else:
            pool = sorted((cell if j == 3 else cover & cell) - goals)
            extra = 8 - len(target)
            options = [target | set((pool * 2)[i : i + extra]) for i in range(len(pool))]
        require(options and all(len(p) == 8 and target <= p <= cell for p in options), "quotas")
        plans.append(options)

    def miss(e):
        return prod(
            F(sum(p.isdisjoint(e) for p in plans[c]), len(plans[c]))
            for c in {group[v] for v in e}
        )

    worst = max(map(miss, events))
    require(
        worst == F(len(weighted) - 2 * (8 - len(goals & cells[2])), len(weighted)),
        "balanced upper bound",
    )
    size = len(cells) * width
    five = next(q * len(cells) for q, r in enumerate(equal) if 20 * r <= 1)
    return {"equal": [str(equal[8]), five, size], "equal_and_ten": [str(worst), size, size]}


def triage(g, events, targets):
    """Uniform controls without replacement in each original cell, after ten goals."""
    group = g["group"]
    fixed = Counter(group[v] for v in targets)

    def miss(e):
        if targets.intersection(e):
            return F(0)
        p = F(1)
        for c, h in Counter(group[i] for i in e).items():
            m = g["sizes"][c] - fixed[c]
            k = 8 - fixed[c]
            p *= F(comb(m - h, k), comb(m, k))
        return p

    return str(max(map(miss, events)))


def tolerance(curve):
    # A common missed review can hide every discrepancy at once.
    return {str(k): str((F(1, 20) - curve[k]) / (1 - curve[k])) for k in (49, 50, 51)}


def check(g, proof):
    events = set(edges_of(g))
    n = len(g["group"])
    require(
        g["sizes"] == [131, 128, 97, 43]
        and g["targets"] == 10
        and g["singles"] == 11
        and len(events) == 1107
        and n == 150,
        "roster",
    )
    cover = checked_cover(proof["cover"], events, n)
    goals = set(range(g["targets"]))
    free = frontier(proof, events, n, set())
    fixed = frontier(proof, events, n, goals)

    def summary(curve):
        return [
            str(curve[32]),
            min(q for q, r in curve.items() if 20 * r <= 1),
            min(q for q, r in curve.items() if r == 0),
        ]

    caps = {
        "free": summary(free),
        "ten": summary(fixed),
        **quotas(g, proof, events, goals, cover),
    }
    return dict(
        risk32_min5_min0=caps,
        max_review_miss={"free": tolerance(free), "ten": tolerance(fixed)},
        triage=triage(g, events, goals),
        risk_by_cap=[str(free[k]) for k in range(52)],
    )


if __name__ == "__main__":
    result = check(*load_graph())
    expected = json.loads(Path(__file__).with_name("expected.json").read_text())["risk"]
    require(result == expected, "public risk summary changed")
    print(json.dumps(result, indent=2))
