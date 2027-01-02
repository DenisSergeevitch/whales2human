"""Recount from clicks as they arrive. Share only the verified sheet reader."""

import itertools
import runpy
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import isclose, log
from pathlib import Path

scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
reader = scorer["clips"]
S = 1000000


def sign(t):
    return (
        1 if sum(y - x for x, y in itertools.pairwise(t[1:])) < (len(t) - 2) * (t[1] - t[0]) else -1
    )


def recount(rows, end, totals):
    times = {r.i: r.t for r in rows}
    B = {r.i for r in rows if r.b}
    events = sorted((t, i) for i in times for t in times[i])
    alarms = sorted((t + S, i) for i in times if i not in B for t in times[i][2:])
    past = defaultdict(list)
    j = 0
    used, switches = [], []
    for u, i in alarms:
        while j < len(events) and events[j][0] < u:
            t, k = events[j]
            past[k].append(t)
            j += 1
        cue = past[i]
        bs = [k for k in past if k in B]
        if cue[-1] != u - S or not bs:
            continue
        last = max(past[k][-1] for k in bs)
        if last >= cue[0]:
            continue
        choices = [
            k
            for k in past
            if k not in B
            and len(past[k]) == len(cue)
            and cue[0] - 30 * S <= past[k][0]
            and past[k][-1] < cue[0]
        ]
        if not choices:
            continue

        def conflict(k, j=j):
            return any(abs(t - v) <= 2000 and k != l for t in past[k] for v, l in events[:j])

        if conflict(i):
            continue
        x = sign(cue)
        opposite = any(sign(past[k]) != x and not conflict(k) for k in choices)
        if opposite:
            switches.append(u)
        if (used and u - used[-1] < 10 * S) or conflict(choices[-1]):
            continue
        used.append(u)
        z = sign(past[choices[-1]])
        totals["issues"] += 1
        totals["any control differs"] += opposite
        totals["latest differs"] += x != z
        recent = [k for k in past if past[k][0] >= u - 10 * S]
        a = 1 + sum(k in B for k in recent)
        b = 2 + len(recent) - a
        q = F(a, a + b)
        w = F(2 * a, 2 * a + b) if x == 1 else F(a, a + 2 * b)
        counts = [[1, 1], [1, 1]]
        for k, l in zip(bs[-6:], bs[-6:][1:]):
            counts[past[l][0] - past[k][-1] > 4 * S][len(past[l]) == 5] += 1

        def prob(mid, counts=counts, age=u - last):
            other, five = counts[age + mid * S > 4 * S]
            return F(five, five + other)

        def joint(early, q=q, prob=prob):
            first, second = q * early, q * (1 - early)
            return [
                1 - q,
                first * prob(1),
                first * (1 - prob(1)),
                second * prob(6),
                second * (1 - prob(6)),
            ]

        left, right = joint(w), joint(q)
        assert sum(left) == sum(right) == 1
        for k in [1, 3]:
            assert left[k] * right[k + 1] == right[k] * left[k + 1]

        def collapse(v):
            return v[0], v[1] + v[3], v[2] + v[4]

        p, r = collapse(left), collapse(right)
        totals["expected sum"] += sum(float(h) * log(h / g) for h, g in zip(p, r))
        shift = abs(p[1] - r[1]) / q
        totals["nonzero"] += shift != 0
        if shift > totals["max"]:
            totals["max"] = shift
            print("new max: q,w,p1,p6,shift", q, w, prob(1), prob(6), shift)
        after = [k for k in times if k in B and u <= times[k][0] < u + 10 * S]
        assert all(times[k][-1] < u for k in bs)
        if not after:
            totals["unlisted" if end - u >= 10 * S else "edge"] += 1
            continue
        target = after[0]
        assert times[target][-1] <= end
        assert all(times[k][0] != times[target][0] for k in after[1:])
        assert all(abs(t - v) > 2000 for t in times[target] for v, l in events if l != target)
        five = int(len(times[target]) == 5)
        early = times[target][0] < u + 2 * S
        totals["answers"] += 1
        totals["five"] += five
        totals["early"] += early
        base = prob(1 if early else 6)

        def ratio(s, base=base, five=five):
            mul = F(11, 9) ** s
            return mul**five / (1 + base * (mul - 1))

        totals["vs timing"] += log(ratio(x))
        totals["vs prior"] += log(ratio(x) / ratio(z))
        totals["slope"] += x * (five - base)
        if x != z:
            print("disagreement: cue row, target row, x,z,base,five", i, target, x, z, base, five)
    best = [0]
    greedy = []
    for t in switches:
        best.append(max(best[-1], 1 + best[bisect_right(switches, t - 10 * S)]))
        if not greedy or t - greedy[-1] >= 10 * S:
            greedy.append(t)
    assert best[-1] == len(greedy)
    totals["opposite candidates"] += len(switches)
    totals["maximum disjoint"] += best[-1]


def check_boundaries():
    row, follow = scorer["Row"], scorer["follow"]
    u = S
    b = row(1, True, (u, u + 50000, u + 100000))
    assert follow([b], u, u + 100000) == (0, False, 1)
    assert follow([b], u, u + 99999) == "truncated"
    assert follow([b, row(2, True, b.t)], u, 20 * S) == "tie"
    assert follow([b, row(2, False, (u + 2000,))], u, 20 * S) == "ambiguous"
    assert follow([row(1, True, (u - 1, u))], u, 20 * S) == "spanning"
    assert follow([row(1, True, (11 * S,))], u, 11 * S) == "unlisted"
    assert follow([], u, 11 * S - 1) == "edge"


if __name__ == "__main__":
    check_boundaries()
    assert sign([0, 3, 5]) == 1 and sign([0, 3, 6]) == -1
    groups = defaultdict(Counter)
    for name, rows, end in reader(Path(sys.argv[1])):
        recount(rows, end, groups[name[:5]])
    for day, c in groups.items():
        assert (
            c["any control differs"],
            c["latest differs"],
            c["opposite candidates"],
            c["maximum disjoint"],
            c["edge"],
            c["unlisted"],
            c["max"],
        ) == {
            "sw140": (1, 1, 3, 2, 4, 8, F(1, 28)),
            "sw143": (0, 0, 0, 0, 0, 1, F(3, 50)),
        }[day]
        print(day, dict(c))
        scores = [c[k] / c["answers"] for k in ("vs timing", "vs prior")]
        expected = c["expected sum"] / c["issues"]
        print("gains, expected", *scores, expected)
        reference = {
            "sw140": (24, 12, -0.01289526, -0.01116494, 0.00019217424),
            "sw143": (9, 8, -0.04719886, 0, 0.00066792074),
        }[day]
        for got, want in zip((c["issues"], c["answers"], *scores, expected), reference):
            assert isclose(got, want, abs_tol=5e-9)
