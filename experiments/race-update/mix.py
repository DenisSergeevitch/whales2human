"""Dilute the published witness with independent ranks on the original table."""
from fractions import Fraction
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Panel, setup, load
from bounds import mass, REPORT


def check(panel, grids, evaluate):
    weight, pi = panel.law
    inverse = [np.argsort(p) for p in pi] + [None]
    tol = Fraction(1, 10**6)
    for cue in (1, 0):
        group = []
        lower = count = 0
        for k in panel.cases.values():
            if k.cue != cue or k.y is None:
                continue
            count += k.y
            pair = grids[k.line]
            lower += min(mass(g)[3] for g in pair)
            t, rates = pair[1]
            h = np.vstack((np.zeros(2), np.cumsum(np.diff(t)[:, None]*rates.T, axis=0)))
            group.append((t, rates.T, h))
        n = len(group)
        vals = evaluate(group, 2048, inverse, 10)
        assert abs(vals-evaluate(group, 2048, inverse, 6)).max() < 1e-9
        p = Fraction(count, n)
        f = float(p)
        base = vals[:-1] @ weight
        independent = vals[-1]
        q = Fraction(lower, REPORT*n)
        assert abs(f-base) < float(tol) and independent > q > p+tol
        largest = (f+float(tol)-base)/(independent-base)
        # Even allowing the starting fit to lie anywhere within tolerance.
        bound = 2*tol/(q-p+tol)
        assert largest < bound
        print('joined' if cue else 'plain', count, n)
        print('witness %.12f independent %.12f' % (base, independent))
        print('largest independent weight from quadrature %.12g' % largest)
        print('upper using quarter lower bound', bound, '<= %.9f' %
              (-(-(bound*10**9)//1)/10**9))


if __name__ == "__main__":
    args = setup()
    with TemporaryDirectory() as tmp:
        panel = Panel(args, Path(tmp), 'original')
        check(panel, panel.clocks(), load(args.ranks/'witness.py').evaluate)
