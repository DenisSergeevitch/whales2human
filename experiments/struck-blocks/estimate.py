"""Audit shared outcomes between two Gulf card panels, from derived tables only."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from pathlib import Path
import sys
import numpy as np

BASE = Path(sys.argv[1])
for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    body = (BASE / name).read_bytes()
    if name.endswith(".csv"):
        body = body.replace(b"\r\n", b"\n")
    assert hashlib.sha256(body).hexdigest() == digest, name


MENDED = Path(sys.argv[2]) if len(sys.argv) == 3 else None
OUT = set()
if MENDED:
    for name, pin in {
        "call-moments-mended.csv.gz": "d89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5",
        "pool-moments-mended.csv.gz": "2174e5c91d0c912387911a5e651fcb081cbd65234f371de2ae80490ab470c32f",
        "screen.csv": "5cc1bc4de52985cb88aafb053dfe278aaaaa101271d2b75116f3b0bce1a7e476",
    }.items():
        assert hashlib.sha256((MENDED / name).read_bytes()).hexdigest() == pin
    with (MENDED / "screen.csv").open() as handle:
        OUT = {int(r["block"]) for r in csv.DictReader(handle) if r["out"] == "1"}
    assert len(OUT) == 97
LINE, HALF = (65, 33) if MENDED else (30, 30)


def rows(f):
    if MENDED and f.endswith("-moments.csv.gz"):
        with gzip.open(MENDED / f.replace(".csv.gz", "-mended.csv.gz"), "rt") as handle:
            yield from csv.DictReader(handle)
        return
    with (gzip.open if f.endswith(".gz") else open)(BASE/f, "rt") as handle:
        yield from csv.DictReader(handle)


def pieces(key, count):
    for i in range(count):
        with gzip.open(BASE/"tables"/f"{key}-{i}.csv.gz", "rt") as handle:
            rd = csv.reader(handle)
            next(rd)
            yield from rd


features = "way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3".split()
place = {"dep03_s1":"S1m", "dep03_s3":"S3m", "dep04_s3":"S3m",
         "dep03_s9":"S9m", "dep04_s9":"S9m"}
votes = [{int(r["card"]):r["word"].strip() for r in rows(f"words_{v}.csv")} for v in "AB"]
assert all(set(v) == set(range(224)) and set(v.values()) == {"call", "not"} for v in votes)
marks = defaultdict(list)
for r in rows("cards-key.csv"):
    if r["what"] == "fresh":
        c = int(r["card"])
        count = sum(v[c] == "call" for v in votes)
        marks[int(r["block"])].append((float(r["at"]), "R?A"[count]))
assert len(marks) == 95 and sum(map(len, marks.values())) == 194
if MENDED:
    marks = {k: v for k, v in marks.items() if k not in OUT}
    print("retained blocks, cards", len(marks), sum(map(len, marks.values())))
first = {(k, a):min(t for t, b in z if a == b)
         for k, z in marks.items() for a in "AR" if any(b == a for _, b in z)}
if MENDED:
    print("first A and R", *(sum(a == x for k, a in first) for x in "AR"))
else:
    assert Counter(a for k, a in first) == {"A":66, "R":37}

# Decode all forward rows for selected blocks. A step is 15 s, a bin is four
# delay samples. Segment boundaries can occur in the middle of a unit.
units = {r["unit"]:r for r in rows("tables/units.csv.gz")}
wanted = {f"pool_{k}" for k in marks}
halves, ridges = defaultdict(list), defaultdict(list)
for u, c, loud, noise in pieces("halves", 2):
    if u:
        unit = u
    if unit in wanted:
        halves[unit].append((int(c), int(loud), float(noise or "nan")))
for u, b, dt, db, way, score in pieces("ridges", 4):
    if u:
        unit, forward, step, j = u, b == "0", 0, 0
    if forward and unit in wanted:
        step += int(dt)
        j = int(db) + (0 if int(dt) else j)
        assert int(score) >= 70
        ridges[unit].append((31.25+step*15, j, int(way)))


def sound(k, at):
    name = f"pool_{k}"
    info = units[name]
    dep, lo = info["recorder"], float(info["start"])
    c, loud, noise = np.array(halves[name]).T
    assert len(c) == int(info["halves"])
    h = lo + np.arange(len(c))*30
    t, j, w = np.asarray(ridges[name], float).reshape(-1, 3).T
    t += lo - at
    h -= at
    def net(mask):
        return np.sign(w[mask][abs(w[mask]) >= 3]).sum()/(mask.sum()+12)
    early = (t > -900) & (t <= -LINE)
    up = early & (w <= -3)
    later = (t > 360) & (t <= 1080)
    last3 = (h >= -180) & (h+30 <= -HALF)
    x = [net(early), net((t > -2190) & (t <= -900)),
         np.log1p(((t > -360) & (t <= -LINE)).sum()),
         np.log1p(((t > -720) & (t <= -360)).sum()),
         np.log1p((up & ((j+.5)*4000/(197368//4//12) <= 120)).sum()),
         np.log1p(loud[last3].sum()), np.log1p(c[(h >= -900) & (h+30 <= -180)].sum()),
         np.nanmedian(noise[last3])]
    return (place.get(dep, dep[6:8]), float(info["clock"])+at, int(up.sum() >= 4),
            np.asarray(x), net(later), set(np.flatnonzero(later)))


pool = [v for v in rows("pool-moments.csv.gz") if v["marked"] == "0"]
blocks = np.array([int(v["block"]) for v in pool])
clocks = np.array([float(v["clock"]) for v in pool])
places = np.array([v["place"] for v in pool])
ascending = np.array([int(v["ascent"]) for v in pool])
vec = lambda v: [float(v[f]) for f in features]
X = np.array([vec(v) for v in pool])
Y = np.array([float(v["after"]) for v in pool])
W = np.linalg.inv(np.cov(X.T)+1e-6*np.eye(len(features)))
names = np.unique(places)
M = np.column_stack([X, places[:, None] == names])
beta = np.linalg.solve(M.T@M+1e-3*np.eye(M.shape[1]), M.T@Y)
adjusted = Y - M@beta


def near(t, period, gap):
    delta = np.abs(t-clocks) % period
    return np.minimum(delta, period-delta) <= gap


def match(s):
    p, t, asc, x, y, _ = s
    ok = ((places == p) & (ascending == asc) & (clocks//86400 != t//86400)
          & near(t, 86400, 4*3600) & near(t, 365.25*86400, 60*86400))
    ix = np.flatnonzero(ok)
    v = X[ix]-x
    order = ix[np.argsort(np.einsum("ij,jk,ik->i", v, W, v), kind="stable")]
    chosen = {}
    for i in order:
        chosen.setdefault(blocks[i], i)
        if len(chosen) == 8:
            break
    if len(chosen) < 5:
        return None
    use = list(chosen.values())
    return int(t//86400), y - np.r_[x, names == p] @ beta - adjusted[use].mean(), y - Y[use].mean()


S = {(k, a):sound(k, t) for (k, a), t in sorted(first.items())}
test = [v for v in rows("call-moments.csv.gz") if v["kind"] == "fresh"]
assert len(test) == (52 if MENDED else 66)
assert {int(r["number"]) for r in test} == {k for k, a in first if a == "A"}
for r in test:
    p, t, a, x, y, later = S[int(r["number"]), "A"]
    assert (p, a, len(later)) == (r["place"], int(r["ascent"]), int(r["lines"]))
    assert abs(t-float(r["clock"])) < .051 and abs(y-float(r["after"])) < .000006
    np.testing.assert_allclose(x[:7], vec(r)[:7], rtol=0, atol=.000006)
    # Half-minute noise is archived at four decimals, card features at five.
    assert abs(x[7]-vec(r)[7]) <= .000056
print(len(test), "accepted, times, outcomes, line counts and eight features verified")
matched = {key:r for key, s in S.items() if (r := match(s)) is not None}
for a, n, d in [("A", 57, .098), ("R", 27, .097)]:
    vals = [v[1] for key, v in matched.items() if key[1] == a]
    print(a, len(vals), round(np.mean(vals), 6))
    if not MENDED:
        assert len(vals) == n and abs(np.mean(vals)-d) < .003
    elif a == "A":
        assert len(vals) == 42 and abs(np.mean(vals)-.100) < .003


def overlaps(panel):
    shared = sorted(k for k in marks if (k, "A") in panel and (k, "R") in panel)
    delta = [abs(first[k, "A"]-first[k, "R"]) for k in shared]
    same = [len(S[k, "A"][5] & S[k, "R"][5]) for k in shared]
    print("shared, overlapping, with shared ridges, ridge count", len(shared),
          sum(t < 720 for t in delta), sum(n>0 for n in same), sum(same))
    print("distance seconds", *sorted(round(t, 1) for t in delta))
    for a in "AR":
        print(a, "total ridges", sum(len(S[i][5]) for i in panel if i[1] == a))


def show(v):
    return " ".join(f"{x:+.5f}" for x in v)


def screen(keys):
    ordered = sorted(keys)
    dates = sorted({matched[i][0] for i in keys})
    totals = np.zeros((len(dates), 2, 3))
    for i in ordered:
        dt, d, raw = matched[i]
        totals[dates.index(dt), int(i[1]=="R")] += [1,d,raw]
    n, m, raw = totals.sum(axis=0).T
    days = (totals[:, :, 0] > 0).sum(axis=0)
    print("A R blocks", *n.astype(int), "dates", *days, "union", len(dates))
    def means(T):
        a, b = (T[..., 1]/T[..., 0]).T
        return np.array([a,b,a-b]).T
    print("adjusted A R gap", show(means(totals.sum(axis=0))), "raw A R", show(raw/n))
    g = np.random.default_rng(5746)
    idx = g.integers(len(dates), size=(20000, len(dates)))
    z = totals[idx].sum(axis=1)
    keep = z[:, :, 0].min(axis=1)>0
    low, high = np.percentile(means(z[keep]), [2.5,97.5], axis=0)
    drop = means(totals.sum(axis=0) - totals)
    print("discarded", len(z)-keep.sum(), "lo", show(low), "hi", show(high))
    print("omit date min", show(drop.min(axis=0)), "max", show(drop.max(axis=0)))


overlaps(S)
overlaps(matched)
pure = {i for i in matched if all(a == i[1] for t, a in marks[i[0]])}
other = {"A":"R", "R":"A"}
one = {i for i in matched if (i[0], other[i[1]]) not in S}
apart = {i for i in matched if all(a != other[i[1]] or abs(t-first[i]) > 720 for t, a in marks[i[0]])}
day = {i for i in pure if all(i[1] == j[1] or abs(S[i][1]-S[j][1]) > 86400 for j in pure)}
for name, idx in [("all", matched), ("pure", pure), ("no opposite", one),
                  ("720 s", apart), ("24 h", day)]:
    print(name)
    screen(idx)
