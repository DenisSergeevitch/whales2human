"""Post-hoc 13-date variant of run.py. Keep the 14-date replay frozen."""

import os

for k in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
    os.environ[k] = "1"
import sys, csv, hashlib, collections as co
from pathlib import Path
from decimal import Decimal as D
import numpy as np
from scipy.special import log_softmax
from scipy.optimize import minimize

mode = sys.argv[2] if len(sys.argv) > 2 else "output"
if mode not in {"output", "motion", "retrospective", "strict"}:
    raise ValueError(mode)
version = sys.argv[3]
assert version in ("S19", "S01", "S19rec", "S01mask")
out = Path(version) / mode
out.mkdir(parents=True, exist_ok=True)


def load(name, h):
    p = Path(sys.argv[1]) / name
    assert hashlib.sha256(p.read_bytes()).hexdigest() == h
    return list(csv.DictReader(p.read_text(encoding="utf-8-sig").splitlines()))


raw = load(
    "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
)
sec = co.defaultdict(set)
for r in load(
    "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
):
    if r["REC"].startswith("sw061b"):
        sec[D(r["TsTo"])].add(r["REC"])
tags = "106a 114b 119a 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split()
dates = "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13".split()
tags.remove("103a")
dates.remove("2016-04-12")
dia = load(
    "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
)


def key(r):
    return r["Tag"], D(r["TsTo"])


lookup = {}
for r in raw:
    if r["REC"] == "sw061b00":
        (r["REC"],) = sec[D(r["TsTo"])]
    lookup.setdefault(key(r), []).append(r)
for r in dia:
    r["Tag"] = r["REC"][:6]
    if r["Tag"] == "sw133a":
        r["TsTo"] = str(D(r["TsTo"]) - D("7446.3355"))
    r["Focal"] = "1.0" if r["Whale"] == "1" else "0.0"
    r["Bout"] = "rec"
for tag in tags:
    a = [key(r)[1] for r in raw if r["Tag"] == "sw" + tag and r["Focal"] == "1.0"]
    b = [key(r)[1] for r in dia if r["Tag"] == "sw" + tag and r["Whale"] == "1"]
    hits = [(i, j) for i in a for j in b if abs(i - j) <= D(".001")]
    assert (
        len(hits)
        == len(set(i for i, j in hits))
        == len(set(j for i, j in hits))
        == len(a)
    )
    assert all(i == j for i, j in hits)
    print(tag, len(a), len(b), len(hits), len(a) - len(hits), len(b) - len(hits))
if version.startswith("S01"):
    raw = dia
    if version == "S01mask":
        for r in raw:
            if r["Whale"] != "1" and not any(
                q["Focal"] == "0.0" for q in lookup.get(key(r), [])
            ):
                r["Focal"] = ""
if version == "S19rec":
    for r in raw:
        r["Bout"] = "rec"
flags = dict(zip(tags, [30655, 23390, 33470, 26830, 35600, 34260, 32485]))
import json
from scipy.io import loadmat

depth = {}
if mode != "output":
    cfg = json.load(Path(__file__).with_name("faults.json").open())
    for tag in tags:
        file = next(
            f
            for f in json.load(Path(__file__).with_name("cat.json").open())
            if f["filename"][5:9] == tag and f["filename"].endswith(".mat")
        )
        path = Path(sys.argv[1]) / file["filename"]
        assert (
            hashlib.sha256(path.read_bytes()).hexdigest()
            == file["content_details"]["sha256_hash"]
        )
        mat = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        key = path.name[:9]
        flags[tag] = min(flags.get(tag, 10**8), cfg["END"][key] + 30)
        depth[tag] = mat["p"], float(mat["fs"]), cfg["FAULTS"].get(key, [])
