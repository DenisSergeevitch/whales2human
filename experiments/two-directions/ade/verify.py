"""Independent ADEON dev reconstruction. Defaults to histories on first five available files."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path

import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("data", type=Path)
parser.add_argument("--all", action="store_true")
parser.add_argument("--support", action="store_true", help="also check future availability")
parser.add_argument("--score", action="store_true")
args = parser.parse_args()
root = args.data
fs = 16000


def table(name):
    with (root / name).open() as f:
        return list(csv.DictReader(f))


parts = {(r["site"], date.fromisoformat(r["date"])): r["part"] for r in table("dates.csv")}
groups = {}
for site in ("BLE", "SAV"):
    prev = None
    for day in sorted(d for s, d in parts if s == site):
        if not prev or (day - prev).days > 2:
            first = day
        groups[site, day] = site + "_" + str(first)
        prev = day

tracks = defaultdict(dict)
for r in table("trains.csv"):
    tracks[r["file"]][int(r["train"])] = r
manifest = {}
for f in table("files.csv"):
    stem = Path(f["path"]).stem
    key = (f["recorder"][:3], date.fromisoformat(stem.split(".")[1][:8]))
    if parts[key] != "dev":
        continue
    good = {n: r for n, r in tracks[stem].items() if r["echo"] == "no"}
    if any(
        min(float(r["end_s"]) for r in pair) - max(float(r["start_s"]) for r in pair) >= 60
        for pair in combinations(good.values(), 2)
    ):
        manifest[stem] = (f, groups[key], good)

if len(manifest) != 355:
    raise ValueError(len(manifest))


def read(stem, f, good):
    with np.load(root / (stem + ".npz"), allow_pickle=False) as z:
        x, y = z["x"], z["y"]
    if len(x) != int(f["clicks"]) or len(tracks[stem]) != int(f["trains"]):
        raise ValueError(stem)
    samples = np.rint(x[:, 0] * fs).astype(int)
    if not np.allclose(samples, x[:, 0] * fs, atol=1e-6, rtol=0):
        raise ValueError("clock")
    for n, r in tracks[stem].items():
        pos = np.flatnonzero(y == n)
        t = samples[pos]
        if (
            len(pos) != int(r["clicks"])
            or abs(t[0] - fs * float(r["start_s"])) > 8.001
            or abs(t[-1] - fs * float(r["end_s"])) > 8.001
            or np.any(np.diff(t) < 0)
        ):
            raise ValueError((stem, n))
        if n in good:
            keep = pos
            yield n, (samples[keep], x[keep])


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def scan(data, start):
    clocks, vals = data
    i, j = clocks.searchsorted([fs * start, fs * (start + 20)])
    if j - i < 11:
        return
    gaps = np.diff(clocks[i:j])
    g = gaps[(gaps >= 4800) & (gaps <= 32000)]
    if len(g) < 10:
        return
    m = np.median(g)
    keep = g[(4 * g >= 3 * m) & (4 * g <= 5 * m)]
    if len(keep) < 10 or 5 * len(keep) < 3 * len(gaps):
        return
    v = vals[i:j]
    direction = np.median(v[:, -3:], axis=0)
    direction /= np.linalg.norm(direction)
    if not np.median(angle(v[:, -3:], direction)) <= 2:
        return
    lg = np.log(keep / fs)
    fields = np.array(
        [
            np.log(np.median(keep) / fs),
            np.median(abs(lg - np.median(lg))),
            len(keep) / len(gaps),
            len(v),
            np.median(v[:, 1]),
            np.median(v[:, 2]),
            np.degrees(np.arcsin(np.clip(direction[2], -1, 1))),
        ]
    )
    return fields, direction


def triples(history, count):
    def dist(a, b, j):
        return angle(history[a][j], history[b][j])

    def far(a, b):
        return min(dist(a, b, 2), dist(a, b, 3)) >= 20

    for b in sorted(history):
        peers = [a for a in history if a != b and far(a, b)]
        if not peers:
            continue
        count["AB"] += 1
        a = min(peers, key=lambda m: (dist(m, b, 3), m))
        eligible = [c for c in peers if c != a and far(a, c)]
        if not eligible:
            continue
        c = min(eligible, key=lambda m: (-dist(m, b, 3), m))
        if dist(c, b, 3) - dist(a, b, 3) < 10:
            continue
        yield a, b, c


def scene(h, t, duration, a, b, c):
    cur, change, _, _, drift = h[b]
    values = [*cur, *change, drift, t / duration, len(h)]
    values.extend(np.mean([[h[j][0][0], h[j][1][0]] for j in h if j != b], axis=0))
    for peer in (a, c):
        x, _, _, direction, turn = h[peer]
        values.extend([*x[[0, 2, 4, 5]], angle(direction, h[b][3]), turn])
    da, dc = h[a][1][0], h[c][1][0]
    values.append((da + dc) / 2)
    return values, da - dc


def build(stem, f, event, good):
    duration = float(f["seconds"])
    data = dict(read(stem, f, good))
    count = counts[event]
    count["files"] += 1
    last = -100
    for t in range(60, int(duration) - 21, 20):
        history = {}
        for j, v in data.items():
            earlier = scan(v, t - 40)
            if earlier is None:
                continue
            recent = scan(v, t - 20)
            if recent is None:
                continue
            drift = angle(earlier[1], recent[1])
            if drift <= 10:
                history[j] = (recent[0], recent[0] - earlier[0], earlier[1], recent[1], drift)
        for a, b, c in triples(history, count):
            count["ABC"] += 1
            x, contrast = scene(history, t, duration, a, b, c)
            if len(x) != 32 or not np.isfinite(x).all():
                raise ValueError(stem)
            if args.support or args.score:
                after = scan(data[b], t + 2)
                if after is None:
                    count["missing"] += 1
                    continue
            if t - last >= 62:
                count["disjoint"] += 1
                last = t
            contrasts[event].append(contrast)
            if args.score:
                responses[event].append(x + [contrast, after[0][0] - history[b][0][0]])


counts = defaultdict(Counter)
responses = defaultdict(list)
contrasts = defaultdict(list)
ready = sorted(stem for stem in manifest if (root / (stem + ".npz")).exists())
if args.score and len(ready) != 355:
    raise ValueError("wait for complete development set")
for stem in ready if args.all or args.score else ready[:5]:
    build(stem, *manifest[stem])
for e, n in sorted(counts.items()):
    print(e, dict(n), "sd", np.std(contrasts[e]) if contrasts[e] else None)
print("total", dict(sum(counts.values(), Counter())))
if not args.score:
    raise SystemExit


def fit(train, test):
    values = np.vstack(train)
    w = np.concatenate([np.full(len(r), 1 / len(r)) for r in train])
    w /= w.mean()
    X, delta, y = values[:, :32], values[:, 32], values[:, 33]
    center = np.average(X, axis=0, weights=w)
    sd = np.sqrt(np.average((X - center) ** 2, axis=0, weights=w))
    sd[sd < 1e-8] = 1
    design = np.column_stack([np.ones(len(y)), (X - center) / sd])
    penalty = np.sqrt(10) * np.eye(33)[1:]
    coef = np.linalg.lstsq(
        np.vstack([design * np.sqrt(w[:, None]), penalty]),
        np.r_[y * np.sqrt(w), np.zeros(32)],
        rcond=None,
    )[0]
    mass = (w * delta) @ delta
    slope = (w * delta) @ (y - design @ coef) / (1.05 * mass) if mass else 0.0
    s = coef[0] + ((test[:, :32] - center) / sd) @ coef[1:]
    j = s + slope * test[:, 32]
    residuals = np.column_stack([s, j]) - test[:, [33]]
    return slope, abs(residuals).mean(axis=0), (residuals**2).mean(axis=0)


scores = {}
for e in sorted(responses):
    beta, mae, mse = fit(
        [responses[k] for k in sorted(responses) if k != e], np.array(responses[e])
    )
    scores[e] = mae, mse
    print("fold", e, len(responses[e]), beta, *mae, *np.sqrt(mse))
for site in ("BLE", "SAV", ""):
    if not any(e.startswith(site) for e in scores):
        print(site, "no cases")
        continue
    mae, mse = np.mean([v for e, v in scores.items() if e.startswith(site)], axis=0)
    print(site or "overall", *mae, *np.sqrt(mse))
