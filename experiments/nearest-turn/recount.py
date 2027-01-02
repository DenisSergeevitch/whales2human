"""Independent linear-program check for the full fit. See plan for input names."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root / 'experiments/next-caller-form'), str(root / 'tools')]
import score

rows = score.clean([r for r in score.load(sys.argv[1]) if r['next']])
y = np.array([int(r['whale'] != r['next']['whale']) for r in rows])
pred, _ = score.forecast(score.table(rows, 'timing without R'), y, np.array([r['day'] for r in rows]))
sums = np.zeros(6)
parts = defaultdict(list)
for i, r in enumerate(rows):
    parts[r['own']].append(i)
for ids in parts.values():
    alive = [i for i in ids if rows[i]['next']['t'] > rows[i]['d'] + rows[i]['t']]
    yes = [i for i in alive if y[i]]
    no = [i for i in alive if not y[i]]
    k = min(len(yes), len(no))
    if not k:
        continue
    edges = [(i, j) for i in yes for j in no]
    inc = [[int(u in pair) for pair in edges] for u in alive]
    gap = np.array([abs(round(rows[i]['t']*1e6)-round(rows[j]['t']*1e6)) for i,j in edges])
    gain = np.array([.5 + .5*np.sign(pred[i]-pred[j]) for i,j in edges])
    one = np.ones(len(edges))
    def solve(c, constraints, totals):
        p = linprog(c, A_ub=inc, b_ub=np.ones(len(alive)), A_eq=constraints, b_eq=totals)
        assert p.success and np.allclose(p.x, np.rint(p.x), atol=1e-6)
        return float(c @ np.rint(p.x))
    distance = solve(gap, [one], [k])
    lo = solve(gain, [one, gap], [k, distance])
    hi = -solve(-gain, [one, gap], [k, distance])
    sums += k, distance, lo, hi, gain.sum()/len(ids), len(edges)/len(ids)
print('pairs, microseconds, low, high', *sums[:4].astype(int))
print('pre-screen weights', round(sums[4]/sums[5], 7))
