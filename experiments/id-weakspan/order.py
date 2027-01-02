"""Recompute gains in both orders and evaluate against original references."""
from pathlib import Path
import runpy
import sys

import duckdb
import numpy as np

trace = runpy.run_path(str(Path(__file__).with_name('trace.py')))
s, lander, capacity = (trace[k] for k in ('s', 'lander', 'capacity'))


def mix(x, y, f, g):
    scale = np.sqrt(f/g)
    return ((x.astype(float)+scale*y.astype(float))/(1+scale)).astype('f4')


def detect(wave, cal):
    strong = s.hear(lander, wave, cal)[0]
    pool = s.candidates(strong, s.hear(lander, wave, cal, True)[0])
    ok = s.separate(strong, pool)
    recent = ok & s.recent(strong, pool)
    level = s.loudest(np.where(ok, pool.level, -np.inf), recent.sum())
    return strong, pool, recent, level


def evaluate(ref, idx, result, k):
    strong, pool, *masks = result
    base = s.sets(ref, idx, strong)[1]
    full = s.sets(ref, idx, s.add(strong, pool, masks[k]))[1]
    stats = ((full & ~base).sum(), (base & ~full).sum(),
             capacity(idx[base, 0]), capacity(idx[full, 0]))
    return base, full, stats


def main(tables, audio):
    test = trace['held'].held(tables, audio)
    meta = {r['recorder']: r for r in s.rows(trace['here'].parent/'whale-minutes/recorders.csv')}
    print('pair samples bits_different max_abs changed_times_default recent level')
    print('pair side method changed_base changed_full AB_restored spoiled base_pack full_pack BA_restored spoiled base_pack full_pack')
    with duckdb.connect(config={'threads': 1}) as db:
        for i in range(0, len(test), 2):
            pair = test[i:i+2]
            cal = s.calibration(lander, meta[pair[0]['station']])
            x, y = [s.read(row, audio) for row in pair]
            (a, f, _), (b, g, _) = [s.hear(lander, wave, cal) for wave in (x, y)]
            ab, ba = mix(x, y, f, g), mix(y, x, g, f)
            results = [detect(w, cal) for w in (ab, ba)]
            times = [(strong.t, pool.t[r], pool.t[l]) for strong, pool, r, l in results]
            print(i//2+1, ab.size, np.count_nonzero(ab.view('u4') != ba.view('u4')),
                  float(np.max(np.abs(ab.astype(float)-ba))),
                  *(int(not np.array_equal(u, v)) for u, v in zip(*times)))
            for side, row, own in zip('AB', pair, (a, b)):
                ref, idx = s.anchors(db, tables, row, own)
                for k, method in enumerate(('recent', 'level')):
                    u, v = [evaluate(ref, idx, result, k) for result in results]
                    print(i//2+1, side, method, (u[0] != v[0]).sum(),
                          (u[1] != v[1]).sum(), *u[2], *v[2])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
