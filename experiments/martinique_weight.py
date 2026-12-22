"""Exploratory one-dimensional hindsight optimum using exact spreadsheet times."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys
import numpy as np
from .martinique_check import workbook, recount


def optimize(rows,label):
    days = Counter(d for d,*_ in rows)
    slope, loss = Fraction(), Fraction()
    steps = Counter()
    for day, y, x, c in rows:
        delta, err = x*c, x-y
        w = Fraction(1,1000*len(days)*days[day])
        loss += w*abs(err)
        slope += w*(delta if err>0 else -delta if err<0 else abs(delta))
        if delta and 0 < -err/delta < 1:
            steps[-err/delta] += 2*w*abs(delta)
    left, start, initial = 0, slope, loss
    for right in sorted(set(steps)|{1}):
        if slope>=0:
            break
        loss += slope*(right-left)
        slope += steps[right]
        left = right
    print(label,'derivative weight error best saving',*np.round(
        list(map(float,[start,left,initial,loss,initial-loss])),7))


if __name__ == '__main__':
    data, times = workbook(Path(sys.argv[1])/'peerj-13-19614-s011.xlsx')
    for late in (False,True):
        for k in (6,7):
            cases = [(data[q[1]][0], q[9], q[k], change)
                     for _,q,change in recount(data,times,late) if q[5]=='scored']
            print('april' if late else 'early','median' if k==6 else 'last')
            optimize(cases,'all')
            for d in sorted({r[0] for r in cases}):
                optimize([r for r in cases if r[0]==d],d)
