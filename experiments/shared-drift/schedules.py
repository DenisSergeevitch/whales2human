"""Build both designs from the published calendars. The outcomes here are depths."""
import hashlib
import importlib.util
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
A, B = HERE.parent / "same-depth-again", HERE.parent / "day-pace"


def original(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def check(path, sha):
    with open(path, 'rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == sha


class Design:
    def __init__(self, series):
        self.tags = sorted(series)
        self.group = np.concatenate([[group]*len(z) for group, t, start, z in map(series.get, self.tags)])
        self.t, self.start, self.z = [np.concatenate([series[k][i] for k in self.tags]) for i in (1, 2, 3)]
        self.n = np.array([len(series[k][3]) for k in self.tags])
        self.indices = dict(zip(self.tags, np.split(np.arange(len(self.z)), self.n.cumsum()[:-1])))
        assert np.isfinite(self.z).all()


def march(folder):
    sys.path.insert(0, str(A))
    import same_depth_again as a
    D = a.pick(a.load(folder))
    s = Design({k: ("March", v[:, :2].mean(axis=1), v[:, 0], np.log(v[:, 2])) for k, v in D.items()})
    # Independent reciprocal best fractional overlap. np.argmax takes the first tie.
    cases = []
    for x, y in itertools.combinations(s.tags, 2):
        u, v = D[x], D[y]
        share = np.array([[(min(j, l)-max(i, k))/min(j-i, l-k) for k, l, _ in v] for i, j, _ in u])
        for i, j in enumerate(share.argmax(axis=1)):
            if share[i, j] >= .5 and share[:, j].argmax() == i:
                cases.append((x, i, y, j))
    assert cases == a.cases(D) and len(cases) == 201 and s.n.sum() == 226
    s.cases = cases
    s.xy = np.array([[s.indices[x][i], s.indices[y][j]] for x, i, y, j in cases])
    s.ends = np.zeros(len(s.z), int)
    for t in s.indices.values():
        s.ends[t[0]], s.ends[t[-1]] = -1, 1
    return s


def minutes(path, p, tags):
    # Use only tags from the two published pair lists. Place and size play no role.
    check(path, p.CLICKS)
    raw = {k: {} for k in tags}
    with open(path) as f:
        next(f)
        for line in f:
            _, sec, tag, z = line.split()
            k = tag.strip('"')
            if k in raw and z != 'NA' and p.FROM.get(k, -1e9) <= float(sec) <= p.UNTIL.get(k, 1e9):
                raw[k].setdefault(float(sec), float(z))
    H = {}
    for k, data in raw.items():
        t = np.array(sorted(data))
        depth = np.array([data[t0] for t0 in t])
        hunts = []
        for ix in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 300)+1):
            if len(ix) < 200:
                continue
            first, later = t[ix[0]], ix[1:]
            gap = np.diff(t[ix])
            good = (gap > .3) & (gap < 2) & (depth[later] > 150) & (t[later] >= first+300)
            j = later[good]
            bins = ((t[j]-first)//60).astype(int)
            rows = [(first + 60*b, np.log(np.median(depth[j[bins == b]])))
                    for b, count in zip(*np.unique(bins, return_counts=True)) if count >= 15]
            if len(rows) >= 10:
                hunts.append(np.array(rows))
        H[k] = hunts
    return H


def tagged(path):
    b = original(B / 'same_or_next.py')
    groups = b.c.NEW + b.c.h.CLOCK
    clock = {}
    for g in groups:
        for k, sec in g.items():
            assert clock.setdefault(k, sec) == sec
    H = minutes(path, b.c.d, clock)
    rows = []
    for g in groups:
        for a, c in itertools.combinations(g, 2):
            matches = [(i, j) for i, u in enumerate(H[a]) for j, v in enumerate(H[c])
                       if min(u[-1, 0]+g[a], v[-1, 0]+g[c])-max(u[0, 0]+g[a], v[0, 0]+g[c]) >= 300]
            for x, y, pairs in [(a, c, matches), (c, a, [(j, i) for i, j in matches])]:
                for delta in (-1, 1):
                    subset = [(i, j, j+delta) for i, j in pairs if 0 <= j+delta < len(H[y])]
                    if len(subset) >= 4:
                        rows.append((x, y, np.array(subset).T))
    V = {k: np.array([u[:, 1].mean() for u in v]) for k, v in H.items()}
    tags = {x for x, y, _ in rows} | {y for x, y, _ in rows}
    s = Design({k: (k[:-1], np.array([u[:, 0].mean()+clock[k] for u in H[k]]),
                    np.array([u[0, 0]+clock[k] for u in H[k]]), V[k]) for k in tags})
    s.days = sorted(set(s.group))
    s.new = np.isin(s.days, [k[:-1] for g in b.c.NEW for k in g])
    s.strata = [(s.days.index(x[:-1]), s.indices[x][i], s.indices[y][j], s.indices[y][n])
                for x, y, (i, j, n) in rows]
    s.pairs = {tuple(sorted((x, y))) for x, y, _ in rows}
    s.reference = b.compare(H, V, b.c.NEW) + b.compare(H, V, b.c.h.CLOCK)
    assert len(s.days) == 12 and s.new.sum() == 4 and len(s.pairs) == 16
    assert len(s.strata) == len(s.reference)
    return s
