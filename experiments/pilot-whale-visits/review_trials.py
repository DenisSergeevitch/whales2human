#!/usr/bin/env python3
"""Reviewer's made-up visits for T-2752. Uses the author's own fake visits and rule (arrivals.py beside it), with milder reactions than the plan tried.
  python3 -I review_trials.py VISITORS_ZIP SPERM_ZIP [ARRIVALS_PY]"""
import importlib.util, os, sys
import numpy as np
path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrivals.py')
spec = importlib.util.spec_from_file_location('arrivals', path); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A); P = 'pilot whales'

def plant(E, rng, size, first, last, part):
    """in a share `size` of visits, from bin `first` to bin `last` after the last visitor bin, a share `part` of the bins with clicks falls silent"""
    q = E['MC']; c = q['c']
    for k, m in zip(*q['vis']):
        if rng.random() < size:
            i = np.arange(m + 1 + first, min(m + 1 + last, len(c))); i = i[rng.random(len(i)) < part]; c[i] = c[i] * 0

def main():
    D = {'MC': A.load(sys.argv[1], sys.argv[2])['MC']}; rng = np.random.default_rng(27520)
    for name, size, first, last, part, n in (('nothing', 0, 0, 1, 0, 600),
        ('25% of visits: silent only from 46 min after the last click', .25, 9, 27, 1, 300),
        ('25% of visits: silent for the first hour only', .25, 0, 12, 1, 300),
        ('25% of visits: half of the pieces fall silent for the two hours', .25, 0, 27, .5, 300)):
        R = []
        for _ in range(n):
            E = A.fake(D, P, rng); plant(E, rng, size, first, last, part); R.append(A.verdict(A.table(E, P)[0], rng, 400))
        w = [r[0] for r in R]; x = np.array([r[1] for r in R]); hi = np.array([r[3] for r in R])
        print(f'{name}: ' + ', '.join(f'{k} {w.count(k) / n:.2f}' for k in ('fewer', 'more', 'no', 'undecided')) + f'; missing {x.mean():+.3f}, sd {x.std():.3f}; at or below the real +0.124 in {np.mean(x <= .1236):.2f}', flush=True)

if __name__ == '__main__': main()