groups = co.defaultdict(list)
focal = co.defaultdict(list)
bad = set()
R = co.namedtuple("R", "id tag rec bout role b n t marks")
rows = {}
for i, r in enumerate(raw, 2):
    tag = r["Tag"][2:]
    t = D(r["TsTo"])
    n = int(r["nClicks"])
    rec = r["REC"]
    if rec == "sw061b00":
        (rec,) = sec[t]
    marks = [t]
    for k in range(1, min(n, 41)):
        x = D(r.get("ICI" + str(k)) or "0")
        if x <= 0:
            break
        marks.append(marks[-1] + x)
    v = R(i, tag, rec, r["Bout"], r["Whale"], r["Focal"] == "1.0", n, t, marks)
    rows[i] = v
    if v.b:
        focal[tag[:3], n].append(v)
    if tag in tags and r["Focal"] in ("1.0", "0.0"):
        groups[tag, rec, v.bout].append(v)
for x in load(
    "pairs.csv", "35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128"
):
    if x["table"] == ("dialogues" if version.startswith("S01") else "S19A"):
        a, b = int(x["line"]), int(x["other_line"])
        if rows[a].b and rows[b].b:
            bad.update([a, b])


def gaps(m):
    return [b - a for a, b in zip(m, m[1:])]


for g in focal.values():
    for a in g:
        for b in g:
            if (
                a.tag != b.tag
                and len(a.marks) == len(b.marks) == a.n
                and all(
                    abs(x - y) < D(".002") for x, y in zip(gaps(a.marks), gaps(b.marks))
                )
            ):
                bad.update([a.id, b.id])


def visible(r, t):
    return [x for x in r.marks if x < t]


def valid(m):
    return len(m) >= 3 and min(gaps(m)) >= D(".015")


def shape(m):
    z = np.zeros(40)
    z[: len(m) - 1] = np.array(gaps(m), float) / float(m[-1] - m[0])
    return z


def build(guard=".35", lag="0", full=False, isolated=False):
    reasons = co.Counter()
    result = []
    for (tag, rec, bout), g in groups.items():
        g = sorted(g, key=lambda r: (r.t, r.id))
        for q in g:
            if not q.b or q.n < 3:
                continue
            t = q.t - D(lag)
            if q.t >= flags.get(tag, 10**8) - 30:
                reasons["flag"] += 1
                continue
            if q.id in bad or sum(r.b and r.t == q.t for r in g) > 1:
                reasons["credit/tie"] += 1
                continue
            own = [v for v in g if v.b and v.t < t][-2:]
            if any(v.id in bad for v in own):
                reasons["history"] += 1
                continue
            prev = [visible(r, t) for r in own[::-1]]
            hist = []
            for m in prev:
                hist.extend(
                    [
                        len(m),
                        float((m[-1] - m[0]) / max(len(m) - 1, 1)),
                        float(q.t - m[-1]),
                        0,
                    ]
                )
            hist.extend([0, 0, 0, 1] * (2 - len(prev)))
            if depth:
                data, fs, faults = depth[tag]

                def pressure(at):
                    j = int(np.ceil(at * fs))
                    assert (
                        j >= 5
                        and j <= len(data)
                        and not any(l < at and h >= (j - 5) / fs for l, h in faults)
                    )
                    return float(np.median(data[j - 5 : j]))

                z0 = pressure(float(t) - 1)
                hist.extend([z0, (z0 - pressure(float(t) - 6)) / 5])
            cues = []
            for a in g:
                if a.b or a.t >= t or (mode != "strict" and a.id in (52, 129)):
                    continue
                m = visible(a, t)
                if (mode != "strict" and not valid(m)) or (full and len(m) != a.n):
                    continue
                if D(guard) <= t - m[-1] and q.t - m[-1] <= 5:
                    cues.append((m[-1], a.id, m))
            if not cues:
                reasons["no usable A"] += 1
                continue
            end, i, m = max(cues)
            a = rows[i]
            d = end - a.t
            if not valid(m) or i in (52, 129):
                reasons["rejected latest"] += 1
                continue
            overlap = any(
                r.id != i
                and r.t < t
                and r.marks[-1] >= a.t
                and (r.t <= end or r.marks[-1] >= t)
                for r in g
            )
            if isolated and (overlap or any(p[-1] >= a.t for p in prev)):
                reasons["overlap"] += 1
                continue
            donors = []
            for r in g:
                if r.b or r.role != a.role or r.t >= a.t or r.id in (52, 129):
                    continue
                u = visible(r, t)
                if (
                    (mode != "strict" or len(u) == r.n)
                    and valid(u)
                    and u[-1] < a.t
                    and len(u) == len(m)
                    and abs(u[-1] - u[0] - d) <= d / 10
                    and t - u[-1] >= D(guard)
                ):
                    donors.append((r.id, shape(u)))
            result.append(
                dict(
                    day=tags.index(tag),
                    tag=tag,
                    rec=rec,
                    bout=bout,
                    A=i,
                    B=q.id,
                    role=a.role,
                    start=float(a.t),
                    end=float(end),
                    t=float(q.t),
                    pause=float(q.t - end),
                    n=len(m),
                    y=min(q.n, 6),
                    partial=int(len(m) != a.n),
                    overlap=int(overlap),
                    k=len(donors),
                    x=hist + [len(m), float(d), float(q.t - end)],
                    z=shape(m),
                    donors=donors,
                )
            )
    return result, reasons


