"""Audit T-1286's direct update, then forecast first marked minutes."""
import csv
import hashlib
import runpy
import sys
import warnings
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np
import rdata

ROOT = Path(__file__).resolve().parents[1]
side = runpy.run_path(str(ROOT / "buzz-side/score.py"))
source = side["parent"]["source"]
fit, sigmoid = side["parent"]["fit"], side["logistic"]
REFERENCE = ROOT / "buzz-key/reference.csv"
STATES = ("unknown", "latest", "older", "clear")


def inputs(folder):
    tags = source["read"](folder, False)  # checks both original digests
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(folder / source["FILES"][1][0])["mtab"]
    assert hashlib.sha256(REFERENCE.read_bytes()).hexdigest() == (
        "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61")
    fixes = set()
    with REFERENCE.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["add_starts_per_row"]):
                for i in range(int(r["first_row"])-1, int(r["last_row"])):
                    assert m.ind.iloc[i] == r["deployment"] and m.BUZZ_pres.iloc[i] == 0
                    fixes.add(int(m.index[i]))
    assert len(fixes) == 257
    dropped = tags.copy()
    for name in ("244a", "255b"):
        t = tags[name]
        fix = np.isin(t.row, list(fixes))
        assert fix.sum() == {"244a": 140, "255b": 117}[name]
        tags[name] = replace(t, mark=np.where(fix, 1, t.mark))
        edges = np.diff(np.r_[False, ~(t.z < 15), False].astype(int))
        base = t.base.copy()
        for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
            if fix[start:stop].sum() >= 5:
                base[start:stop] = False
        dropped[name] = replace(t, base=base)
        print(name, "repaired", fix.sum(), "excluded baseline", (base != t.base).sum())
    return tags, dropped


def age(t, k):
    j = k-1
    while j >= 0 and t.z[j] >= 20:
        j -= 1
    return k-2-j if j >= 0 and np.isfinite(t.z[j]) else None


def issue(b, k, a, j, lag):
    h = side["history"](b, k-1)
    g = side["history"](a, j-1)
    if not h or not g or min(h[0], g[0]) < 20:
        return None
    u, v = age(b, k), age(a, j)
    if u is None:
        return "unknown", None
    span = slice(k-2-u, k-1)
    if not (b.base[span].all() and np.isfinite(b.mark[span]).all()):
        return "unknown", None
    if b.mark[span].any():
        return ("latest" if h[5] else "older"), None
    if v is None:
        return "clear", None
    x = (*h, np.log1p(u), *g[:5], g[7]-g[5]-g[6], abs(h[0]-g[0]), lag,
         np.log1p(v), abs(u-v))
    return "clear", (x, g[5], g[6], abs(lag-60*(u-v)) <= 60)


def cut(t, k):
    # Force a mark at the boundary, with no later record.
    return replace(t, mark=np.r_[t.mark[:k-1], 1], z=t.z[:k],
                   base=t.base[:k-1], stroke=t.stroke[:k-1])


def audit(tags, names, records, train=None):
    rows = {}
    runs, hit_runs = set(), set()
    counts, gain, lost = Counter(), Counter(), Counter()
    if train is not None:
        z, _ = side["forecast"](train, names, records)
        y = np.array([r[4] for r in records])
        losses = np.logaddexp(0., z*(1-2*y))
        print("original", names, "00/10/01/11", np.bincount((y @ [1, 2]).astype(int), minlength=4),
              "H D", losses[[0, 3]].mean((1, 2)))
    indices = [{int(r): i for i, r in enumerate(tags[n].row)} for n in names]
    for i, (_, keys, features, _, _, *_) in enumerate(records):
        for s in (0, 1):
            b, a = tags[names[s]], tags[names[1-s]]
            k, j = indices[s][keys[s]], indices[1-s][keys[1-s]]
            lag = features[s][-1]
            state, data = issue(b, k, a, j, lag)
            assert (state, data) == issue(cut(b, k), k, cut(a, j), j, lag)
            counts[state] += 1
            if train is not None:
                gain[state] += losses[0, i, s]-losses[3, i, s]
                if state == "clear":
                    counts["positive"] += int(b.mark[k])
                    if data is None:
                        counts["no A boundary"] += 1
                        counts["missing A and both marks"] += int(b.mark[k] == b.mark[k-1] == 1)
                    if b.mark[k] == b.mark[k-1] == 1 and not counts["also gap"]:
                        print("first gap example B", names[s], "gap/target R names",
                              *b.row[k-1:k+1], "A", names[1-s], "cue R name", a.row[j-2],
                              "cue", int(a.mark[j-2]))
                    counts["also gap"] += int(b.mark[k] == b.mark[k-1] == 1)
            if data is None:
                continue
            x, cue, stale, sync = data
            if not np.isfinite([b.mark[k-1], b.z[k]]).all():
                lost[cue] += 1
                continue
            target = int(b.mark[k] and not b.mark[k-1] and b.z[k] >= 20)
            run = (names[s], k-1-age(b, k))
            runs.add(run)
            if target:
                assert run not in hit_runs
                hit_runs.add(run)
            rows[names[s], keys[s], names[1-s]] = x, cue, target, stale, sync
    print(names, dict(counts), "entry", len(rows), "events", sum(d[2] for d in rows.values()),
          "B runs", len(runs), "lost at follow-up by X", dict(lost))
    savings = np.array([gain[s] for s in STATES])/(2*len(records))
    if train is not None:
        print("contributions", *STATES, savings)
    return rows, savings


