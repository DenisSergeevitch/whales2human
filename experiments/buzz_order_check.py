"""T-613 independent replay. Arguments: input directory and scorer --details output."""

import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rdata

dev = {"199": "199a 199b 199c", "182": "182a 182b", "186": "186a 186b"}
test = {"241": "241a 241b", "245": "244a 245a", "255": "255b 255c", "259": "259a 259b"}
M = 60_000


def read(root, groups):
    later = groups is test
    path = root / ("Supplementary_data.Rdata" if later else "Manuscript_mtab_etab.Rd")
    digest = (
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
        if later
        else "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    )
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    src = rdata.read_rda(path)
    d = src["mtab"]
    if later:
        cols = ["ind", "datetime", "depth_first", "fluken", "BUZZ_pres"]
        ok = np.asarray(src["fitBool_baseline"]).ravel()
    else:
        cols = ["Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
        ok = d.Session.eq("Baseline").fillna(False)
    data = {tag: {} for tags in groups.values() for tag in tags.split()}
    for (loc, full, utc, z, s, y), active in zip(d[cols].itertuples(name=None), ok, strict=True):
        tag = full[-4:]
        if tag in data:
            t = round(utc * 1000)
            assert t % 100 == 0 and abs(t - utc * 1000) < 0.01 and t not in data[tag]
            mark = int(y > 0) if math.isfinite(y) else None
            data[tag][t] = (int(loc), z, s, mark, active)
    hist = defaultdict(dict)
    for tag, table in data.items():
        assert len(table) == 1 + (max(table) - min(table)) // M and len({t % M for t in table}) == 1
        for t, (_, depth, _, _, _) in table.items():
            if t - 5 * M not in table:
                continue
            rows = [table[t - k * M] for k in range(5, 0, -1)]
            ids, z, s, y, base = zip(*rows)
            if not all(base) or None in y or not all(map(math.isfinite, (*s, *z, depth))):
                continue
            last = depth - z[-1]
            movement = sum(abs(a - b) for a, b in zip(z, z[1:] + (depth,)))
            feats = [depth, math.log1p(max(0, depth)), last, abs(last),
                     depth - z[0], movement, s[-1], sum(s) / 5]
            hist[tag][t] = feats, list(y), ids[-2:]
    out = {}
    for g, tags in groups.items():
        rows = out[g] = []
        phases = {a: min(data[a]) for a in tags.split()}
        for b in tags.split():
            for t, (bf, by, _) in sorted(hist[b].items()):
                if bf[0] < 20:
                    continue
                # A boundary lies at a fixed phase modulo 60 seconds.
                choices = []
                for a in tags.split():
                    if a == b:
                        continue
                    lag = M // 2 + (t - phases[a] - M // 2) % M
                    if t - lag in hist[a]:
                        choices.append((lag, a))
                if not choices:
                    continue
                lag, a = min(choices)
                af, ay, locs = hist[a][t - lag]
                if ay[-2] == ay[-1]:
                    continue
                rb, z, _, y, active = data[b][t]
                if not active or y is None:
                    continue
                e = bf + by + af + ay[:3] + [abs(af[0] - bf[0]), lag / 1000]
                rows.append(SimpleNamespace(
                    key=(a, *locs, b, rb), t=t, start=t-lag-2*M, stop=t+M, lag=lag/1000,
                    x=ay[-1], y=y, f=e, quiet=not any(by[-4:]), prior=by[0]))
    return out


def predict(tr, te, k, target):
    # Solve augmented weighted least squares via SVD.
    design = np.array([r.f[:k] for r in tr + te])
    n = len(tr)
    sd = np.std(design[:n], axis=0)
    X = np.c_[(design - design[:n].mean(axis=0)) / np.where(sd > 1.0e-10, sd, 1), np.ones(len(design))]
    y = np.array([getattr(r, target) for r in tr])
    w = np.zeros(k + 1)
    aug = np.eye(k, k + 1) * math.sqrt(10)
    for _ in range(60):
        eta = X[:n] @ w
        p = 0.5 + 0.5 * np.tanh(eta / 2)
        scale = np.sqrt(p * (1 - p))
        z = eta * scale + (y - p) / scale
        beta = np.linalg.lstsq(
            np.vstack([X[:n] * scale[:, None], aug]), np.r_[z, np.zeros(k)], rcond=None
        )[0]
        if max(abs(beta - w)) < 1e-12:
            break
        w = beta
    else:
        raise RuntimeError("No convergence")
    return 0.5 + 0.5 * np.tanh((X[n:] @ beta) / 2)


def bounds(rows):
    # Backward recursion at actual end and start times.
    edges = defaultdict(list)
    for r in rows:
        edges[r.start].append((r.stop, r.gain))
        edges.setdefault(r.stop, [])
    # Tied options partition the sets by first interval. Add sizes of
    # those families and total gains, weighting each schedule equally.
    best = {}
    state = (0, 0.0, 0.0, 1, 0.0)
    for t in sorted(edges, reverse=True):
        opts = [state]
        for end, gain in edges[t]:
            n, lo, hi, count, total = best[end]
            opts.append((n + 1, lo + gain, hi + gain, count, total + count * gain))
        n = max(o[0] for o in opts)
        _, lo, hi, count, total = zip(*(o for o in opts if o[0] == n))
        state = best[t] = n, min(lo), max(hi), sum(count), sum(total)
    return state


def shifts(held, gain):
    # Shift labels to the right by an offset per group, per replicate.
    blocks = defaultdict(list)
    for g, rows in held.items():
        for r in rows:
            blocks[g, r.key[0], r.key[3], r.t // 1_800_000].append(r)
    rng = np.random.default_rng(701)
    null = np.zeros(999)
    # The scorer visits deployments in plan order, sorting blocks within each.
    for key in sorted(blocks, key=lambda k: (list(held).index(k[0]), *k[1:])):
        rs = blocks[key]
        rs.sort(key=lambda r: r.t)
        k = len(rs)
        roll = rng.integers(0, k, size=999)
        x, p, q, y = np.array([(r.x, r.p, r.q, r.y) for r in rs]).T
        x1 = x[(np.arange(k) - roll[:, None]) % k]
        pred = p + 0.5 * p * (1 - p) * (x1 - q)
        null += ((p - y) ** 2 - (pred - y) ** 2).sum(axis=1) / len(held[key[0]]) / len(held)
    return sum(null >= gain)


def replay(tr, rows):
    own = predict(tr, rows, 13, "y")
    p = predict(tr, rows, 26, "y")
    q = predict(tr, rows, 26, "x")
    for r, solo, base, prop in zip(rows, own, p, q, strict=True):
        new = base + 0.5 * base * (1 - base) * (r.x - prop)
        r.p, r.q = base, prop
        r.gain = (base - r.y) ** 2 - (new - r.y) ** 2
        r.values = [solo, base, prop, new, r.gain]


def run():
    root = Path(sys.argv[1])
    train, held = read(root, dev), read(root, test)
    controls = []
    expected, intervals, sets = {}, {}, {}
    for line in Path(sys.argv[2]).read_text().splitlines():
        data = line.split()
        if line.startswith("row "):
            key = tuple(data[1:12])
            assert key not in expected
            assert len(data) == 17
            expected[key] = np.array(data[12:], dtype=float)
        if line.startswith("saved vs own context "):
            controls.append(int(data[-1]))
        if line.startswith("largest sets "):
            sets[data[2]] = int(data[3]), float(data[5])
        if line.startswith("disjoint ") and data[1] != "range":
            intervals[data[1]] = tuple(map(float, data[2:5]))
    for groups, control in zip((train, held), controls, strict=True):
        gains = []
        errors = []
        for g, rows in groups.items():
            tr = [r for k, batch in train.items() if k != g for r in batch]
            replay(tr, rows)
            for r in rows:
                order = "01" if r.x else "10"
                key = tuple(map(str, (g, *r.key, r.lag, order, r.y, r.prior, int(r.quiet))))
                errors.append(np.max(np.abs(expected.pop(key) - r.values)))
            n, lo, hi, count, total = bounds(rows)
            assert count == sets[g][0]
            avg = total / count / n
            np.testing.assert_allclose(
                [n, lo / n, hi / n, avg], [*intervals[g], sets[g][1]], rtol=0, atol=1.0e-12
            )
            gains.append(np.mean([r.gain for r in rows]))
            print(g, len(rows), "gain", gains[-1], "maximum size", n, "sets", count, "mean", avg)
        error = np.max(errors)
        assert error < 1.e-12
        gain = np.mean(gains)
        assert shifts(groups, gain) == control
        print("rows", len(errors), "maximum difference", error, "equal gain", gain, "controls", control)
    assert not expected


if __name__ == "__main__":
    run()
