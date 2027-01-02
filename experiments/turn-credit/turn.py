"""Role-conditioned turn forecast on archived S19A links. See PLAN.md."""
import csv
import hashlib
import itertools
import math
import os
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# S19A suffix, date, held group
PAIRS = {("119a", "119b"): ("2014-04-29", 1), ("078a", "078c"): ("2015-03-19", 2),
         ("090a", "090b"): ("2015-03-31", 3), ("091a", "091b"): ("2015-04-01", 3)}
ENDS = (-10, -5, 0, 3, 8)
SHIFTS = (0, -15, -.5, .5)


def verify(folder):
    for base, manifest in ((folder, "input.sha256"), (ROOT, "repo.sha256")):
        for line in (HERE / manifest).read_text().splitlines():
            digest, name = line.split()
            if hashlib.sha256((base/name).read_bytes()).hexdigest() != digest:
                raise ValueError(name)


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def tag(suffix):
    return ("sw14_" if suffix.startswith("119") else "sw15_")+suffix


def record(folder, suffix):
    m = loadmat(folder/"S06"/(tag(suffix)+"prh10.mat"), variable_names=["A", "M", "p", "fs"])
    assert m["fs"].item() == 10
    return np.column_stack((m["A"], m["M"], m["p"]))


def tick(t):
    return math.ceil(round(t*10, 7))


def usable(suffix, s, a, ends):
    lo, hi = s-27, s+9
    if lo < 0 or hi > min(len(a)/10, ends[tag(suffix)]-30):
        return "edge"
    if (suffix == "078c" and hi > 16346) or (suffix == "091a" and lo < 6432 < hi):
        return "skip"
    if not np.isfinite(a[tick(lo):tick(hi)]).all():
        return "nonfinite"
    return ""


def axes(mean):
    def unit(v):
        n = np.linalg.norm(v)
        if n <= 1e-9:
            raise ValueError("axis")
        return v/n
    up = unit(mean[:3])
    east = unit(np.cross(up, mean[3:6]))
    return np.stack((np.cross(east, up), east, up))


def signed(old, new):
    return (old[0] @ new[1] - old[1] @ new[0])/2


def features(a, s, fix=None):
    f, p = {}, {}
    for e in ENDS:
        k = tick(s+e)
        mean = a[k-10:k].mean(axis=0)
        if fix is not None:
            mean[fix] *= -1
        f[e], p[e] = axes(mean), mean[6]
    u, v, w, y = [signed(f[i], f[j]) for i, j in ((-5, 0), (-10, -5), (0, 3), (3, 8))]
    return np.array([u, v, w, abs(u), abs(w), p[3]/100, (p[3]-p[-5])/8]), f[0][2] @ f[3][2], y


def intervals(row):
    return [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]


