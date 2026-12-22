"""#697, #604. python3 -IB linked_binary.py INPUTS rhythm-bend.py missed_beat.py"""
from collections import Counter
from contextlib import redirect_stdout
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from math import fsum
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np
from scipy.optimize import brentq, linprog

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return SimpleNamespace(**runpy.run_path(str(path)))


def weights(tags):
    # Omit from the score only. Keep all input and training constraints.
    counts = Counter(tags)
    for omit in ["all", *sorted(counts)]:
        yield omit, np.array([float(tag != omit)/counts[tag] for tag in tags]) / (
            len(counts) - (omit in counts))


def bend(root, source):
    m = load(source, "738fcbacb2583737f0a4c66b5173633efda2bc0af87f08dc0b83aae33b4f3a67")
    class Data:  # use the archive filename with both original checksum checks
        def __truediv__(self, name):
            return root / (S19A if name == "S19A/retag.csv" else name)

    with redirect_stdout(StringIO()) as out:
        m.run(Data())
    rows = [s.split() for s in out.getvalue().splitlines() if s.startswith("case ")]
    tags = [r[1] for r in rows]
    pairs = [tuple(map(int, r[2].split(","))) for r in rows]
    y, p, q = np.array([r[4:7] for r in rows], float).T
    prev = {a for a, b in pairs}
    locked = np.array([b in prev for a, b in pairs])
    data = list(m.records(Data(), "S19A/retag.csv"))

    def sign(i):
        a, b, c = (Decimal(data[i-1][f"ICI{j}"]) for j in (1, 2, 3))
        return (b*b > a*c) - (b*b < a*c)

    for r, (a, b) in zip(rows, pairs):
        assert sign(a) == float(r[10]) and (sign(a) != sign(b)) == float(r[4])
        assert data[a-1]["Tag"] == data[b-1]["Tag"] == "sw"+r[1]
    assert len(prev) == len({b for a, b in pairs}) == len(rows) == 856
    print("#697 n, reused", len(y), locked.sum())
    print("omit, baseline, added, observed relative, free relative, linked relative,"
          " free slack at 2%, linked slack at 2%")
    for omit, w in weights(tags):
        def slack(rate, mask):
            def gain(z):
                return (1-rate)*(p-z)**2 - (q-z)**2
            return w @ np.where(mask, gain(y), np.maximum(gain(0), gain(1)))

        if omit == "all":
            # Minimum count of inconsistent answers required to eliminate the 2% deficit.
            def score(z):
                return .98*(p-z)**2 - (q-z)**2
            increments = w * (np.maximum(score(0), score(1))-score(y))
            best = slack(.02, locked) + np.r_[0, np.cumsum(np.sort(increments[locked])[::-1])]
            need = np.argmax(best >= 0)
            assert need == 14
            print("minimum conflicts, slack before/after", need, *best[need-1:need+1])
        base, add = w @ (p-y)**2, w @ (q-y)**2
        assert w @ np.minimum(p*p, (1-p)**2) > 0  # positive denominator for every y
        print(omit, base, add, 1-add/base,
              *(brentq(slack, -1, 1, args=(mask,)) for mask in (False, locked)),
              slack(.02, False), slack(.02, locked))

    # Different operation: exclude sw097a before fitting, then freeze again.
    subset = [dict(tag=r[1], id=r[2], z=int(r[3]), y=float(r[4]), x=list(map(float, r[7:])))
              for r in rows if r[1] != "097a"]
    with redirect_stdout(StringIO()) as out:
        m.fit(subset, "refit", 2, 3233)
    new = [s.split() for s in out.getvalue().splitlines() if s.startswith("case ")]
    assert [r[2] for r in new] == [r["id"] for r in subset]
    _, w = next(weights([r[1] for r in new]))
    y1, p1, q1 = np.array([r[4:7] for r in new], float).T
    fixed = locked[np.array(tags) != "097a"]
    def target(rate):
        def gap(z):
            return (1-rate)*(p1-z)**2 - (q1-z)**2
        return w @ np.where(fixed, gap(y1), np.maximum(gap(0), gap(1)))
    print("refit without 097a: observed, linked, slack at 2%",
          1 - w @ (q1-y1)**2 / (w @ (p1-y1)**2), brentq(target, -1, 1), target(.02))