def model(X, y, tr, C=0.1, alpha=None):
    mu = X[tr].mean(0)
    sd = X[tr].std(0)
    keep = sd > 1e-10
    Z = (X[:, keep] - mu[keep]) / sd[keep]
    Z = np.c_[np.ones(len(X)), Z]
    if alpha is not None:
        Z[:, 1:][:, np.flatnonzero(keep) >= X.shape[1] - 40] *= alpha
    U = Z[tr]
    Y = np.eye(4)[y[tr]]
    reg = np.full((Z.shape[1], 1), 1 / C)
    reg[0] = 0.01

    def f(v):
        w = v.reshape(-1, 4)
        lp = log_softmax(U @ w, axis=1)
        return (
            -(Y * lp).sum() + 0.5 * (reg * w * w).sum(),
            (U.T @ (np.exp(lp) - Y) + reg * w).ravel(),
        )

    fit = minimize(
        f,
        np.zeros(4 * Z.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-11, "maxiter": 500},
    )
    assert fit.success, fit.message
    return mu, sd, keep, Z, fit.x.reshape(-1, 4)


def predict(X, y, day, C=0.1):
    prob = np.zeros((len(y), 4))
    for test in np.unique(day):
        tr = day != test
        _, _, _, Z, W = model(X, y, tr, C)
        prob[~tr] = log_softmax(Z[~tr] @ W, axis=1) / np.log(2)
    return prob[np.arange(len(y)), y]


def fit(r, C=0.1):
    x = np.array([v["x"] for v in r])
    z = np.array([v["z"] for v in r])
    day = np.array([v["day"] for v in r])
    y = np.array([v["y"] - 3 for v in r])
    flat = (z > 0) / (x[:, [-3]] - 1)
    return [
        predict(m, y, day, C) for m in (x[:, :-3], x, np.c_[x, z], np.c_[x, flat])
    ], day


def ci(g, d):
    ids = np.unique(d)
    sums = np.array([g[d == i].sum() for i in ids])
    n = np.array([(d == i).sum() for i in ids])
    b = np.random.default_rng(4241).integers(len(ids), size=(10000, len(ids)))
    return [g.mean(), *np.percentile(sums[b].sum(1) / n[b].sum(1), [2.5, 97.5])]


def show(name, r, C=0.1):
    (a, b, c, h), d = fit(r, C)
    print(
        name,
        len(r),
        len(set(d)),
        len(set(v["A"] for v in r)),
        sum(v["partial"] for v in r),
        sum(v["overlap"] for v in r),
        *[np.round(ci(g, d), 5) for g in (b - a, c - b, c - h)],
        flush=True
    )
    return a, b, c, h, d


r, why = build(guard="0", full=True) if mode in ("retrospective", "strict") else build()
if len(sys.argv) > 4:
    import json

    keys = set(map(tuple, json.loads(Path(sys.argv[4]).read_text())))
    r = [v for v in r if (v["tag"], v["start"], v["t"]) in keys]
    out = out / ("same" if sys.argv[4] == "same.json" else "common")
    out.mkdir(exist_ok=True)
print(why, co.Counter(v["y"] for v in r), len(groups))
a, b, c, h, d = show("main", r)
for i, v in enumerate(r):
    for key, p in zip(
        ["p0", "p1", "p2", "pflat", "g10", "g21"],
        [2**a, 2**b, 2**c, 2**h, b - a, c - b],
    ):
        v[key] = p[i]


