"""One common pick per station and click, with no reuse of a companion peak."""

from collections import defaultdict

import numpy as np
from continuity import outside
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_array

Q = 1410 * 1415 / (1390 * 1385)
TOL = 2e-6  # ms, well below one sample


def options(x, raw, limit, e, fixed):
    """Use the relaxed necessary conditions to prune before the joint solve. All times in ms."""
    ys = []
    for t in x:
        candidates = raw[abs(raw - t) <= limit + 2 * e + TOL]
        if t in fixed:
            candidates = candidates[candidates == fixed[t]]
        ys.append(candidates)
    for direction in (1, -1):
        for i in list(range(len(x)))[::direction][1:]:
            p = abs(x[i] - x[i - direction])
            delta = direction * (ys[i][:, None] - ys[i - direction])
            ok = (
                (delta > 0)
                & (delta >= (p - 2 * e) / Q - 2 * e - TOL)
                & (delta <= (p + 2 * e) * Q + 2 * e + TOL)
            )
            ys[i] = ys[i][np.any(ok, axis=1)]
    return ys


def solve(tracks, peaks, limit, e, sign, stations=None):
    """Find a full assignment. x+u and x+d are true times, binary variables select companion peaks."""
    candidates, edges, ends = [], [], []
    for seq, end, fixed in tracks:
        n = len(candidates)
        ends.append(n + end)
        candidates.extend(options(seq, peaks, limit, e, fixed))
        edges.extend((i, i + 1) for i in range(n, n + len(seq) - 1))
    if any(len(v) == 0 for v in candidates):
        return None
    x = np.concatenate([s for s, _, _ in tracks])
    n = len(x)
    rows, cols, values, lower, upper = [], [], [], [], []

    def rule(terms, lo=-np.inf, hi=np.inf):
        for k, v in terms:
            rows.append(len(lower))
            cols.append(k)
            values.append(v)
        lower.append(lo)
        upper.append(hi)

    uses = defaultdict(list)
    slot, j = [], 2 * n
    for i, cand in enumerate(candidates):
        slot.append(slice(j, j + len(cand)))
        choice = []
        for t in cand:
            choice.append((j, t - x[i]))
            uses[t].append((j, 1))
            j += 1
        rule([(k, 1) for k, _ in choice], 1, 1)
        rule(choice + [(n + i, -1)], -e, e)
        rule([(n + i, 1), (i, -1)], -limit, limit)
        if stations and x[i] in stations:
            left, h = stations[x[i]]
            rule([(n + i, 1)], left - x[i] - e, h - x[i] + e)
    for choices in uses.values():
        if len(choices) > 1:
            rule(choices, hi=1)
    for i, k in edges:
        dt = x[k] - x[i]
        assert dt > 2 * e
        for r in (1 / Q, Q):
            rhs = (r - 1) * dt
            terms = [(n + k, 1), (n + i, -1), (k, -r), (i, r)]
            rule(terms, lo=rhs) if r < 1 else rule(terms, hi=rhs)
    a, b = ends
    objective = np.zeros(j)
    if sign:
        rule([(n + b, sign), (n + a, -sign)], lo=sign * (x[a] - x[b]) + (0.01 if sign < 0 else 0))
    else:
        objective[n + a], objective[n + b] = 1, -1  # latest possible target minus cue
    mat = coo_array((values, (rows, cols)), shape=(len(lower), j)).tocsc()
    hi = np.repeat([e, limit + e, 1.0], [n, n, j - 2 * n])
    lo = np.repeat([-e, -limit - e, 0.0], [n, n, j - 2 * n])
    opt = milp(
        objective,
        integrality=np.arange(j) >= 2 * n,
        bounds=Bounds(lo, hi),
        constraints=LinearConstraint(mat, lower, upper),
        options={"time_limit": 90, "mip_rel_gap": 0.0},
    )
    if opt.status == 2:
        return None
    if not opt.success:
        raise RuntimeError(opt.message)
    y = np.array([v[opt.x[s].argmax()] for v, s in zip(candidates, slot)])
    p, q = x + opt.x[:n], x + opt.x[n : 2 * n]
    # Independent verification in absolute times, without the constraint matrix.
    assert len(set(y)) == len(y) and set(y) <= set(peaks)
    assert max(abs(p - x).max(), abs(q - y).max()) <= e + TOL
    assert np.max(abs(p - q)) <= limit + TOL
    assert sign * (q[b] - q[a]) >= (0.01 if sign < 0 else 0) - TOL
    if stations:
        for t, s in zip(x, q):
            if t in stations:
                left, h = stations[t]
                assert left - e - TOL <= s <= h + e + TOL
    for i, k in edges:
        assert y[k] > y[i] and p[k] > p[i] and q[k] > q[i]
        assert (p[k] - p[i]) / Q - TOL <= q[k] - q[i] <= Q * (p[k] - p[i]) + TOL
    return x, y, p, q


def packets(c, link, lock):
    hb, ha, target = link
    batch = []
    for path, seq, dest in [(c.a, c.a.marks, ha.marks), (c.b, c.b.marks + (c.target,), hb.marks + (target,))]:
        ext = outside(path, seq, c.rec.marks)
        times = np.sort(np.r_[np.rint(ext * 1e5), [m.locator for m in seq]]) / 100
        locked = {p.locator / 100: q.locator / 100 for p, q in zip(seq, dest)} if lock else {}
        batch.append((times, list(times).index(seq[-1].locator / 100), locked))
    return batch


def audit(c, link, peaks, limit, records):
    results = {}
    ticks = np.rint(1e5 * peaks) / 100
    for e in (0.25, 1, 3):
        for name, sign, lock in (("original", -1, True), ("negative", -1, False), ("nonnegative", 1, False)):
            tracks = packets(c, link, lock)
            ans = solve(tracks, ticks, limit * 1000, e, sign)
            results[f"consistent_{e}_{name}"] = int(ans is not None)
            if ans is None:
                continue
            for j, (x, y, t, u) in enumerate(zip(*ans)):
                start = 0 if j < len(tracks[0][0]) else len(tracks[0][0])
                packet, end, fixed = tracks[int(start > 0)]
                assert packet[j - start] == x and (not lock or fixed.get(x, y) == y)
                records.append(
                    {
                        "file": c.rec.name,
                        "b": c.b.end.locator,
                        "error_ms": e,
                        "mode": name,
                        "role": "B" if start else "A",
                        "endpoint": int(j == start + end),
                        "primary_tick": round(x * 100),
                        "other_tick": round(y * 100),
                        "primary_ms": t,
                        "other_ms": u,
                    }
                )
    return results
