"""T-1044. Does the rank of a fifth-click timing miss predict roll?

See fifth-rank-plan.md and README.md for the fixed split, terms and inputs.
"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091b 097a 100b 103a 115b 134a".split()
# Suspected release in seconds, from dive.py. No flags available on the other tags.
FLAGS = dict(zip("106a 114b 119a 061b 078a 085a".split(),
                 (30655, 23390, 33470, 26830, 35600, 34260)))
HASHES = {}
for manifest in ("inputs.sha256", "translator/sensors.sha256"):
    for line in (HERE / manifest).read_text(encoding="utf8").splitlines():
        if line.strip() and not line.startswith("#"):
            digest, name = line.split(maxsplit=1)
            HASHES[Path(name).name] = digest


def checked(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASHES[path.name]:
            raise ValueError(f"Unexpected input: {path.name}")
    return path


def table(path):
    with checked(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def reference(path, queries):
    rows = table(path)
    keep = []
    dates, ids = set(), set()
    for row in rows:
        date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
        if 2005 <= date.year <= 2012 and int(row["nClicks"]) >= 5:
            gaps = [float(row[f"ICI{i}"]) for i in range(1, 5)]
            if min(gaps) >= .01:
                keep.append(gaps)
                dates.add(date)
                ids.add(row["codaNUM2018"])
    # Date strings in S19A have mixed month languages. Use year and tag day.
    shared_dates = dates & {day(r) for r in queries}
    shared_ids = ids & {r["codaNUM2018"] for r in queries}
    print("library rows/dates/shared dates/shared IDs",
          len(keep), len(dates), len(shared_dates), len(shared_ids))
    if (len(keep), len(dates)) != (4374, 80) or shared_dates or shared_ids:
        raise ValueError("Check historical split")
    return np.log(keep)


def day(row):
    return datetime.strptime(row["Date"][-4:] + row["Tag"][2:5], "%Y%j").date()


def acoustic(lib, gaps):
    """Only the first three intervals select neighbours. Score the fourth."""
    lg = np.log(np.asarray(gaps, float))
    dist = np.linalg.norm(lib[:, :3] - lg[:3], axis=1)
    near = np.argsort(dist, kind="stable")[:24]
    lo, m, hi = np.quantile(lib[near, 3], [.1, .5, .9])
    e = abs(lg[3] - m)
    delta = abs(lib[near, 3] - m) - e
    u = np.mean((delta < -1e-12) + .5 * (abs(delta) <= 1e-12))
    return [*lg, np.log(float(sum(gaps))), m, hi - lo, dist[near[-1]], e], u


def wrap(a):
    return np.arctan2(np.sin(a), np.cos(a))


def motion(mat, time):
    """History through time and outcome, using grid points in (anchor-.4, anchor]."""
    fs = D(str(mat["fs"]))
    indices = [int((time + sec) * fs // 1) for sec in range(-6, 4)]
    size = int(fs * D(".4"))
    first = indices[0] - size + 1
    if first < 0:
        return "missing"
    for k in ("p", "pitch", "head", "roll"):
        v = mat[k]
        if indices[-1] >= len(v) or not np.isfinite(v[first:indices[-1]+1]).all():
            return "missing"
    past, now = indices[3], indices[6]
    if abs(mat["pitch"][now]) >= np.pi / 3:
        return "steep"
    vectors = [np.mean(np.exp(1j * mat["roll"][i-size+1:i+1])) for i in indices]
    if min(map(abs, vectors)) < 1e-12:
        return "missing"
    r = np.angle(vectors)

    def peak(j):
        return np.log1p(np.degrees(abs(wrap(r[j+1:j+4] - r[j])).max()))

    p, q, h = (mat[k] for k in ("p", "pitch", "head"))
    history = [peak(3), peak(0), np.sin(r[6]), np.cos(r[6]),
               wrap(r[6] - r[5]), wrap(r[6] - r[3]), q[now], p[now],
               q[now] - q[past], p[now] - p[past], wrap(h[now] - h[past])]
    # Audit only. Future pitch cannot affect eligibility or any forecast.
    steep = bool(np.max(abs(q[now:indices[-1]+1])) >= np.pi / 3)
    return history, peak(6), steep


@dataclass
class Case:
    line: int
    rec: str
    linked: bool
    steep: bool
    rank: float
    x: np.ndarray  # two rows for the actual and earlier clocks
    y: np.ndarray


def select(root, lib, rows, tag):
    """One receiver per day. Reject overlaps using only marks through decision."""
    calls = [(i, r) for i, r in enumerate(rows, 2) if r["Tag"][2:] == tag]
    date = day(calls[0][1])
    assert all(day(r) == date for _, r in calls)
    name = f"sw{date:%y}_{tag}prh{'13' if tag == '134a' else '10'}.mat"
    keys = ("fs", "p", "pitch", "head", "roll")
    raw = loadmat(checked(root / "S06" / name), variable_names=keys, squeeze_me=True)
    mat = {k: np.asarray(raw[k], float) for k in keys}
    assert float(mat["fs"]) in (10, 12.5)
    ids = {r["IDN"] for _, r in calls if r["Focal"] == "1.0"}
    assert len(ids) == 1
    marks, starts, candidates, wearer = [], [], [], []
    counts = Counter()
    for i, r in enumerate(rows, 2):
        if day(r) != date:
            continue
        n = int(r["nClicks"])
        gaps = [D(r[f"ICI{k}"] or "0") for k in range(1, min(n, 41))]
        if r["Focal"] == "1.0" and n >= 5:
            wearer.append((r["Tag"][2:], gaps[:4], i))
        if r["Tag"][2:] != tag:
            continue
        onset = t = D(r["TsTo"])
        other = r["Focal"] == "0.0" and int(r["Whale"]) > 1 and r["IDN"] == "0"
        starts.append((onset, other))
        marks.append((onset, i))
        # Never bridge an invalid interval or guess the unrecorded tail.
        for gap in gaps:
            if gap <= 0:
                break
            t += gap
            marks.append((t, i))
        if not other:
            counts["role"] += 1
        elif n < 5 or min(gaps[:4]) < D(".01") or sum(gaps[:4]) > 2:
            counts["prefix"] += 1
        else:
            candidates.append((onset + sum(gaps[:4]), i, onset, gaps[:4]))
    marks.sort()
    kept = []
    offsets = defaultdict(list)
    last = D("-Infinity")
    for time, i, onset, gaps in sorted(candidates):
        a = bisect_left(marks, (onset - D(".1"), 0))
        b = bisect_right(marks, (time, len(rows) + 1))
        if any(j != i for _, j in marks[a:b]):
            counts["rival"] += 1
            continue
        if tag in FLAGS and time + 3 >= FLAGS[tag] - 30:
            counts["release"] += 1
            continue
        clocks = [motion(mat, time - offset) for offset in (0, 12)]
        why = next((v for v in clocks if isinstance(v, str)), None)
        if why:
            counts[why] += 1
            continue
        if time - last < 3:
            counts["close"] += 1
            continue
        last = time
        # Other tag views are an audit only. They never enter a forecast.
        matches = [(s, j) for s, g, j in wearer
                   if max(abs(x-y) for x, y in zip(gaps, g)) < D(".002")]
        linked = len(matches) == 1 and matches[0][0] != tag
        if linked:
            partner, j = matches[0]
            offsets[partner].append(onset - D(rows[j-2]["TsTo"]))
        recent = [o for t, o in starts if onset - 12 <= t < onset]
        sound, u = acoustic(lib, gaps)
        x = np.array([h + [len(recent), sum(recent)] + sound for h, _, _ in clocks])
        y = np.array([v for _, v, _ in clocks])
        kept.append(Case(i, rows[i-2]["REC"], linked, clocks[0][2], u, x, y))
    assert len(calls) == sum(counts.values()) + len(kept)
    print(date, tag, len(calls), *(counts[k] for k in
          "role prefix rival release missing steep close".split()), len(kept))
    for partner, delta in offsets.items():
        print("prefix matches", tag, partner, len(delta),
              "onset offset range (ms)", (max(delta)-min(delta))*1000)
    return ids.pop(), kept


def ridge(train, test, y):
    center, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale < 1e-12] = 1
    x = (train - center) / scale
    b = np.linalg.solve(x.T @ x + 10 * np.eye(x.shape[1]), x.T @ (y - y.mean()))
    return y.mean() + ((test - center) / scale) @ b, b[-1] / scale[-1]


@dataclass
class Result:
    y: np.ndarray
    prior: np.ndarray
    h: np.ndarray
    plus: np.ndarray
    rotated: np.ndarray
    residual: np.ndarray
    slope: float

    def losses(self, mask=slice(None)):
        error = self.y - self.h
        terms = [(self.y - v)**2 for v in (self.prior, self.h, self.plus, self.rotated)]
        terms += [self.residual * error, self.residual**2]
        return np.array(terms)[:, mask].mean(axis=1)


def forecast(data, wearers, train, test, clock=0):
    def arrays(tags):
        rows = [c for tag in tags for c in data[tag]]
        x = np.array([c.x[clock] for c in rows])
        y = np.array([c.y[clock] for c in rows])
        u = np.array([c.rank for c in rows])
        shift = np.concatenate([np.roll([c.rank for c in data[t]], 1) for t in tags])
        return x, y, u, shift

    out = {}
    for tag in test:
        # Remove the entire date and other dates of the same known wearer.
        use = [t for t in train if wearers[t] != wearers[tag]]
        x, y, u, s = arrays(use)
        z, actual, v, w = arrays([tag])
        h, _ = ridge(x, z, y)
        plus, slope = ridge(np.c_[x, u], np.c_[z, v], y)
        rotated, _ = ridge(np.c_[x, s], np.c_[z, w], y)
        residual = v - ridge(x, z, u)[0]
        # Partitioned ridge fit. Rank is in original units across folds.
        np.testing.assert_allclose(plus, h + slope * residual, atol=1e-9, rtol=0)
        out[tag] = Result(actual, z[:, 0], h, plus, rotated, residual, slope)
    return out


def gain(loss):
    return 100 * (1 - loss[..., 2] / loss[..., 1])


def displaced(cases, fit):
    """Mean over all cyclic positions of the correction within each REC."""
    by_rec = defaultdict(list)
    for j, case in enumerate(cases):
        by_rec[case.rec].append(j)
    loss = np.empty(len(cases))
    for indices in by_rec.values():
        error = fit.y[indices] - fit.h[indices]
        step = fit.plus[indices] - fit.h[indices]
        # Each step visits each target once, with its second moment preserved.
        loss[indices] = (error - step.mean())**2 + step.var()
    movable = sum(len(v) for v in by_rec.values() if len(v) > 1)
    return len(by_rec), movable, loss.mean()


def bound(label, loss):
    # For slope b the loss is H - 2*b*cross + b*b*square.
    cross, square = loss[4:]
    b = max(0., cross / square) if square else 0.
    print(label, "H H+rank gain % cross square best b max gain %",
          *loss[1:3], gain(loss), cross, square, b, 100*b*b*square/loss[1])


def report(name, data, fits, earlier, refit, details):
    tags = list(fits)
    groups = np.array([v.losses() for v in fits.values()])
    mean = groups.mean(axis=0)
    n = sum(len(data[t]) for t in tags)
    if n < 50 or len(tags) < 4 or len({c.rank for t in tags for c in data[t]}) < 2:
        print(name, "inconclusive")
        return
    print(name, n, "events on", len(tags), "dates")
    print("tag N linked widthCorr covered prior H H+rank rotated slope helped hurt")
    for t, row in zip(tags, groups):
        f = fits[t]
        w, e = np.array([c.x[0, [-3, -1]] for c in data[t]]).T
        cor = np.corrcoef(w, e)[0, 1] if len(w) > 1 and min(w.std(), e.std()) else np.nan
        change = (f.h - f.y)**2 - (f.plus - f.y)**2
        print(t, len(w), sum(c.linked for c in data[t]), f"{cor:.4f}", sum(e <= w/2),
              *(f"{v:.7f}" for v in (*row[:4], f.slope)), sum(change > 0), sum(change < 0))
        if details:
            for j, c in enumerate(data[t]):
                print("case", t, c.line, int(c.linked), *(f"{v:.12g}" for v in
                      (c.rank, c.x[0, -3], c.x[0, -1], f.y[j], f.prior[j], f.h[j],
                       f.plus[j], f.rotated[j], f.residual[j], change[j],
                       earlier[t].y[j], earlier[t].h[j], earlier[t].plus[j])))
    rng = np.random.default_rng(761)
    boot = groups[rng.integers(len(tags), size=(10000, len(tags)))].mean(axis=1)
    omit = gain((groups.sum(axis=0) - groups) / (len(groups) - 1))
    wins = sum(groups[:, 2] < groups[:, 1])
    print("prior H H+rank rotated", *(f"{v:.8f}" for v in mean[:4]))
    rec, movable, loss = np.array([displaced(data[t], fits[t]) for t in tags]).T
    print("segments movable rotated loss difference", int(rec.sum()), int(movable.sum()),
          loss.mean(), loss.mean() - mean[2])
    print("gain %", gain(mean), "wins", wins, "95% bootstrap", np.quantile(gain(boot), [.025, .975]))
    print("omit", dict(zip(tags, map(float, omit))))
    bound("primary", mean)
    sizes = np.array([len(data[t]) for t in tags])
    bound("post hoc by event", np.average(groups, axis=0, weights=sizes))
    if name == "later":
        bound("post hoc omit both sparse dates", groups[sizes > 2].mean(axis=0))
    pre = np.mean([f.losses() for f in earlier.values()], axis=0)
    print("earlier H H+rank gain %", *pre[1:3], gain(pre))
    other = np.mean([f.losses() for f in refit.values()], axis=0)
    print("refit H H+rank gain %", *other[1:3], gain(other))
    for label, mask in [
        ("quiet", lambda t: fits[t].prior < np.log1p(5)),
        ("linked", lambda t: np.array([c.linked for c in data[t]])),
        ("post hoc below 60 degrees", lambda t: np.array([not c.steep for c in data[t]])),
    ]:
        subset = [fits[t].losses(mask(t)) for t in tags if mask(t).any()]
        if subset:
            loss = np.mean(subset, axis=0)
            print(label, sum(mask(t).sum() for t in tags), len(subset), *loss[1:3], gain(loss))
    if (gain(mean) >= 2 and all(f.slope > 0 for f in fits.values()) and wins > len(tags)/2
            and mean[2] < min(mean[0], mean[3]) and gain(mean) > gain(pre) and min(omit) > 0):
        print("candidate in this panel")
    else:
        print("failed in this panel")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--early-only", action="store_true")
    parser.add_argument("--details", action="store_true",
                        help="print tag line linked rank width miss Y prior H plus rotated "
                             "residual saving earlierY earlierH earlierPlus for each case")
    args = parser.parse_args()
    rows = table(args.root / "retag.csv")
    lib = reference(args.root / "S01" / "DominicaCodas.csv", rows)
    data, wearers = {}, {}
    print("date tag all role prefix rival release missing steep close kept")
    for tag in EARLY + ([] if args.early_only else LATER):
        wearers[tag], data[tag] = select(args.root, lib, rows, tag)
    train = [t for t in EARLY if data[t]]
    if not args.early_only and {wearers[t] for t in train} & {wearers[t] for t in LATER}:
        raise ValueError("Shared wearer in the later panel")
    largest = max(train, key=lambda t: len(data[t]))
    reduced = [t for t in train if t != largest]
    print("omit from refit", largest)
    for name, panel in (("early", EARLY), ("later", LATER)):
        test = [t for t in panel if data.get(t)]
        if not test:
            continue
        fits = forecast(data, wearers, train, test)
        pre = forecast(data, wearers, train, test, clock=1)
        refit = forecast(data, wearers, reduced, [t for t in test if t != largest])
        report(name, data, fits, pre, refit, args.details)


if __name__ == "__main__":
    main()