def save(name, items):
    with open(out / name, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(
            f,
            [k for k in items[0] if k not in ["x", "z", "donors"]],
            extrasaction="ignore",
        )
        w.writeheader()
        w.writerows(items)


save("cases.csv", r)
stats = []
for key, idx in [(label, d == j) for j, label in enumerate(dates)] + [
    (
        str(lo) + "-" + str(hi),
        np.array([lo <= v["pause"] and (v["pause"] < hi or hi == 5) for v in r]),
    )
    for lo, hi in [(0, 0.5), (0.5, 1), (1, 2), (2, 5)]
]:
    if not idx.any():
        print(key, 0)
        continue
    rr = [v for v, k in zip(r, idx) if k]
    stats.append(
        dict(
            group=key,
            N=len(rr),
            A=len(set(v["A"] for v in rr)),
            days=len(set(d[idx])),
            replace=sum(v["k"] > 0 for v in rr),
            **{
                s: t
                for name, g in [("10", b - a), ("21", c - b)]
                for s, t in zip(
                    ["g" + name, "low" + name, "high" + name], ci(g[idx], d[idx])
                )
            }
        )
    )
save("groups.csv", stats)

if mode != "motion" or version not in ("S19", "S01") or len(sys.argv) > 4:
    sys.exit(0)
if version == "S19":

    import pandas as pd

    (i,) = [j for j, v in enumerate(r) if v["B"] == 3230]
    X = np.array([v["x"] for v in r])
    R = np.array([v["z"] for v in r])
    Y = np.array([v["y"] - 3 for v in r])
    day = np.array([v["day"] for v in r])
    tr = day != 0
    orig = next(q for q in csv.DictReader(open(out / "cases.csv")) if q["B"] == "3230")
    names = [
        "B1_count",
        "B1_mean_gap",
        "B1_age",
        "B1_missing",
        "B2_count",
        "B2_mean_gap",
        "B2_age",
        "B2_missing",
        "depth",
        "vertical_speed",
        "A_count",
        "A_duration",
        "A_age",
    ] + ["ICI" + str(k) for k in range(1, 41)]
    M = np.c_[X, R]
    df = pd.DataFrame(
        dict(
            raw=M[i],
            nonzero=(M[tr] != 0).sum(0),
            train_max=M[tr].max(0),
            mean=M[tr].mean(0),
            sd=M[tr].std(0),
        ),
        index=names,
    )
    df.loc["intercept"] = [1, tr.sum(), 1, 1, 0]
    print(tr.sum(), M[tr, 10].max())
    for k, m in enumerate([X, M], 1):
        mu, sd, keep, Z, W = model(m, Y, tr)
        p = np.exp(log_softmax(Z[i] @ W))
        print(k, p)
        assert abs(p[3] - float(orig["p" + str(k)])) < 1e-10
        assert np.argmax(p[:3]) == 2
        cols = ["intercept"] + list(np.array(names[: len(keep)])[keep])
        df.loc[cols, "z"] = Z[i]
        df.loc[cols, "weight" + str(k)] = W[:, 3] - W[:, 2]
        df.loc[cols, "M" + str(k)] = Z[i] * (W[:, 3] - W[:, 2])
        assert np.isclose(df["M" + str(k)].sum(), np.log(p[3] / p[2]))
    df["delta"] = df.M2.fillna(0) - df.M1.fillna(0)
    df.to_csv("logits.csv")
    print(
        df.loc[
            ["intercept", "A_count", "A_duration"] + names[13:36],
            ["nonzero", "raw", "train_max", "z", "M2", "delta"],
        ].round(4)
    )
    print(df[["M1", "M2", "delta"]].sum(), df.iloc[13:53].M2.sum())
    print(
        [
            (v["tag"], v["A"], v["B"], v["n"], v["y"])
            for v in r
            if v["day"] and v["n"] >= 23
        ][:12]
    )
    for ids in [[22], [9], [9, 16], [9, 16, 22]]:
        z = Z[i].copy()
        for j in ids:
            z[cols.index("ICI" + str(j))] = 0
        p = np.exp(log_softmax(z @ W))[3]
        print(ids, p, np.log2(p / float(orig["p1"])))
    print(df.raw[["ICI9", "ICI16"]] * M[i, 11])
    u = [D(dia[j - 2]["TsTo"]) for j in (3132, 3134, 3135)]
    print(
        "boundary differences",
        [float(t - rows[3228].marks[j]) for t, j in zip(u, [0, 9, 16])],
    )

x = np.array([v["x"] for v in r])
z = np.array([v["z"] for v in r])
d = np.array([v["day"] for v in r])
y = np.array([v["y"] - 3 for v in r])
n = np.array([v["n"] for v in r])
f = np.zeros_like(z)
for i, k in enumerate(n):
    f[i, : k - 1] = 1 / (k - 1)
assert np.array_equal(f, (z > 0) / (x[:, [-3]] - 1))
b, c, h = [predict(m, y, d, 0.1) for m in (x, np.c_[x, z], np.c_[x, f])]
saved = list(csv.DictReader(open(out / "cases.csv")))
assert len(saved) == len(r)
for i, v in enumerate(saved):
    assert int(v["B"]) == r[i]["B"]
    np.testing.assert_allclose(
        [b[i], c[i], h[i]],
        np.log2([float(v[k]) for k in ("p1", "p2", "pflat")]),
        atol=1e-8,
        rtol=0,
    )
ep = np.array([v["tag"] == "106a" and v["t"] == 10013.6878 for v in r])
assert ep.sum() == 1
dev = z - f
assert np.all(dev[f == 0] == 0) and np.allclose(dev.sum(1), 0)
plus = predict(np.c_[x, f, dev], y, d, 0.1)
g = plus - h
print(version, "episode", g[ep], 2 ** plus[ep])

for label, mask in [("all", d >= 0), ("omit", ~ep)]:
    for name, w in [
        ("metro-M1", h - b),
        ("real-metro", c - h),
        ("combo-metro", plus - h),
    ]:
        print(label, name, ci(w[mask], d[mask]))
from functools import lru_cache

grid = [0, 0.03, 0.1, 0.3, 1]
base = np.c_[x, f]
dev = z - f
assert dev.shape[1] == 40 and (dev[f == 0] == 0).all()
X = np.c_[base, dev]
# Extract identical optimizer. Scale after fitting the training-only transform.


def one(m, tr, alpha):
    _, _, _, Z, W = model(m, y, tr, alpha=alpha if m is X else None)
    return log_softmax(Z @ W, axis=1) / np.log(2)


errors = []


@lru_cache(None)
def inner(excluded):
    tr = ~np.isin(d, excluded)
    ref = one(base, tr, 0)
    zero = one(X, tr, 0)
    err = np.max(abs(2 ** zero[~tr] - 2 ** ref[~tr]))
    errors.append(err)
    assert err < 1e-5, err
    # Drop identically zero columns for exact numerical equivalence.
    return np.array(
        [p[np.arange(len(y)), y] for p in [ref] + [one(X, tr, a) for a in grid[1:]]]
    )


old = predict(base, y, d)
gain = np.zeros(len(y))
with open(version + "-nested.csv", "w") as stream:
    w = csv.writer(stream)
    w.writerow(
        ["date", "N", "alpha", "gain_bits", "metro_loss", "chosen_loss"]
        + ["inner_loss_" + str(a) for a in grid]
    )
    for j, date in enumerate(dates):
        test = d == j
        loss = np.zeros(len(grid))
        for k in range(13):
            if k != j:
                loss -= inner(tuple(sorted([j, k])))[:, d == k].sum(1)
        loss /= (~test).sum()
        idx = loss.argmin()
        p = inner((j,))[:, test]
        np.testing.assert_allclose(p[0], old[test], atol=1e-10)
        gain[test] = p[idx] - p[0]
        w.writerow(
            [
                date,
                test.sum(),
                grid[idx],
                gain[test].mean(),
                -p[0].mean(),
                -p[idx].mean(),
                *loss,
            ]
        )
print(version, ci(gain, d), len(errors), max(errors))

print(
    "March 2, other dates, total bits",
    gain[d == 3].sum(),
    gain[d != 3].sum(),
    gain.sum(),
)
