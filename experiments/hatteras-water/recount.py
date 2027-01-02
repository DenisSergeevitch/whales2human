"""Second count for hatteras-water/plan.md, written without sight of the first program.  python recount.py REPO_ROOT [looks]"""
import csv, datetime as dt, gzip, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "experiments/place-hour"))
from years import widening

NAMES = ["HAT2017-509", "HAT2018-381", "HAT2018-501", "HAT2019-378"]
EPOCH = dt.datetime(2017, 1, 1)
DRAWS = 4000


def rows(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else open(path) as f:
        yield from csv.DictReader(f)


def water():
    W = {}
    for x in rows(ROOT / "experiments/hatteras-water/mooring.csv.gz"):
        if x["a6_mean_east"] and x["a6_mean_north"]:
            h = dt.datetime.strptime(x["hour"], "%Y-%m-%dT%H") - EPOCH
            W[round(h.total_seconds() / 3600)] = float(x["a6_mean_east"]), float(x["a6_mean_north"])
    G = np.full((max(W) + 3000, 2), np.nan)
    for h, v in W.items():
        G[h] = v
    return G


def whales():
    base = ROOT / "experiments/whale-minutes"
    north = {x["recorder"]: float(x["north"]) for x in rows(base / "recorders.csv") if x["recorder"] in NAMES}
    other = {(x["recorder"], x["day"]) for x in rows(base / "days.csv") if x["kind"] == "other"}
    out = []
    for name in NAMES:
        bad = {x["recording"] for x in rows(base / f"recordings/{name}.csv.gz") if x["fit"] and float(x["fit"]) < 70}
        T = defaultdict(list)
        for x in rows(base / f"minutes/{name}.csv.gz"):
            if x["bearing"]:
                T[x["recording"], int(x["whale"])].append((int(x["minute"]), float(x["bearing"])))
        for (rec, i), L in sorted(T.items()):
            if len(L) < 4 or rec in bad or (name, rec[:8]) in other:
                continue
            m, b = np.array(sorted(L)).T
            b = np.degrees(np.unwrap(np.radians(b))) - north[name]          # clockwise from true north
            c = m - m.mean()
            sxx = c @ c
            slope = c @ b / sxx
            s2 = ((b - b.mean() - slope * c) ** 2).sum() / (len(m) - 2)
            t = (dt.datetime.strptime(rec, "%Y%m%dT%H%M%SZ") - EPOCH).total_seconds() / 3600 + (m.mean() + 0.5) / 60
            out.append(dict(name=name, rec=(name, rec), day=dt.date(int(rec[:4]), int(rec[4:6]), int(rec[6:8])), hour=t, b=b.mean(),
                            slope=slope, z=slope / np.sqrt(max(s2, 0.25) / sxx), ends=(b[-1] - b[0]) / (m[-1] - m[0]), n=len(m)))
    return out


def encounters(days):
    u = sorted(set(days))
    n = np.cumsum([0] + [(b - a).days > 2 for a, b in zip(u, u[1:])])
    k = dict(zip(u, n))
    return np.array([k[d] for d in days])


def across(v, b):
    """part of the water that makes a compass bearing b grow: position is r(sin b, cos b), so along (cos b, -sin b)"""
    b = np.radians(b)
    return v[..., 0] * np.cos(b) - v[..., 1] * np.sin(b)


def score(d, u, w):
    ok = np.isfinite(u)
    return (w * d * u)[ok].sum() / (w * np.abs(d * u))[ok].sum()


def interval(d, u, w, e, seed=1):
    top, size = np.bincount(e, w * d * u), np.bincount(e, w * np.abs(d * u))
    top, size = top[size > 0], size[size > 0]
    v, n = top.sum() / size.sum(), len(size)
    k = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=DRAWS)
    lo, hi = np.percentile((k @ top) / (k @ size), [2.5, 97.5])
    f = widening(size)
    return v, v - f * (v - lo), v + f * (hi - v), lo, hi, f


X, W = whales(), water()
name = np.array([x["name"] for x in X])
hour, b, n = (np.array([x[k] for x in X]) for k in ("hour", "b", "n"))
e = encounters([x["day"] for x in X])
many = Counter(x["rec"] for x in X)
w = np.array([many[x["rec"]] ** -0.5 for x in X])
d = np.clip([x["z"] for x in X], -3, 3)
near = np.rint(hour).astype(int)
u = across(W[near], b)
print(f"{len(X)} whales, {len(many)} recordings, {e.max() + 1} encounters; without water: {np.isnan(u).sum()}")
for q in NAMES:
    print(f"  {q}: {(name == q).sum()} whales")

v, lo, hi, l0, h0, f = interval(d, u, w, e)
size = np.bincount(e, w * np.abs(d * u))
print(f"planned score {v:+.3f}, widened {lo:+.3f} to {hi:+.3f} (raw {l0:+.3f} to {h0:+.3f}, factor {f:.2f}); worth {size.sum() ** 2 / (size ** 2).sum():.1f} equal encounters, heaviest {size.max() / size.sum():.0%}")

