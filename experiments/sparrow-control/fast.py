"""The two slow steps of own_cycle.py and join_cycle.py in NumPy, same formulas. `score.py same` checks that nothing changes."""
import collections

import numpy as np


def seconds(m, xs):
    return np.array([float(x) for x in xs]) / m.U


def inside(xs, lo, hi):
    return np.searchsorted(xs, hi, "right") - np.searchsorted(xs, lo, "right")


def moments(m, ivs, rs):
    """Per tag: its events and the moments at which each call at risk is looked at."""
    E = seconds(m, [v["E"] for v in ivs])
    by = collections.defaultdict(list)
    for q, (i, R, e) in enumerate(rs):
        by[ivs[i]["tag"]].append((q, i, R, float(e) / m.U))
    for tag, ev in by.items():
        yield tag, ev, np.concatenate([E[R] + e for _, _, R, e in ev]), np.cumsum([0] + [len(R) for _, _, R, _ in ev])


def own_design(m):
    def design(ivs, rs, oth_by_tag, own_by_tag, cue=m.CUE, lo_cue=0):
        out = [None] * len(rs)
        H, C, c, lo = (x / m.U for x in (m.HORIZON, m.CUE, cue, lo_cue))
        for tag, ev, t, cut in moments(m, ivs, rs):
            oth, own = seconds(m, oth_by_tag[tag]), seconds(m, own_by_tag[tag])
            X = np.column_stack([inside(oth, t - c, t - lo) > 0, np.log1p(inside(oth, t - H, t - C)), np.log1p(inside(own, t - H, t))])
            X = list(map(tuple, X.tolist()))
            for (q, i, R, _), a, b in zip(ev, cut, cut[1:]):
                out[q] = ivs[i]["date"], X[a:b], R.index(i)
        return out
    return design


def join_design(m):
    def design(ivs, rs, W, O, cue=m.CUE, clock=None, own=False):
        assert clock is None and not own
        out = [None] * len(rs)
        H, C, c, w = (x / m.U for x in (m.HORIZON, m.CUE, cue, m.END_WIN))
        for tag, ev, t, cut in moments(m, ivs, rs):
            on, en = (seconds(m, x) for x in W[tag])
            assert len(O[tag][1]) == 1          # one other voice, so the terms o and q for further voices are 0
            X = np.column_stack([inside(on, t - c, t) > 0, inside(en, t - w, t) > 0, np.log1p(inside(on, t - H, t - C)), 0 * t, 0 * t])
            X = list(map(tuple, X.tolist()))
            for (q, i, R, _), a, b in zip(ev, cut, cut[1:]):
                out[q] = ivs[i]["date"], collections.Counter(X[a:b]), X[a + R.index(i)]
        return out
    return design


def fit(D, which, lam=1.):
    which, xs, n, at, seen = list(which), [], [], [0], []
    for _, X, ev in D:
        if isinstance(X, collections.Counter):
            xs += X.keys()
            n += X.values()
            seen.append(ev)
        else:
            xs += X
            n += [1] * len(X)
            seen.append(X[ev])
        at.append(len(xs))
    if not D:
        return [0.] * len(which)
    X, n, at, size = np.array(xs)[:, which], np.array(n, float), np.array(at[:-1]), np.diff(at)
    total, beta = np.array(seen)[:, which].sum(0), np.zeros(len(which))
    for _ in range(100):
        eta = X @ beta
        w = n * np.exp(eta - np.repeat(np.maximum.reduceat(eta, at), size))
        w /= np.repeat(np.add.reduceat(w, at), size)
        mu = np.add.reduceat(X * w[:, None], at)
        step = np.linalg.solve((X * w[:, None]).T @ X - mu.T @ mu + lam * np.eye(len(beta)), total - mu.sum(0) - lam * beta)
        beta = beta + step
        if np.abs(step).max() < 1e-10:
            break
    return beta.tolist()


def patch(m):
    """Returns the module with the two steps replaced; the originals stay in m.slow."""
    m.slow = m.design, m.fit
    m.design, m.fit = (join_design if hasattr(m, "END_WIN") else own_design)(m), fit
    return m
