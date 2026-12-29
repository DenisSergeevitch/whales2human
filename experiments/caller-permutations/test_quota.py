"""T-4410. Small exhaustive tests of fixed type quota bounds."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
from random import Random
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance
import bounds
import components
import coupled
import direct
import gain
import joint_projection as jp
import sample as s
import shared


def test():
    rng = Random(4410)
    count = scored = tiny = 0
    for _ in range(24):
        # Repeated values, unequal quotas and a second, occasionally
        # unscored type. Assure a positive slope via a fixed stratum.
        rows = []
        groups = []
        for j in range(3):
            for kind in range(2):
                block = []
                for i in range(3 if not kind else rng.randint(1, 2)):
                    x = rng.randint(-7, 7)
                    y = rng.randint(-6, 6)
                    a = int(i != 0) if not kind else rng.randrange(3)
                    rows.append(s.Row(str(j), str(kind), a, x*10**10, y*10**10))
                    block.append(a)
                groups.append(sorted(set(permutations(block))))
            for t in (-15, 15):
                rows.append(s.Row(str(j), "anchor", 0, t*10**10, t*10**10))
                groups.append([(0,)])
        folds = {r.day for r in rows} | {None}
        projections = []
        for a, b in ((1, 0), (0, 1), (-1, 2)):
            projections.append((a, b, bounds.direction(rows, a, b, folds),
                                jp.direction(rows, a, b, folds)))
        coarse = bounds.all_slopes(rows, folds)
        joint = gain.joint(rows, folds)
        linked = coupled.all_slopes(rows, jp.direction)
        fine = components.slopes(rows)
        for d in folds:
            assert 0 < fine[d][0] <= fine[d][1]
            assert fine[d][0] >= linked[d][0] and fine[d][1] <= linked[d][1]
        lower = []
        for fun in (gain.lower, shared.lower, balance.lower):
            n, m, l = fun(rows, {d: fine[d] for d in folds if d is not None})
            lower.append((n, m, l))
        for assign in product(*groups):
            names = sum(assign, ())
            s.valid(rows, names, True)
            beta, daily, counts = s.score(rows, names)
            assert all(len(daily) == n and sum(counts.values()) == m and
                       v <= mean(daily.values()) for n, m, v in lower)
            for d in folds:
                fit, _ = direct.fit(rows, names, d)
                assert all(q[d][0] <= fit <= q[d][1] for q in (coarse, joint, linked, fine))
                if d is None:
                    assert fit == beta
                for a, b, v, w in projections:
                    cells = defaultdict(list)
                    for i, r in enumerate(rows):
                        if r.day != d:
                            cells[r.kind, names[i]].append(a*r.x+b*r.y)
                    ss = sum(sum(t*t for t in z)-F(sum(z)**2, len(z)) for z in cells.values())
                    assert v[d][0] <= ss <= v[d][1]
                    assert w[d][0] <= ss <= w[d][1]
                    tiny += 1
            count += 1
            scored += len(daily)
    print("Toy tables, assignments, scored folds, directional checks", 24, count, scored, tiny)


if __name__ == "__main__":
    test()
