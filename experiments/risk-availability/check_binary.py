"""Independent combinatorial check of the joint binary bounds.
Uses already cross-checked input rows, not the main optimizer.
Checks every open interval of line ordering and optimizes quadratics by
three directly observed loss values. Tested on this experiment's splits.
"""

import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from samples import groups, prepare


def can_finish(fixed, limits):
    lo = hi = 0
    for v, (least, most) in zip(fixed, limits, strict=True):
        lo = max(least, lo + (v == 1))
        hi = min(most, hi + (v != 0))  # None may be either flag.
        if lo > hi:
            return False
    return True


def quadratic(rows, flags):
    count = Counter(r.day for r in rows)
    costs = defaultdict(lambda: [Q(0), Q(0), Q(0)])
    for r, z in zip(rows, flags, strict=True):
        n = r.n1 if z else 15 - r.n1
        hits = r.hits1 if z else int(15 * r.p) - r.hits1
        rate = Q(hits, n) if n else r.p
        for j, t in enumerate((0, Q(1, 2), 1)):
            costs[z, n][j] += ((1 - t) * r.p + t * rate - r.y) ** 2 / count[r.day] / len(count)
    score = Q(0)
    for zero, half, one in costs.values():
        coef = 2 * (zero + one - 2 * half)
        if coef:
            v = min(1, max(0, (zero - one + coef) / (2 * coef)))
            score += v * (zero - one + coef - coef * v)
        else:
            assert zero == half == one
    return score


def direct(rows, lead):
    special = [i for i, r in enumerate(rows) if r.n1 != 7]
    assert len(special) <= 1
    pieces = groups(rows)
    events = {Q(-7, 8), Q(1)}
    plans = []
    for bs in pieces:
        types = {rows[i].z for i in bs}
        lines = {}
        bounds = []
        for j, i in enumerate(bs, 1):
            r = rows[i]
            if r.n1 == 7:
                d = Q(r.hits1, 7) - r.p
                lines[i] = (2 * d * (r.y - r.p), d * d)
            ready = [rows[k].z for k in bs if lead is None or rows[k].q.now <= r.q.now + lead]
            bounds.append((j - ready.count(0), ready.count(1)))
        cuts = {Q(-7, 8), Q(1)}
        if len(types) > 1:
            for (a, b), (c, d) in combinations(lines.values(), 2):
                if b != d:
                    t = (a - c) / (b - d)
                    if Q(-7, 8) < t < 1:
                        cuts.add(t)
        events.update(cuts)
        plans.append((bs, lines, bounds, sorted(cuts)))
    found = set()
    for option in product((0, 1), repeat=len(special)):
        force = dict(zip(special, option, strict=True))
        feasible = True
        cache = {}
        for bs, lines, limits, cuts in plans:
            begin = [force.get(i) for i in bs]
            if not can_finish(begin, limits):
                feasible = False
                break
            local = []
            for left, right in zip(cuts[:-1], cuts[1:], strict=True):
                middle = (left + right) / 2
                word = begin.copy()
                order = sorted(
                    (j for j, i in enumerate(bs) if i in lines),
                    key=lambda j: lines[bs[j]][0] - middle * lines[bs[j]][1],
                    reverse=True,
                )
                for j in order:
                    word[j] = 1
                    if not can_finish(word, limits):
                        word[j] = 0
                assert can_finish(word, limits)
                local.append(word)
            cache[bs[0]] = local
        if not feasible:
            continue
        knots = sorted(events)
        for left, right in zip(knots[:-1], knots[1:], strict=True):
            v = (left + right) / 2
            pattern = [0] * len(rows)
            for bs, _, _, cuts in plans:
                local = cache[bs[0]][bisect_right(cuts, v) - 1]
                for j, i in enumerate(bs):
                    pattern[i] = local[j]
            found.add(tuple(pattern))
    return max(quadratic(rows, z) for z in found), len(events) - 1, len(found)


if __name__ == "__main__":
    if not (__debug__ and sys.flags.isolated):
        raise SystemExit("Use python -IB")
    results = json.loads(Path(sys.argv[2]).read_text())
    for label, rs in zip(
        ("early", "later", "alternate"), prepare(Path(sys.argv[1]))[:3], strict=True
    ):
        r = results["binary"][label]["weighted"]
        checks = [(None, r["exact"])]
        if r["now"]["us"] is not None:
            c = r["now"]
            checks.extend(
                [
                    (c["us"] - 1, c["upper_previous"]["fraction"]),
                    (c["us"], c["witness"]["fraction"]),
                ]
            )
        for h, wanted in checks:
            v, n, k = direct(rs, h)
            assert v == Q(wanted), (label, h, v, wanted)
            print(label, "lead", h, "intervals", n, "words", k, "optimum", float(v), flush=True)
    print("PASS: binary upper envelopes and both sides of each crossing")
