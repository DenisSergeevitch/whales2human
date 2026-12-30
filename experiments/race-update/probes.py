"""Two reconstructions of all observable repeated queries and of the witness error."""
from collections import Counter
from copy import copy
from decimal import Decimal

import numpy as np


def first(panel):
    """Rebuild the later anchor on a cut copy, with metadata fixed."""
    from score import P
    result = {}
    for key, k in panel.cases.items():
        rec = k.home
        s = k.t+1
        candidates = [w for w in rec.between(k.t, s) if w.t > k.t and w.focal == 1]
        if not candidates:
            continue
        prefix = P.Recording([copy(w) for w in rec.codas if w.t <= s])
        available = {v.line: v for v in P.anchors(prefix, Counter())}
        for w in candidates:
            t = w.t+1
            other = panel.cases.get(w.line)
            prior = available.get(w.line)
            new = any(s < c.t <= t for c in rec.codas)
            if not new:
                assert (prior is None) == (other is None)
                if prior:
                    assert prior.cue == other.cue and prior.run == other.run
            clicks = any(s < a <= t for c in rec.codas for a in c.clicks)
            result[key, w.line] = (t-s, None if not prior else bool(prior.cue),
                                   new, rec.t[-1] > t, rec.t[-1] >= t+15, not clicks)
    return result


def second(panel):
    """Rebuild the same candidates from integer onsets, testing eligibility directly."""
    q = panel.q
    result = {}
    for group in panel.groups.values():
        starts = sorted(group)
        for v in starts:
            if v[1] not in panel.rows_by_id:
                continue
            s = v[0]+q.T
            for w in starts:
                if w[2] != 1 or not v[0] < w[0] <= s:
                    continue
                t = w[0]+q.T
                others = [c for c in starts if c[0] <= s and c[2] != 1]
                cue = None
                if (w[1] not in panel.bad
                    and any(10*q.MS <= w[0]-c[0] <= 15*q.T for c in others)
                    and not any(abs(c[0]-w[0]) < 10*q.MS for c in others)):
                    incoming = [c for c in others if c[0] >= w[0]+10*q.MS]
                    if not incoming:
                        cue = False
                    elif any(not q.copied(c, w, t) for c in incoming):
                        cue = True
                result[v[1], w[1]] = (Decimal(t-s)/q.T, cue,
                    any(s < c[0] <= t for c in starts), starts[-1][0] > t,
                    starts[-1][0] >= t+15, all(not s < x <= t for c in starts for x in c[5]))
    return result


def hazard(grid, times):
    t, r = grid
    return np.array([np.interp(times, t, np.r_[0., np.cumsum(row*np.diff(t))]) for row in r])


def compare(left, right, delta):
    """Age from the first decision, then compare to the actual second inputs."""
    tt = np.unique(np.r_[left[0], right[0]+delta, delta, 15.])
    tt = tt[(delta <= tt) & (tt <= 15)]
    h = hazard(left, tt)
    h -= h[:, :1].copy()
    new = hazard(right, tt-delta)
    return abs(h-new).max(), abs(np.exp(-h)-np.exp(-new)).max()


def mismatch(grid, delta, law, reverse):
    """Reader A integrates rank cells from zero. Reader B sums surviving mass."""
    early, end = -np.expm1(-hazard(grid, [delta, 15.])).T
    weights, p = law
    n = p.shape[1]
    score = []
    independent = []
    assert np.all((end > 0) & (end < 1))
    for i in (0, 1):
        pi = np.argsort(p) if i else p
        a, b = early[[i, 1-i]]/end[[i, 1-i]]
        w, c = end[[i, 1-i]]
        # Vary one conditional rank from its first attainable value to 1.
        start = int(np.floor(n*a))+1
        u = np.r_[a, np.arange(start, n+1)/n]
        target = (1-w*u)/(1-w*a)
        if reverse:
            # Surviving mass in each partner bin for each permutation.
            cells = np.maximum(0., np.minimum(1., pi+1-n*b))
            tail = np.cumsum(cells[:, ::-1], axis=1)[:, ::-1]/n
            tail = np.column_stack((tail, np.zeros(len(p))))
            area = sum(q*np.interp(u*n, np.arange(n+1), row) for q, row in zip(weights, tail))
            joint = ((1-w)*(1-c)+w*(1-c)*(1-u)+(1-w)*c*(1-b)+w*c*area)
        else:
            cells = weights @ np.clip(n*b-pi, 0., 1.)
            area = np.interp(u*n, np.arange(n+1), np.r_[0., np.cumsum(cells)/n])
            joint = 1-w*u-c*b+w*c*area
        assert joint[0] > 0
        score.append(abs(joint/joint[0]-target).max())
        y = 1-w*u-c*b+w*c*u*b
        independent.append(abs(y/y[0]-target).max())
    return np.array(score), max(independent)


