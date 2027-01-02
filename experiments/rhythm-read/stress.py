"""Outer-pulse sensitivity after the floor comparison. Synthetic windows only."""
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import floor
import floor_check as other
from floor import t, steer

FACTORS = (.5, 1., 2.)


def setup():
    floor.TEST, floor.SHIFTS = 29127912, 29127913
    floor.expand()


def test(job):
    mode, i = job
    x = t.build(mode, i, floor.TEST)[:30].astype(float)
    bg, ends = x[:2]
    inner = slice(1000, 3700)
    # First and last pulses (including echoes) lie outside this interval.
    assert (bg[:, inner] == ends[:, inner]).all()
    assert (x[1:, :, :1000] == ends[:, :1000]).all()
    assert (x[1:, :, 3700:] == ends[:, 3700:]).all()
    rows = []
    for mult in FACTORS:
        a = x.copy()
        a[1:] += (mult-1)*(ends-bg)
        raw = a.astype('f')
        # Independent reconstruction by replacing the outer regions.
        b = x.astype('f')
        for s in [slice(0,1000), slice(3700,None)]:
            b[1:, :, s] = mult*ends[:, s] + (1-mult)*bg[:, s]
        assert np.array_equal(raw, b)
        assert np.array_equal(raw[0], bg)
        assert np.array_equal(raw[:, :, inner], x[:, :, inner])
        y = steer.beam(raw, steer.select(raw))
        v = np.zeros_like(raw, dtype=float)
        v[:, 0, :t.M] = 2*y
        gate, label, min_winner, max_winner = t.local(v).T
        r = np.sqrt(np.mean(y[:, :512]**2, axis=1))
        e = (t.corr(y[:, 613:858])+t.corr(y[:, 3813:4058])).max(1)
        scores = np.column_stack((gate,label,min_winner,max_winner,e/(4*t.P_NORM*r)))
        check = other.scores(b)
        assert np.isfinite(scores).all() and np.isfinite(check).all()
        assert np.max(np.abs(scores-check)) < 1.e-10
        rows.append(scores)
    return np.array(rows)


def summarize(data, cuts):
    g,h,l = cuts[3919,0], cuts[3799,3], cuts[799,3]
    print('gate H L', *(f"{v:.9f}" for v in (g,h,l)))
    mods = np.arange(4000)//1000
    hard = np.isin(mods, [1,2])
    subsets = {'all': mods>=0, 'difficult':hard, **{str(i):mods==i for i in range(4)}}
    print('factor control bg ends either | High Low Adaptive bg/ends/either labels')
    print('family subset n switches | High Low Adaptive each: both-correct',
          'first-only second-only neither wrong-pair mixed omitted')
    for factor, result in zip(FACTORS, data.transpose(1,0,2,3)):
        passed = result[...,0]>g
        valid = passed & (result[...,1]>=0)
        floors = [h, l, np.clip(result[...,4],l,h)]
        labels = [np.where(valid & (result[...,2]>q), result[...,1], -1)
                  for q in floors]
        assert np.all((labels[0]<0) | (labels[0]==labels[2]))
        assert np.all((labels[2]<0) | (labels[2]==labels[1]))
        def controls(a):
            return [*a[:,:2].sum(0), a[:,:2].any(1).sum()]
        print(factor, 'control', *controls(passed),
              *(v for z in labels for v in controls(z>=0)))
        for f,name in enumerate(t.FAMILY):
            ix = 2+f*2
            switch = passed[:,ix] != passed[:,ix+1]
            for key, keep in subsets.items():
                row = []
                hits, omissions = [], []
                for z in labels:
                    p = z[keep,ix:ix+2]
                    good = p == [ix-2,ix-1]
                    a,b = (p>=0).T
                    hits.append(good.all(1).sum())
                    wrong = ((p>=0) & ~good).any(1).sum()
                    mixed, missing = [(z[keep,k:k+6]>=0).sum() for k in (6+6*f,18+6*f)]
                    omissions.append(missing)
                    row.extend([hits[-1],sum(a & ~b),sum(~a & b),sum(~a & ~b),
                                wrong,mixed,missing])
                print(name, key, keep.sum(), switch[keep].sum(), *row)
                if key=='all':
                    removed = omissions[1]-omissions[2]
                elif key=='difficult':
                    gain, lost = hits[2]-hits[0], hits[1]-hits[2]
                    print('test',factor,name,'gain lost removed', gain,lost,removed,
                          gain>=20 and lost<=20 and removed>=240)
    print("All paired constructions and both readers agree on 360000 windows.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with Pool(2, initializer=setup) as pool:
        cal = floor.panel(pool, floor.CAL, 1000)
        jobs = [(m,i) for m in range(4) for i in range(1000)]
        test_data = np.array(pool.map(test,jobs,8))
    assert test_data.shape == (4000,3,30,5)
    summarize(test_data, np.sort(cal.max(axis=1),axis=0))
