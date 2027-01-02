"""Audit of #5595. python3 -I experiments/nearest-turn/analysis.py DATA"""
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from itertools import permutations

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/next-caller-form"
PINS = {
    PARENT / "score.py": "6321424420c447f8fa69c78ff8f0596427eb801084b84efd416a69d26810caf7",
    ROOT / "tools/coda_pairs.py": "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b",
    ROOT / "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
for file, digest in PINS.items():
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError("Different parent input: " + file.name)
sys.path[:0] = [str(PARENT), str(ROOT / "tools")]
import score as parent


def ordered(A, B):
    """For distances on a line an uncrossing cannot increase cost."""
    if len(A) > len(B):
        A, B = B, A
    best = [0] * (len(B) + 1)
    for x in sorted(A):
        new = [10**22]
        for j, y in enumerate(sorted(B)):
            new.append(min(new[-1], best[j] + abs(int(x) - int(y))))
        best = new
    return best[-1]


def solve(A, B):
    # Columns in A, B are microseconds, decision score and line.
    a, b = np.array(A), np.array(B)
    n = min(len(a), len(b))
    cost = abs(a[:, None, 0] - b[None, :, 0]).astype(np.int64)
    credit = 1 + np.sign(a[:, None, 1] - b[None, :, 1]).astype(np.int64)
    optimum = ordered(a[:, 0], b[:, 0])
    assert int(cost.max()) * n * (2*n+1) + 2*n < 2**52
    values, pairs = [], []
    for sign in (1, -1):
        i, j = linear_sum_assignment(cost * (2*n+1) + sign * credit)
        assert cost[i,j].sum() == optimum
        values.append(int(credit[i,j].sum()))
        pairs.append([(A[u][2], B[v][2], int(credit[u,v])) for u,v in zip(i,j)])
    if max(len(a), len(b)) <= 7:
        if len(A) > len(B):
            cost, credit = cost.T, credit.T
        v = []
        for choice in permutations(range(cost.shape[1]), n):
            idx = range(n), choice
            if cost[idx].sum() == optimum:
                v.append(credit[idx].sum())
        assert [min(v),max(v)] == values
    return optimum, values, pairs, credit.mean()/2, cost.mean()


def check():
    a = [(0, 1, 1), (1, 3, 2)]
    assert solve(a, [(2, 0, 3), (3, 2, 4)])[1] == [2, 4]
    assert solve(a, [(0, 0, 3), (1, 2, 4)])[1] == [4, 4]
    assert solve(a, [(1, 3, 3)])[1] == [1, 1]


def tally(rows, y, scores, clean, strict=False, show=False):
    cells = defaultdict(lambda: ([], []))
    for r, change, s in zip(rows, y, scores):
        t = r["next"]
        if t["t"] <= r["t"] + r["d"]:
            continue
        if strict and (t["line"] not in clean or t["bout"] != r["bout"]):
            continue
        cells[r["day"], r["own"]][1-change].append((round(r["t"]*1e6), s, r["line"]))
    days = defaultdict(lambda: np.zeros(13))
    examples = {}
    for (d, _), (A, B) in cells.items():
        a, b = len(A), len(B)
        v = days[d]
        v[:2] += a+b, 1
        if min(a, b) == 0:
            continue
        us, (lo, hi), pairs, auc, gap = solve(A, B)
        n, w = min(a, b), a*b/(a+b)
        v[2:] += (1, a*b, w, w*auc, n, lo/2, hi/2, n*auc,
                  us/1e6, n*gap/1e6, int(lo != hi))
        if show:
            for i,j,c in pairs[0]:
                examples.setdefault(c,(i,j))
            if lo != hi and 'tie' not in examples:
                edges = sorted(set(pairs[0]) ^ set(pairs[1]))
                examples['tie'] = edges[:6]
    if show:
        print('Examples: 0/1/2 half-points, change and repeat lines. Tie: first differing edges with half-points.')
        print(examples)
        for d, v in sorted(days.items()):
            report(d, v)
    return sum(days.values())


def report(label, v):
    rows,cells,used,pairs,w,area,n,lo,hi,ref,us,random,amb = v
    print(f'{label:18} {rows:4.0f} {cells:3.0f} {used:3.0f} {pairs:4.0f}', end=' ')
    if n:
        print(f'{area/w:.6f} {n:3.0f} {lo:5.1f} {hi:5.1f} {lo/n:.6f} {hi/n:.6f} '
              f'{ref/n:.6f} {us/n:7.2f} {random/n:7.2f} {amb:3.0f}')
    else:
        print('no comparisons')


def main(folder):
    check()
    raw = parent.load(folder)
    ok = parent.clean(raw)
    clean = {r["line"] for r in ok}
    indices = [r for r in ok if r["next"]]
    print('raw, with successor, clean with successor', len(raw),
          sum(r['next'] is not None for r in raw), len(indices))
    for drop in [None] + sorted({r["day"] for r in indices}):
        rows = [r for r in indices if r["day"] != drop]
        y = np.array([r["next"]["whale"] != r["whale"] for r in rows],int)
        x = parent.table(rows, "timing without R")
        s, _ = parent.forecast(x, y, np.array([r["day"] for r in rows]))
        assert np.isfinite(s).all()
        if drop is None:
            ref = parent.within_auc(rows, y, s)['mean']
            print(f'strict within AUC {ref:.8f}')
            assert abs(ref-.53724) < .0001
            print('panel              rows groups mixed pairs parent matched low high minAUC maxAUC '
                  'randomAUC minLag_s randomLag_s variableGroups')
            v = tally(rows, y, s, clean, show=True)
            report("all", v)
            assert v[3] == 4228
            report("both clean", tally(rows, y, s, clean, strict=True))
        else:
            report("refit -"+drop, tally(rows, y, s, clean))


if __name__ == '__main__':
    main(sys.argv[1])
