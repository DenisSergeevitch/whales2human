"""Extend a PLACE call past a slowing tail. Constants are those of plan.md."""
import numpy as np

# copied from ../own-clicks/ear.py at the plan commit; do not retune
LEAST, GAP, SAME, STEP = .015, .6, .6, 5.
SLOW, WINDOW, RELAX, KEEP_SLOW, MOST = 1.15, 1.8, 0., 1.05, 12


def slowing(t):
    if len(t) < 9: return False
    g = np.diff(t)
    return float(g[-1]) >= SLOW * float(np.median(g[:8]))


def extend(ear, s, O, D, p):
    """numbers of own arrivals after the slowing walk, and how many clicks it added"""
    O = [int(i) for i in O]
    added = 0
    if not slowing(s.t[O]): return np.array(O), 0
    prev = float(s.t[O[-1]] - s.t[O[-2]])
    opening = float(np.median(np.diff(s.t[O[:9]])))
    A = (s.t, s.db, s.C, s.U, s.S, s.P, s.K)
    while added < MOST:
        last = O[-1]
        window = min(GAP, WINDOW * prev)
        D = ear.echo(s, O)
        own, mark, G = ear.notes(s, O, D)
        lastf, form = np.full(ear.NEXT, -2), np.zeros(ear.W)
        lasts, R = np.full(ear.BESIDE, -2), np.zeros(ear.STEPS)
        hit, hit_odds = -1, -1e9
        for i in range(last + 1, len(s.t)):
            dt = float(s.t[i] - s.t[last])
            if dt > window: break
            if dt < LEAST or mark[i]: continue
            if i - last >= s.K.shape[1] or float(s.K[last, i - last]) < SAME: continue
            if abs(float(s.db[i] - s.db[last])) > STEP: continue
            signs = ear._signs(*A, np.array(O), i, D, own, mark, G, lastf, form, lasts, R)
            od = float(ear.odds(signs, p))
            if od < RELAX: continue
            if od > hit_odds or (od == hit_odds and (hit < 0 or i < hit)):
                hit, hit_odds = i, od
        if hit < 0: break
        gap = float(s.t[hit] - s.t[last])
        O.append(hit); added += 1
        if not (gap >= KEEP_SLOW * prev or gap >= SLOW * opening): break
        prev = gap
    return np.array(O), added


def calls(ear, s, p):
    """baseline PLACE calls, each qualifying row walked on, later overlaps dropped as ear.calls does"""
    base = ear.calls(s, p)
    out, used = [], set()
    for O, D, row in base:
        O2, _ = extend(ear, s, O, D, p)
        ids = [int(i) for i in O2]
        if len(used & set(ids)) > .3 * len(ids): continue
        out.append((O2, D, row)); used |= set(ids)
    return out