def predict(train, rows):
    own = fit(train, rows, 9, 2)
    shared = fit(train, rows, 19, 2)
    increments = []
    for idx in (1, 3):
        q = sigmoid(fit(train, rows, 19, idx))
        x = np.array([r[idx] for r in rows.values()])
        increments.append(np.log(1.5)*(x-q))
    return np.array([own, shared, *(base+d for base in (shared, own) for d in increments)]).T


def run(tags, train, shift=0, nominal=None, detail=False):
    means, keys = [], set()
    support = True
    for names in side["LATE"].values():
        rows = (nominal[names] if nominal is not None else
                audit(tags, names, side["windows"](tags, names, shift))[0])
        keys.update(rows)
        if not rows:
            print(names, "no support")
            continue
        z = predict(train, rows)
        x, y, sync = (np.array([r[i] for r in rows.values()]) for i in (1, 2, 4))
        support &= len(set(y)) == len(set(x)) == 2
        loss = np.logaddexp(0., z*(1-2*y[:, None]))
        means.append(loss.mean(0))
        print(names, "entry n, X, Y, XY", len(x), x.sum(), y.sum(), x@y,
              "own shared latest stale direct direct-stale", means[-1],
              "miss", ((z >= 0) != y[:, None]).sum(0))
        if detail:
            for flag in (True, False):
                ix = sync == flag
                if ix.any():
                    print("sync", flag, ix.sum(), y[ix].sum(), loss[ix].mean(0))
            worst = np.argmax(loss[:, 2]-loss[:, 1])
            print("worst", list(rows)[worst], x[worst], y[worst], sigmoid(z[worst]))
    if len(means) == 4:
        m = np.mean(means, axis=0)
        g = np.subtract(*np.array(means).T[[1, 2]])
        d = np.subtract(*np.array(means).T[[0, 4]])
        stale = np.subtract(*np.array(means).T[[5, 4]])
        print("support", support, "means", m, "savings vs latest", m-m[2],
              "wins over shared", sum(g > 0), "omit", (g.sum()-g)/3)
        print("own - direct", d, "omit", (d.sum()-d)/3)
        print("direct stale - direct omit", (stale.sum()-stale)/3)
    return keys


def main(folder):
    tags, dropped = inputs(folder)
    early = [(n, side["windows"](tags, n)) for n in side["EARLY"].values()]
    original = side["design"](early)
    train = {}
    for n, records in early:
        train.update(audit(tags, n, records)[0])
    nominal, contributions = {}, []
    count = starts = 0
    for n in side["LATE"].values():
        records = side["windows"](tags, n)
        count += len(records)
        starts += sum(sum(r[4]) for r in records)
        nominal[n], c = audit(tags, n, records, original)
        contributions.append(c)
    c = np.mean(contributions, axis=0)
    print("replay", count, starts, c.sum(), c)
    print("omit contributions", (4*c-np.array(contributions))/3)
    assert (count, starts) == (1121, 1052) and abs(c.sum()-.004854) <= .000002
    assert {r[2] for r in train.values()} == {0, 1}
    keys = run(tags, train, nominal=nominal, detail=True)
    for data, shift in [(dropped, 0), (tags, -15), (tags, 15)]:
        print("challenge", "dropped" if not shift else shift)
        other = run(data, train, shift)
        print("B keys lost / added", len(keys-other), len(other-keys))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