S = np.r_[-1440:-119, 120:1441]
have = np.array([np.isfinite(W[near + s, 0]).mean() for s in S])
S = np.sort(np.random.default_rng(2).choice(S, 2000, replace=False))
other = np.array([score(d, across(W[near + s], b), w) for s in S])
print(f"water of other times: middle {np.median(other):+.3f}, 95% point {np.percentile(other, 95):+.3f}, 5% point {np.percentile(other, 5):+.3f}, beaten {np.mean(other < v):.1%}; least share of whales with water {have.min():.0%}")
if lo > 0 and v > np.percentile(other, 95):
    print("verdict: WITH THE WATER" + (", but not the main cause" if hi < 0.40 else ""))
elif -0.40 < lo and hi < 0.40:
    print("verdict: NOT THE MAIN CAUSE")
else:
    print("verdict: " + ("AGAINST THE WATER" if hi < 0 and lo < -0.40 else "UNDECIDED"))

if len(sys.argv) < 3:
    sys.exit()


def show(text, d, u, w=w, m=slice(None)):
    v, lo, hi, *_ = interval(d[m], u[m], w[m], np.unique(e[m], return_inverse=True)[1])
    print(f"  {text:<44}{v:+.3f}  widened {lo:+.3f} to {hi:+.3f}")


print("\nchecks of unclear words in the plan")
show("hour in which the middle lies, not nearest", d, across(W[np.floor(hour).astype(int)], b))
show("each recording counts once (1/n)", d, u, w**2)
show("each whale counts once", d, u, w**0)
seeds = np.array([interval(d, u, w, e, s)[1:3] for s in range(10, 20)])
print(f"  ten other seeds: lower end {seeds[:, 0].min():+.3f} to {seeds[:, 0].max():+.3f}, upper end {seeds[:, 1].min():+.3f} to {seeds[:, 1].max():+.3f}")

print("\nlook 1: bearings turned or mirrored")
turn = np.arange(0, 360, 5)
straight = np.array([score(d, across(W[near], b + a), w) for a in turn])
mirror = np.array([score(-d, across(W[near], a - b), w) for a in turn])
for a in (-20, -10, -5, 5, 10, 20):
    show(f"north wrong by {a:+d}", d, across(W[near], b + a))
print(f"  all turns: {straight.min():+.3f} at {turn[straight.argmin()]}, {straight.max():+.3f} at {turn[straight.argmax()]}")
show("mirrored, north kept", -d, across(W[near], -b))
print(f"  mirrored, all turns: {mirror.min():+.3f} at {turn[mirror.argmin()]}, {mirror.max():+.3f} at {turn[mirror.argmax()]}")
for q in NAMES:
    s = np.where(name == q, -1, 1)
    show(f"only {q} mirrored, north kept", s * d, across(W[near], s * b))

print("\nlook 2: other measures of the drift")
slope, ends = (np.array([x[k] for x in X]) for k in ("slope", "ends"))
show("only its side", np.sign(slope), u)
show("degrees a minute, not cut", slope, u)
show("last less first bearing, a minute", ends, u)
show("only drifts of 2 errors or more", d, u, m=np.abs(d) >= 2)

print("\nlook 3: other intervals")
top, size = np.bincount(e, w * d * u), np.bincount(e, w * np.abs(d * u))
g = len(top)
J = (top.sum() - top) / (size.sum() - size)
se = np.sqrt((g - 1) / g * ((J - J.mean()) ** 2).sum())
print(f"  one encounter out at a time: standard error {se:.3f}, 95% with t of 17 degrees {v - 2.11 * se:+.3f} to {v + 2.11 * se:+.3f}")
rng = np.random.default_rng(3)
flip = rng.choice([-1, 1], size=(20000, g)) @ top / size.sum()
print(f"  sides of whole encounters drawn: as far from 0 in {np.mean(np.abs(flip) >= abs(v)):.1%}")
own = np.array([score(d, across(W[near + rng.choice(S, g)[e]], b), w) for _ in range(4000)])
print(f"  each encounter with water of its own other time: middle {np.median(own):+.3f}, 95% {np.percentile(own, 2.5):+.3f} to {np.percentile(own, 97.5):+.3f}; as low as the score {np.mean(own <= v):.1%}")

print("\nlook 4: what carries it")
for q in NAMES:
    show(f"{q} alone", d, u, m=name == q)
    show(f"without {q}", d, u, m=name != q)
k = size.argsort()[::-1][:5]
for i in k:
    days = sorted({x["day"] for x, j in zip(X, e) if j == i})
    print(f"  encounter {days[0]} to {days[-1]}: {np.sum(e == i)} whales, {size[i] / size.sum():.0%} of the size, own score {top[i] / size[i]:+.2f}, without it {J[i]:+.3f}")
print(f"  without any one encounter: {J.min():+.3f} to {J.max():+.3f}")
show("without the heaviest", d, u, m=e != k[0])
