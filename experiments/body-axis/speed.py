"""Simultaneous receiver triangle bounds and offset-change diagnostics."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import sys
import numpy as np

axis = runpy.run_path(str(Path(__file__).with_name('axis.py')))
m = axis['M']
C, V, L = 1500, 5, 5
LO, HI = F(L,C+V), F(L,C-V)
EA, EB = F(1,2000), m['Q']/2000


def allowance(g, sign):
    # Convex in the three scalar uncertainties, hence bounded at corners.
    return max(sign*(C*(tau+db-da)-L) + V*(abs(g+db)+abs(tau-da))
               for da, db, tau in product((-EA, EA), (-EB, EB), (LO, HI)))


def main(root):
    sample, positives = m['selected'](root)
    _, target, h, p, labels = axis['load'](root)
    marks = [(a[0]/1000, (m['B']+m['Q']*b[0]-a[0])/1000)
             for a,b in sample.marks if a[1] in positives]
    assert len(marks) == 70 and len(set(labels)) == 16
    assert np.allclose(target, [float(L+C*g) for a,g in marks], rtol=0, atol=1e-7)
    upper = [allowance(g,1) for a,g in marks]
    lower = [allowance(g,-1) for a,g in marks]
    coarse = [C*(EA+EB)+2*V*HI+V*(EA+EB+abs(g)) for a,g in marks]
    assert all(max(u,l)<=w for u,l,w in zip(upper,lower,coarse))
    print('positive negative coarse maxima (m)', *(f'{float(max(q)):.9f}' for q in (upper,lower,coarse)))
    print('within 1.65 m', sum(max(u,l)<=F(33,20) for u,l in zip(upper,lower)))
    order = sorted(range(len(marks)), key=lambda i: marks[i][0])
    offset = L*np.column_stack((np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)))
    for scope in ('all','within','between'):
        pairs = [(i,j) for i,j in zip(order, order[1:])
                 if scope=='all' or (labels[i]==labels[j])==(scope=='within')]
        if scope=='within':
            assert len(pairs) == len(marks)-len(positives)
        limits = []
        for i,j in pairs:
            gap = marks[j][0]-marks[i][0]
            assert gap > 2*EA+HI-LO
            seconds = float(gap+2*EA+HI-LO)
            change = np.linalg.norm(offset[i]-offset[j])
            limits.append(change/seconds)
        print(scope, 'pairs, max offset lower bound, source lower bound (m/s), violations at 5 and 10:',
              len(pairs), f'{max(limits):.9f}', f'{max(0.,max(limits)-V):.9f}',
              *(sum(x>V+v+1e-9 for x in limits) for v in (5,10)))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