def extract(folder):
    verify(folder)
    ends = runpy.run_path(str(ROOT/"tools/s06.py"))["END"]
    rows = {i: r for i, r in enumerate(read(folder/"retag.csv"), 2)}
    bad = {int(r["line"]) for r in read(ROOT/"experiments/s19a-rows/rows.csv")}
    assert len(bad) == 76
    links = [r for r in read(ROOT/"tools/coda-pairs.csv") if r["table"] == "S19A"]
    print("S19A links", len(links), "rows", len(rows), "repair list", len(bad))
    data = []
    for pair, (day, group) in PAIRS.items():
        recordings = [record(folder, t) for t in pair]
        counts = Counter()
        for link in links:
            if (link["tag"][2:], link["other_tag"][2:]) != pair:
                continue
            counts["links"] += 1
            ids = int(link["line"]), int(link["other_line"])
            r = [rows[i] for i in ids]
            assert tuple(x["Tag"][2:] for x in r) == pair
            if bad.intersection(ids) or int(link["part"]) or link["click_twice"]:
                counts["row"] += 1
                continue
            starts = [float(x["TsTo"]) for x in r]
            if abs(starts[1]-starts[0]-float(link["other_tag_later_s"])) > .020+1e-10:
                counts["onset"] += 1
                continue
            gaps = [intervals(x) for x in r]
            if any(len(g) < 2 or min(g) < .015 or sum(g) > 3+1e-10 for g in gaps):
                counts["gaps"] += 1
                continue
            if any(x["Focal"] not in ("0.0", "1.0") for x in r):
                counts["unknown"] += 1
                continue
            credit = [int(float(x["Focal"])) for x in r]
            if sum(credit) == 2:
                counts["dual"] += 1
                continue
            why = [usable(t, s, a, ends) for t, s, a in zip(pair, starts, recordings)]
            if any(why):
                counts[why[0] or why[1]] += 1
                continue
            try:
                views = {(delay, fix): [features(a, s+delay, fix if t == "119b" else None)
                         for t, s, a in zip(pair, starts, recordings)]
                         for delay, fix in [(x, 0) for x in SHIFTS]+[(0, 3)]}
            except ValueError as err:
                if str(err) != "axis":
                    raise
                counts["axis"] += 1
                continue
            counts["single" if sum(credit) else "neither"] += 1
            for b in (0, 1):
                if credit[b]:
                    continue
                a = 1-b
                g = gaps[b]
                data.append(dict(day=day, group=group, A=pair[a], B=pair[b], ids=ids,
                                 time=starts[0], r=credit[a], usual=int(link["usual_rule"]),
                                 sound=((len(g)-4)/5, math.log((g[0]+g[1])/.3)),
                                 views={k: (v[a], v[b]) for k, v in views.items()}))
        print(day, dict(counts))
    return sorted(data, key=lambda x: (x["day"], x["time"], x["ids"], x["A"]))


def weights(data):
    # Consecutive rows from two views of a zero-credit event are one prediction unit.
    days, episodes, events = defaultdict(set), defaultdict(set), defaultdict(set)
    multiplicity = Counter()
    keys = []
    last = -math.inf
    episode = 0
    for row in data:
        g, day, event = row["group"], row["day"], row["ids"]
        if day not in days[g] or row["time"]-last > 60:
            episode += 1
        last = row["time"]
        days[g].add(day)
        episodes[day].add(episode)
        events[episode].add(event)
        multiplicity[event] += 1
        keys.append((g, day, episode, event))
    w = np.array([1/(len(days)*len(days[g])*len(episodes[d])*len(events[e])*multiplicity[c])
                  for g, d, e, c in keys])
    assert abs(w.sum()-1) < 1e-10
    return w, episodes


def subset(data, mode):
    if mode == "usual":
        return [r for r in data if r["usual"] == 1]
    if mode == "context":
        flags = defaultdict(set)
        for r in data:
            flags[r["B"]].add(r["r"])  # Each tag belongs to one day.
        return [r for r in data if len(flags[r["B"]]) == 2]
    if mode == "spaced":
        keep = set()
        last = defaultdict(lambda: -math.inf)
        for r in data:
            d = r["day"]
            if r["time"]-last[d] >= 8:
                keep.add(r["ids"])
                last[d] = r["time"]
        return [r for r in data if r["ids"] in keep]
    return data


def design(data, mode):
    delay = {"earlier": -15, "minus": -.5, "plus": .5}.get(mode, 0)
    out = []
    for row in data:
        (a, fa, _), (b, fb, y) = row["views"][delay, 3 if mode == "mag" else 0]
        r = row["r"]
        out.append([1, *b, *a, a[0]*b[0], a[2]*b[2], fa, fb, *row["sound"], r, r*a[0], y])
    z = np.array(out)
    assert np.isfinite(z).all() and z.shape[1] == 24
    y = z[:, -1]
    if mode == "planted":
        y = np.clip(y+.5*z[:, -2], -1, 1)
    return z[:, :-1], y


