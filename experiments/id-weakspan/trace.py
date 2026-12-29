"""Audit support on the isolated references, never as a deployable selector."""
from pathlib import Path
import runpy
import sys

import duckdb
import numpy as np

here = Path(__file__).resolve().parent
capacity = runpy.run_path(str(here/'score.py'))['capacity']
sys.path[:0] = [str(here.parent/'weaker-arrivals'), str(here.parent/'adeon')]
import held
import lander
import score as s


def replay(tables, audio):
    test = held.held(tables, audio)
    meta = {r['recorder']:r for r in s.rows(here.parent/'whale-minutes/recorders.csv')}
    with duckdb.connect(config={'threads':1}) as db:
        for i in range(0, len(test), 2):
            pair = test[i:i+2]
            cal = s.calibration(lander, meta[pair[0]['station']])
            x, y = [s.read(row, audio) for row in pair]
            (a,f,_), (b,g,_) = [s.hear(lander, wave, cal) for wave in (x,y)]
            scale = np.sqrt(f/g)
            mix = ((x.astype(float)+scale*y.astype(float))/(1+scale)).astype('f4')
            strong = s.hear(lander, mix, cal)[0]
            pool = s.candidates(strong, s.hear(lander, mix, cal, True)[0])
            ok = s.separate(strong, pool)
            recent = ok & s.recent(strong, pool)
            level = s.loudest(np.where(ok, pool.level, -np.inf), recent.sum())
            for j, (own, other) in enumerate(((a,b),(b,a))):
                ref, idx = s.anchors(db, tables, pair[j], own)
                for method, mask in [('recent',recent),('level',level)]:
                    yield i//2+1, 'AB'[j], method, strong, pool.take(mask), own, other, ref, idx


def run(tables, audio):
    print('pair side method missing_indices additions own dual base_pack rule restored spoiled pack lost')
    passed = True
    for i, side, method, strong, extra, own, other, ref, idx in replay(tables, audio):
        base = s.sets(ref, idx, strong)[1]
        a, b = s.matches(extra, own), s.matches(extra, other)
        all_peaks = np.ones(len(a), bool)
        full = s.sets(ref, idx, s.add(strong, extra, all_peaks))[1]
        missing = np.unique(idx[full & ~base])
        missing = missing[~s.matches(ref, strong)[missing]]
        used = set()
        for k in missing:
            hits = np.flatnonzero((abs(extra.t-ref.t[k]) <= 16) &
                                  ((extra.u*ref.u[k]).sum(axis=1) >= s.ANGLE))
            assert len(hits) == 1
            used.add(int(hits[0]))
        counts = len(missing), len(used), sum(int(a[k]) for k in used), sum(int(a[k] and b[k]) for k in used)
        for label, keep in [('full',all_peaks),('either',a|b),('own',a),('exclusive',a & ~b)]:
            clean = s.sets(ref, idx, s.add(strong, extra, keep))[1]
            lost = (full & ~base & ~clean).sum()
            packed = capacity(idx[clean,0])
            if label == 'exclusive':
                passed &= not lost and packed >= capacity(idx[full,0])
            print(i, side, method, *counts, capacity(idx[base,0]), label,
                  (clean & ~base).sum(), (base & ~clean).sum(), packed, lost)
    print('pass', passed)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