def observed(panel, grids):
    candidates = first(panel)
    assert candidates == second(panel)
    inventory = {d: Counter() for d in panel.study.dates}
    probes, controls = [], []
    rows = []
    for (i, j), (delta, cue, fresh, support, long, quiet) in sorted(candidates.items()):
        k, v = panel.cases[i], panel.cases.get(j)
        counts = inventory[k.date]
        counts["candidates"] += 1
        if fresh and v:
            controls.append([compare(one, two, float(delta))[1]
                             for one, two in zip(grids[i], grids[j])])
            counts["control"] += 1
        if cue is None:
            counts["rejected"] += 1
            continue
        if fresh:
            counts["changed"] += 1
            continue
        if not support:
            counts["end"] += 1
            continue
        assert v and cue == bool(v.cue)
        resolved = k.y is not None and v.y is not None
        counts["observed"] += 1
        counts["resolved"] += resolved
        counts["long"] += long
        counts["quiet"] += quiet
        errors = []
        for b, (one, two) in enumerate(zip(grids[i], grids[j])):
            age, dist = compare(one, two, float(delta))
            scores, check = mismatch(one, float(delta), panel.law, b)
            assert max(age, dist, check) < 1e-9
            errors.append([*scores, age, check])
        assert np.max(np.abs(np.subtract(*errors))) < 1e-9
        a, b = errors
        probes.append((i, delta))
        rows.append((k.date, i, j, str(delta.normalize()), int(k.cue), int(v.cue),
                     int(resolved), int(long), int(quiet), a[0], a[1], b[0], b[1],
                     max(a[2], b[2]), max(a[3], b[3])))
    keys = "candidates rejected changed end observed resolved long quiet control".split()
    print(panel.name, 'date', *keys)
    for date, r in inventory.items():
        assert r["candidates"] == sum(r[k] for k in keys[1:5])
        print(date, *(r[k] for k in keys))
    print("all", *(sum(r[k] for r in inventory.values()) for k in keys))
    print("date lines delta cues resolved long quiet W_A C_A W_B C_B hazard_error independence")
    for r in rows:
        print(*r[:9], *(f"{x:.10f}" for x in r[9:13]), *(f"{x:.3g}" for x in r[13:]))
    for col in (None, 6, 7, 8):
        v = [min(max(r[9:11]), max(r[11:13])) for r in rows if col is None or r[col]]
        print("all" if col is None else {6:"resolved", 7:"long", 8:"quiet"}[col],
              len(v), sum(x > .001 for x in v), f"{max(v):.10f}" if v else 'n/a')
    if controls:
        assert max(abs(a-b) for a, b in controls) < 1e-9
        p = [min(r) for r in controls]
        print("changed control", len(p), sum(x > .001 for x in p),
              f"{np.median(p):.10f}", f"{max(p):.10f}")
    return probes


def synthetic():
    t = np.array([0., 15.])
    grid = t, np.array([[.1], [.2]])
    independent = np.ones(2)/2, np.array([[0, 1], [1, 0]])
    positive = np.ones(1), np.array([[0, 1]])
    for reverse in (False, True):
        assert max(mismatch(grid, 1., independent, reverse)[0]) < 1e-12
        assert min(mismatch(grid, 1., positive, reverse)[0]) > .001
    assert compare(grid, grid, 1.)[0] < 1e-12
    assert compare(grid, (t, grid[1]*2), 1.)[1] > .1
    print("constant clocks, independent and correlated ranks, changed rates passed")


if __name__ == "__main__":
    synthetic()
