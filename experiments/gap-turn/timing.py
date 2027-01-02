"""Sensor changes before the last mark, up to issue and after issue."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import angles as g


def audit(row, vec, side, shift=0):
    data = vec[row.a_name if side == 'A' else row.b_name]
    t = (row.u if side == 'A' else row.v) - row.lag + shift
    pre = g.angle(data, t)
    # Keep a fixed last A mark and move its projection on B for the clock check.
    end = row.u if side == 'A' else row.v
    offsets = [k for k in range(0, 65, 5) if k < end-t]
    times = [t+k for k in offsets]+[end]
    path = g.changes(data, times)
    onset = []
    for series in path.T:
        hits = np.flatnonzero(series >= 20)
        onset.append((times[hits[0]]-t, times[hits[0]+1]-t) if len(hits) else None)
    return pre, path.max(axis=0), onset


def bucket(window):
    if window is None:
        return 'none'
    lo, hi = window
    if hi < 30:
        return 'early'
    if lo >= 30:
        return 'late'
    return 'edge'


def run(tags, vec):
    rows, _ = g.collect(tags, vec)
    warnings = [r for r in rows if r.gap]
    print("B issue blank_s role before_M before_A during_M during_A first_M_s first_A_s")
    for r in warnings:
        for side in ('A', 'B'):
            pre, within, first = audit(r, vec, side)
            print(r.b, r.tick, f'{r.lag:.2f}', side,
                  *(f'{x:.2f}' for x in [*pre, *within]),
                  *('-' if v is None else f'{v[1]:.2f}' for v in first))
    for side in ('A', 'B'):
        for shift in ([0] if side == 'A' else [0, -3, 3]):
            values = [audit(r, vec, side, shift) for r in warnings]
            print(side, "projection shift", shift, "before >=20 M A", *np.sum(
                np.stack([r[0] for r in values]) >= 20, axis=0))
            for sensor in (0, 1):
                counts = g.Counter(bucket(v[2][sensor]) for v in values)
                print("MA"[sensor], "first early edge late none",
                      *(counts[k] for k in ('early', 'edge', 'late', 'none')))
    for name, select in (('warnings', True), ('controls', False)):
        outcomes = np.array([r.target for r in rows if r.gap == select and r.target is not None])
        print("B after issue", name, len(outcomes), ">=20 M A", *np.sum(outcomes >= 20, axis=0))


if __name__ == '__main__':
    run(*g.read(Path(sys.argv[1])))
