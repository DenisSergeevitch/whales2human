"""Spacing bounds at nominal A times, using exact rational seconds and metres."""
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
import sys


def inputs(root):
    m = run_path(str(Path(__file__).with_name('axis.py')))['M']
    sample, positives = m['selected'](root)
    e = (1+m['Q'])/2000
    direct, caps = [], {}
    for (a,key,_),(b,_,_) in sample.marks:
        t = a/1000
        g = (m['B'] + m['Q']*b - a)/1000
        direct.append((t,1495*(abs(g)-e)-F('.005'),key == sample.key_edges[0]))
        if key in positives:
            h = g+e
            caps[t] = 10+1500*g+F('1.65')
            assert caps[t] >= F(15000,1495)+1500*h+5*abs(h)+F('.005') > 0
    assert len(caps)==70
    return direct,caps


def bounds(direct,caps):
    speed = {t:max(0,max(low-10*abs(t-u) for u,low,_ in direct)) for t in caps}
    both = speed.copy()
    for u,low,_ in direct:
        if low <= 0:
            continue
        for t in caps:
            if u == t:
                continue
            s = abs(t-u)
            for v,cap in caps.items():
                if not (t < u < v or v < u < t):
                    continue
                d = abs(v-u)
                slack = low-2*s*d
                if slack <= 0:
                    continue
                both[t] = max(both[t], slack + (slack-cap)*s/d)
    return speed,both


if __name__ == '__main__':
    direct,caps = inputs(Path(sys.argv[1]))
    baseline = bounds(direct,caps)
    reduced = [x for x in direct if not x[2]]
    print('pairs rule above4 above8.28 max_m above_cap improved_over_speed weaker_after_removal')
    for records,results in [(direct,baseline),(reduced,bounds(reduced,caps))]:
        for label,table,ref in zip(('speed','both'),results,baseline):
            print(len(records),label,sum(x>4 for x in table.values()),
                  sum(x>F('8.28') for x in table.values()),f'{float(max(table.values())):.9f}',
                  sum(table[t]>caps[t] for t in caps),sum(table[t]>results[0][t] for t in caps),
                  sum(table[t]<ref[t] for t in caps))