def predict(x, y, w, groups):
    pred = np.zeros(len(y))
    slopes = []
    for g in np.unique(groups):
        test = groups == g
        a = x[~test]
        wt = w[~test]/w[~test].sum()
        penalty = np.eye(x.shape[1])*.01
        penalty[0, 0] = 0
        coef = np.linalg.solve((a.T*wt) @ a + penalty, (a.T*wt) @ y[~test])
        pred[test] = np.clip(x[test] @ coef, -1, 1)
        slopes.append(coef[-1])
    return pred, slopes


def strata(data):
    parts = defaultdict(list)
    for i, r in enumerate(data):
        parts[r["day"], r["A"], r["B"]].append(i)
    return [idx for _, idx in sorted(parts.items())]


def rotation(x, y, w, groups, data, lr, gain):
    rng = np.random.default_rng(1062)
    parts = strata(data)
    print("directions in movable strata", sum(len(i) for i in parts if len(set(x[i, -2])) > 1))
    hits = 0
    z = x.copy()
    for _ in range(999):
        for idx in parts:
            z[idx, -1] = x[idx, 8]*np.roll(x[idx, -2], rng.integers(len(idx)))
        f, _ = predict(z, y, w, groups)
        hits += int(w @ (lr-(f-y)**2) >= gain)
    print("rotated interaction at least as good", hits, "/999")


def run(all_rows, mode):
    data = subset(all_rows, mode)
    groups = np.array([r["group"] for r in data])
    days = np.array([r["day"] for r in data])
    print("\n"+mode, len(set(r["ids"] for r in data)), "calls", len(data),
          "directions", "held groups", sorted(set(groups.tolist())))
    if len(set(groups)) < 2:
        print("insufficient groups")
        return
    w, episodes = weights(data)
    x, y = design(data, mode)
    fits = [predict(x[:, :k], y, w, groups) for k in (8, 19, 21, 22, 23)]
    losses = np.array([(p-y)**2 for p, _ in fits])
    gain = losses[3]-losses[4]
    print("slopes when holding each group out", *(f"{v:+.8f}" for v in fits[-1][1]))
    print("loss H no_sound C R F", *(f"{v:.9f}" for v in losses @ w))
    print("gains H-F %.9f C-F %.9f R-F %.9f no_sound-C %.9f" %
          tuple((losses[[0, 2, 3, 1]]-losses[[4, 4, 4, 2]]) @ w))
    if mode == "main":
        print("day episodes single neither directions H C R F R-F")
        for day in sorted(episodes):
            q = days == day
            single = int(x[q, -2].sum())
            print(day, len(episodes[day]), single, (q.sum()-single)//2, q.sum(),
                  *(f"{np.average(l[q], weights=w[q]):.9f}" for l in (*losses[[0, 2, 3, 4]], gain)))
    for g in np.unique(groups):
        q = groups == g
        print("group", g, "H-F C-F R-F",
              *(f"{np.average(l[q]-losses[4,q], weights=w[q]):.9f}" for l in losses[[0, 2, 3]]))
    if mode == "main":
        for label, func in (("loss", np.argmin), ("win", np.argmax)):
            i = func(gain)
            r = data[i]
            print(label, r["ids"], r["A"], r["B"], r["r"],
                  "A prior %.6f B later %.6f R %.6f F %.6f" %
                  (x[i, 8], y[i], fits[3][0][i], fits[4][0][i]))
        for role in (0, 1):
            q = x[:, -2] == role
            print("role", role, "weight %.6f gain contribution %.9f" % (w[q].sum(), w[q] @ gain[q]))
        rotation(x, y, w, groups, data, losses[3], w @ gain)


if __name__ == "__main__":
    data = extract(Path(sys.argv[1]))
    for mode in ("main", "earlier", "minus", "plus", "mag", "spaced", "usual", "context", "planted"):
        run(data, mode)
