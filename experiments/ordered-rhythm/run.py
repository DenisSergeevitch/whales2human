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
out = Path(mode)
out.mkdir(exist_ok=True)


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
        x = D(r["ICI" + str(k)] or "0")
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
    if x["table"] == "S19A":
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
            if not q.b:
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


def predict(X, y, day, C=0.1):
    prob = np.zeros((len(y), 4))
    for test in np.unique(day):
        tr = day != test
        mu = X[tr].mean(0)
        sd = X[tr].std(0)
        keep = sd > 1e-10
        Z = (X[:, keep] - mu[keep]) / sd[keep]
        Z = np.c_[np.ones(len(X)), Z]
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
        prob[~tr] = log_softmax(Z[~tr] @ fit.x.reshape(-1, 4), axis=1) / np.log(2)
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
for name, opt in (
    []
    if mode == "strict"
    else [
        ("guard20", dict(guard=".20")),
        ("guard50", dict(guard=".50")),
        ("lag10", dict(lag=".010")),
        ("complete", dict(guard="0", full=True)),
        ("isolated", dict(guard="0", full=True, isolated=True)),
    ]
):
    rr, why = build(**opt)
    show(name, rr)
    if name == "complete":
        save("complete.csv", rr)
for drop in ["106a", "061b"]:
    show("omit" + drop, [e for e in r if e["tag"] != drop])
for C in [0.01, 1]:
    show(str(C), r, C)
s = [v for v in r if v["k"]]
u, v, w, _, days = show("matched", s)
x = np.array([e["x"] for e in s])
y = np.array([e["y"] - 3 for e in s])
rng = np.random.default_rng(4242)
sim = []
for _ in range(200):
    choice = {}
    z = []
    for e in s:
        key = (e["A"], e["n"])
        if key not in choice:
            choice[key] = rng.integers(len(e["donors"]))
        z.append(e["donors"][choice[key]][1])
    sim.append(predict(np.c_[x, z], y, days) - v)
sim = np.array(sim)
null = sim.mean(1)
save(
    "matched.csv",
    [
        dict(
            B=e["B"],
            A=e["A"],
            tag=e["tag"],
            gain=w[i] - v[i],
            control=sim[:, i].mean(),
            donor_lines=" ".join(str(j) for j, _ in e["donors"]),
        )
        for i, e in enumerate(s)
    ],
)
print(
    "control",
    len(set(e["A"] for e in s)),
    sum(e["k"] > 1 for e in s),
    null.mean(),
    np.percentile(null, [2.5, 95, 97.5]),
    sum(null >= (w - v).mean()),
    ci(w - v - sim.mean(0), days),
)
np.savetxt(out / "substitution.csv", null, header="gain", comments="")
