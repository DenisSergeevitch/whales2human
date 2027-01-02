"""Compare ordinary-click gaps with raw marks on the same clocks."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import score
import numpy as np
from marks import T


def intervals(pool, row):
    pair = pool[row.day][1]
    return ((pair[1-row.direction], row.t-3_950_000),
            (pair[row.direction], row.t-3_250_000))


def raw_occupancy(v, start):
    inside = v.raw[(v.raw>start) & (v.raw <= start+3*T)]
    fast = np.diff(inside) <= T//4
    return bool(len(inside)), len(inside) >= 3, bool(np.any(fast[:-1] & fast[1:]))


def run(args):
    pool = score.build(args)
    sample = score.sample(pool)[0]
    y, g, c, p = score.predict(sample)
    print('joint/other n, returns, expected')
    for label, days in [('other dates', [i for i in range(1,9) if i != 7]),
                        ('2019 both', [7]), ('2019 first as B',[7]), ('2019 second as B',[7])]:
        sel = np.array([a.day in days and
                        (label[-4:] != 'as B' or a.direction == int('second' in label))
                        for a in sample])
        print(label)
        for flag in (1,0):
            mask = sel & (c == flag)
            print(' ',flag, mask.sum(), sum(y[mask]), f'{sum(p[mask]):.4f}')
        raw = np.array([[raw_occupancy(*pair) for pair in intervals(pool,v)]
                        for i,v in enumerate(sample) if sel[i] and c[i]], dtype=bool)
        if not len(raw):
            continue
        print('  raw, three marks, fast triple',
              'A',*raw[:,0].sum(0),'B',*raw[:,1].sum(0),
              'either',*raw.any(1).sum(0))
        combined = 2*raw[:,0,0]+raw[:,1,0]
        print('  neither / B / A / both   n, returns',
              *[f'{(combined==k).sum()},{y[sel & c][combined==k].sum()}' for k in range(4)])
    for size in (2_300_000,1_600_000):
        joint = [r for r in sample if r.exposure]
        results = []
        for r in joint:
            row = []
            for v,_ in intervals(pool,r):
                u = r.t-3_250_000
                x = v.raw[(v.raw>u) & (v.raw <= u+size)]
                close = np.diff(x) <= T//4
                row.append([len(x)>0,len(x)>=3,bool(np.any(close[:-1] & close[1:]))])
            results.append(row)
        raw = np.array(results)
        print('common interval', size/T, 'A',*raw[:,0].sum(0),'B',*raw[:,1].sum(0),
              'either',*raw.any(1).sum(0))
        combined = 2*raw[:,0,0]+raw[:,1,0]
        print('  neither / B / A / both   n, returns',
              *[f'{(combined==k).sum()},{y[c][combined==k].sum()}' for k in range(4)])


if __name__ == '__main__':
    run(score.parse())
