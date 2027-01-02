"""Reconstruct the held mixtures and classify support after selection."""
from pathlib import Path
import sys

import duckdb
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'weaker-arrivals'), str(root/'adeon')]
import held
import lander
import score


def select(pair, audio, cal):
    a, b = [score.read(r, audio) for r in pair]
    left, x, _ = score.hear(lander, a, cal)
    right, y, _ = score.hear(lander, b, cal)
    g = np.sqrt(x/y)
    mix = ((a.astype(float) + g*b.astype(float))/(1+g)).astype('f4')
    strong = score.hear(lander, mix, cal)[0]
    weak = score.hear(lander, mix, cal, True)[0]
    pool = score.candidates(strong, weak)
    allowed = score.separate(strong, pool)
    recent = allowed & score.recent(strong, pool)
    loud = score.loudest(np.where(allowed, pool.level, -np.inf), recent.sum())
    return (left, right), dict(recent_past=pool.take(recent), loud_past=pool.take(loud))


def support(peaks, refs):
    a, b = [score.matches(peaks, ref) for ref in refs]
    counts = [(a & ~b).sum(), (b & ~a).sum(), (a & b).sum(), (~a & ~b).sum()]
    return np.stack([a, b]), counts


def main(tables, audio):
    test = held.held(tables, audio)
    meta = {r['recorder']: r for r in score.rows(root/'whale-minutes/recorders.csv')}
    published = score.rows(root/'weaker-arrivals/held-results.csv')
    totals = {}
    print('pair method n solo_A B both neither tracked_A B both neither solo_without_anchor')
    with duckdb.connect(config={'threads': 1}) as db:
        for i, record in enumerate(published):
            pair = test[2*i:2*i+2]
            assert all(r['pair'] == record['id'] for r in pair)
            cal = score.calibration(lander, meta[pair[0]['station']])
            isolated, methods = select(pair, audio, cal)
            anchors = [score.anchors(db, tables, r, s)[0] for r, s in zip(pair, isolated)]
            for method, peaks in methods.items():
                solo, all_counts = support(peaks, isolated)
                tracked, track_counts = support(peaks, anchors)
                assert len(peaks.t) == int(record[method+'_n'])
                assert solo.any(axis=0).sum() == int(record[method])
                assert not np.any(tracked & ~solo)
                extra = (solo.any(axis=0) & ~tracked.any(axis=0)).sum()
                row = np.array([len(peaks.t), *all_counts, *track_counts, extra])
                totals[method] = totals.get(method, 0) + row
                print(record['id'], method, *row)
    for name, row in totals.items():
        print('all', name, *row)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