def neighbors(rows, pool):
    m = np.zeros((len(rows), len(pool)), int)
    for i, c in enumerate(rows):
        def key(j):
            d = pool[j]
            return fsum(abs(a-b) for a, b in zip(c.x[:6], d.x[:6])), d.b.row

        ids = [j for j, d in enumerate(pool) if c.b.tag != d.b.tag]
        m[i, sorted(ids, key=key)[:25]] = 1
    assert np.array_equal((1 + m @ [d.y for d in pool])/27, [c.p for c in rows])
    return m


def beat(rows, train):
    tags = [c.b.tag for c in rows]
    y, p, q = np.array([(c.y, c.p, 2*c.p/(1+c.p) if c.alert else c.p) for c in rows]).T
    assert len({c.r.row for c in rows}) == len(y)
    prior = set.union(*(c.rows - {c.r.row} for c in rows))
    locked = np.array([c.r.row in prior for c in rows])
    m = neighbors(rows, train or rows)
    print("#604 n, reused, alerts, reused alerts", len(y), locked.sum(), (q>p).sum(), (locked & (q>p)).sum())
    print("omit, baseline, added, observed, free, linked clocks, [neighbors, both]")
    for omit, w in weights(tags):
        def gain(z):
            return w @ ((p-z)**2 - (q-z)**2)

        def cap(mask):
            # Keep Mz = My. A binary witness and any dual vector u bracket the optimum.
            a = m[:, ~mask]
            c = (2*w*(q-p))[~mask]
            res = linprog(-c, A_eq=a, b_eq=a @ y[~mask], bounds=(0, 1))
            assert res.success
            z = y.copy()
            z[~mask] = res.x.round()
            assert np.array_equal(m @ z, m @ y)
            u = -res.eqlin.marginals
            r = c - a.T @ u
            upper = gain(y) + np.maximum(0, r).sum() - r @ y[~mask]
            assert abs(upper - gain(z)) < 1e-10
            return gain(z)

        extra = [] if train else [cap(np.zeros_like(locked)), cap(locked)]
        print(omit, w @ (p-y)**2, w @ (q-y)**2, gain(y), gain(1), gain(np.where(locked, y, 1)), *extra)


def missed(root, source):
    m = load(source, "6bf03c72c1708ed674719c30dee02689b66a4fd28b39ba39d3c50357d7bf0c0f")
    data = list(m.read(root / S19A))
    def panel(tags, train=None, edits=None):
        # Synthetic onset edits in memory only. #604 counts the CSV header.
        edits = edits or {}
        changed = [replace(r, t=int(Decimal(edits[r.row])*m.S)) if r.row in edits
                   else r for r in data]
        with redirect_stdout(StringIO()):
            return m.panel(changed, tags, False, train)

    def compare(name, rows, alt, edits):
        assert len(rows) == len(alt)
        assert edits.keys().isdisjoint(set.union(*(c.rows - {c.r.row} for c in rows)))
        assert all((c.rows, c.x, c.alert) == (d.rows, d.x, d.alert) for c, d in zip(rows, alt))
        assert {c.r.row for c, d in zip(rows, alt) if c.y != d.y} == edits.keys()
        print(name, "changed p", sum(c.p != d.p for c, d in zip(rows, alt)))
        m.score(name, alt)

    dev = panel(m.DEV)
    later = panel(m.LATER, dev)
    assert len(dev) == 281 and len(later) == 61
    beat(dev, None)
    beat(later, dev)
    replay = {2996: "10093.0558"}
    alt = panel(m.LATER, dev, replay)
    assert all(c.p == d.p for c, d in zip(later, alt))
    compare("synthetic later", later, alt, replay)

    # Counterexample if refitting can change predictions. Same six onsets and X.
    changes = {1265: "25062.8235", 1671: "1975.7346", 3519: "2915.8481"}
    refit = panel(m.DEV, edits=changes)
    compare("synthetic refit", dev, refit, changes)
    compare("synthetic refit later", later, panel(m.LATER, refit, replay), replay)
    delta = [c.error(1) - c.error(2 if c.alert else 1) for c in refit]
    print("synthetic refit min omission", min(w @ delta for d, w in weights([c.b.tag for c in refit])
                                                if d != "all"))


if __name__ == "__main__":
    root, rhythm, missed_beat = map(Path, sys.argv[1:])
    bend(root, rhythm)
    missed(root, missed_beat)
