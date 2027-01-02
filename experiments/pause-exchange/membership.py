"""T-4315. Recompute the movable set at every eligible W/O order, then condition on it."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise, permutations
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import MS, Roster
from exchange import sequences, positions, convolve
from role_order import order, hist, selftest


def moving(schedules):
    return {i for i, times in enumerate(zip(*schedules)) if len(set(times)) > 1}


def alternatives(schedules, observed, others):
    groups = defaultdict(list)
    for proposal in schedules:
        groups[order(proposal, others)[0]].append(proposal)
    b = moving(groups[order(observed, others)[0]])
    kept = [rows for rows in groups.values() if moving(rows) == b]
    allowed = [x for group in kept for x in group]
    allowed.sort(key=lambda row: row != observed)
    assert allowed[0] == observed and b <= moving(allowed) <= moving(schedules)
    return b, allowed, len(kept)


def examine(cluster, ws):
    obs = tuple(w.t for w in ws)
    other = sorted(o.t for o in cluster.o)
    pauses = tuple(y.t-x.end for x, y in pairwise(ws))
    candidates = []
    for assignment in sorted(set(permutations(pauses))):
        moved = positions(ws, assignment)
        if all(cluster.screen.signature(w, t) == cluster.screen.observed[w.line]
               for w, t in zip(ws, moved)):
            candidates.append(moved)
    a = moving(candidates)
    b, allowed, orders = alternatives(candidates, obs, other)
    groups = {'rest': a-b, 'B': b, 'A': a}
    info = (len(candidates), len(allowed), int(orders > 1), len(moving(allowed)-b))
    outcome = {}
    for key, chosen in groups.items():
        rows = []
        for times in allowed:
            gaps = [abs(times[i]-o) for i in chosen for o in other]
            rows.append((0, sum(g < 150*MS for g in gaps), sum(g < 300*MS for g in gaps)))
        outcome[key] = len(chosen), rows
    return info, outcome


def report(results, days):
    data = [item for day in days for item in results[day]]
    offered, allowed, varied, mobile = zip(*(info for info, scores in data))
    chance = F(prod(allowed), prod(offered))
    print('orders offered and kept', sum(offered), sum(allowed),
          'batches with multiple merged orders', sum(varied), 'movable outside B', sum(mobile))
    print('membership probability before fixing T', f'{float(chance):.6g}')
    for group in ('rest', 'B', 'A'):
        tests = [scores[group] for _, scores in data]
        m = sum(size for size, _ in tests)
        n, t = [sum(rows[0][i] for size, rows in tests) for i in (1, 2)]
        print(group, 'W N T', m, n, t)
        for cond in ('', 'T'):
            parts = [hist([outcome[group][1] for _, outcome in results[d]], cond, 1) for d in days]
            h = convolve(parts)
            if not cond:
                assert h.total() == prod(allowed)
            assert h[n]
            avg = F(sum(k*c for k, c in h.items()), h.total())
            p = F(sum(c for k, c in h.items() if k >= n), h.total())
            print(' ', cond or 'free', 'variable dates', sum(len(g)>1 for g in parts),
                  'range', min(h), max(h), 'mean', f'{float(avg):.6f}',
                  'excess', f'{float(n-avg):.6f}', 'upper', f'{float(p):.9f}')


def main(source, calendar):
    if not __debug__:
        raise RuntimeError('Run without -O.')
    selftest()
    # Three merged orders. Two preserve the same set of movable W.
    schedules = [(0, x, y, 10) for x, y in ((1, 5), (1, 6), (4, 5), (4, 6), (1, 9))]
    chosen, kept, num = alternatives(schedules, schedules[0], [3, 8])
    assert chosen == {2} and set(kept) == set(schedules[:4]) and num == 2
    roster = Roster(source, calendar)
    data = defaultdict(list)
    for c in roster.kept:
        for run in sequences(c.w, set()):
            for j in range(0, len(run)-1, 4):
                data[c.day].append(examine(c, run[j:j+5]))
    print('All dates')
    report(data, roster.days)
    print('Without the largest date')
    report(data, [d for d in roster.days if d != roster.largest])


if __name__ == '__main__':
    main(*sys.argv[1:])
