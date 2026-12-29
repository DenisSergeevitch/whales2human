"""T-4410. Deterministic proposal search with rational verification."""
from itertools import combinations
from pathlib import Path
from statistics import mean
import random
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sample as s
import direct


def encode(values):
    code = {}
    return np.array([code.setdefault(v, len(code)) for v in values], dtype=int)


def objective(rows, slope=False, retain=0):
    """Update all held fits from sufficient statistics for a proposal."""
    day = encode(r.day for r in rows)
    kind = encode(r.kind for r in rows)
    name = encode(r.name for r in rows)
    m = int(kind.max()+1)
    k = (int(name.max())+1)*m
    x = np.array([r.x for r in rows])/s.UNIT
    y = np.array([r.y for r in rows])/s.UNIT
    xx = np.bincount(day, x*x)
    xy = np.bincount(day, x*y)
    x2 = xx.sum()
    cross = xy.sum()
    tx = x2-xx
    ty = cross-xy

    if retain:
        original = name*m+kind
        eligible = np.bincount(original)[original]-np.bincount(
            day*k+original)[day*k+original] >= 2
        n_required = (int(eligible.sum())*retain+99)//100
        days_required = len(np.unique(day[eligible]))

    def evaluate(u):
        cell = u*m+kind
        n = np.bincount(cell, minlength=k)
        sx = np.bincount(cell, x, minlength=k)
        sy = np.bincount(cell, y, minlength=k)
        factor = sx/np.maximum(n, 1)
        wx = sx*factor
        wy = sy*factor
        a, b = wx.sum(), wy.sum()
        if slope:
            return (cross-b)/(x2-a) if x2-a > 1e-12 else 0.
        block = day*k+cell
        held = np.bincount(block)
        keep = np.flatnonzero(held)
        date, c = np.divmod(keep, k)
        nt = n[c]-held[keep]
        bx = np.bincount(block, x)
        by = np.bincount(block, y)
        sx_t = sx[c]-bx[keep]
        sy_t = sy[c]-by[keep]
        frac = sx_t/np.maximum(nt, 1)
        dx = tx-a+np.bincount(date, wx[c]-frac*sx_t)
        dy = ty-b+np.bincount(date, wy[c]-frac*sy_t)
        beta = np.divide(dy, dx, out=np.zeros_like(dy), where=dx > 1e-12)
        counts = n[cell]-held[block]
        ok = counts >= 2
        if retain:
            ok &= eligible
            if int(ok.sum()) < n_required:
                return float("inf")
        if not ok.any():
            return float("inf")
        group, idate = cell[ok], day[ok]
        a = x[ok]-(sx[group]-bx[block[ok]])/counts[ok]
        b = y[ok]-(sy[group]-by[block[ok]])/counts[ok]
        changes = np.abs(b)-np.abs(b-beta[idate]*a)
        totals = np.bincount(idate, changes)
        size = np.bincount(idate)
        if retain and np.count_nonzero(size) != days_required:
            return float("inf")
        return np.mean(totals[size > 0]/size[size > 0])

    names = list(dict.fromkeys(r.name for r in rows))
    lookup = {name: i for i, name in enumerate(names)}
    return evaluate, names, lambda v: np.array([lookup[j] for j in v])


def swaps(rows, typed, slope=False, original=False, retain=0):
    evaluate, keys, to_codes = objective(rows, slope, retain)
    order = [("original", False)]
    if not original:
        order += [(v, d) for v in ("x", "y", "sum", "difference") for d in (False, True)]
    trials = [to_codes(s.rearrange(rows, typed, *z)) for z in order]
    scores = list(map(evaluate, trials))
    start = min(range(len(order)), key=lambda j: scores[j])
    best, names = scores[start], trials[start].copy()
    print("start", order[start], round(float(best), 9))
    pairs = [p for ids in s.groups(rows, typed)
             if len({rows[i].name for i in ids}) > 1 for p in combinations(ids, 2)]
    rng = random.Random(4041)
    accepted = []
    attempts = 0
    for _ in range(4):
        before = len(accepted)
        rng.shuffle(pairs)
        for i, j in pairs:
            if names[i] == names[j]:
                continue
            names[i], names[j] = names[j], names[i]
            prop = evaluate(names)
            attempts += 1
            if prop < best-1e-10:
                best = prop
                accepted.append((i, j))
            else:
                names[i], names[j] = names[j], names[i]
            if attempts >= 30000 or best < -.001:
                break
        if before == len(accepted) or attempts >= 30000 or best < -.001:
            break
    print("proposals, accepted", attempts, len(accepted), "score", round(float(best), 9))
    if best < 0:
        for i in reversed(range(len(accepted))):
            tmp = trials[start].copy()
            for j, (a, b) in enumerate(accepted):
                if i != j:
                    tmp[a], tmp[b] = tmp[b], tmp[a]
            if evaluate(tmp) < min(0., -.001 if best < -.001 else 0.):
                names = tmp
                del accepted[i]
        print("after pruning", len(accepted))
    final = [keys[j] for j in names]
    s.valid(rows, final, typed)
    beta, days, counts = s.score(rows, final)
    assert days
    verification = beta if slope else mean(days.values())
    if retain:
        _, ref = direct.replay(rows, [v.name for v in rows])
        _, new = direct.replay(rows, final)
        shared = set(ref) & set(new)
        d, verification = direct.average(rows, new, shared)
        assert len(shared)*100 >= retain*len(ref)
        assert d == direct.average(rows, ref)[0]
    assert abs(evaluate(names)-float(verification)) < 1e-8
    direct.check(rows, final, typed)
    print("renamed, scored, dates, beta, gain",
          sum(r.name != v for r, v in zip(rows, final)), sum(counts.values()), len(days),
          f"{float(beta):.9f}", f"{float(mean(days.values())):.9f}", flush=True)
    return final


if __name__ == "__main__":
    for key, rows in s.inputs():
        for typed in (True, False):
            print(key, "fixed type counts", typed, flush=True)
            out = swaps(rows, typed)
            if mean(s.score(rows, out)[1].values()) < 0:
                print("from the original names")
                swaps(rows, typed, original=True)
        for pct in (90, 100):
            print(key, "minimum scored fraction in percent", pct, flush=True)
            swaps(rows, False, original=True, retain=pct)
