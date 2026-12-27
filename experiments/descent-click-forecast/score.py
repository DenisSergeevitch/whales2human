"""T-2862, PR 3380. Run from repo root. Only stdout aggregates are shareable."""

import argparse
import csv
import hashlib
import sys
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat

LABELS = Path("experiments/behaviour-labels")
CLOCKS = {
    "2014-04-16": ("sw14_106", (0, 12897)),
    "2014-04-24": ("sw14_114", (0, 4288)),
    "2014-04-29": ("sw14_119", (0, 1870)),
    "2015-03-02": ("sw15_061", (-4986, 0, 3834)),
    "2015-03-19": ("sw15_078", (0, 1224, 2467)),
    "2015-03-31": ("sw15_090", (0, 1450, 4789)),
    "2015-04-01": ("sw15_091", (0, 2011)),
    "2015-04-10": ("sw15_100", (0, 2752)),
}
SKIPS = {"sw15_091a": 6432, "sw15_078c": 16346}
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def blob(path, digest):
    data = path.read_bytes()
    if hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != digest:
        raise ValueError(path)


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path)


@dataclass
class Track:
    depth: np.ndarray
    marks: list
    offset: int


def inputs(data):
    blob(LABELS / "inputs.sha256", "ba75fa00ff52f33f84a180628845c864930b138c")
    blob(LABELS / "deployments.csv", "ae798904cb481f66eba65af4ebf4f6c482e9cdde")
    blob(Path("tools/s06.py"), "38e501dc144dc17870d261506bb619ed9f178783")
    sys.path.insert(0, str(Path("tools").resolve()))
    from s06 import FAULTS

    tags = {
        prefix + letter: (day, offset)
        for day, (prefix, offsets) in CLOCKS.items()
        for letter, offset in zip("abc", offsets)
    }
    with (LABELS / "deployments.csv").open() as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    pins = {name: h for h, name in map(str.split, (LABELS / "inputs.sha256").read_text().splitlines())}
    marks = {name.encode(): set() for name in tags}
    verify(data / "clall.txt", SHA)
    with (data / "clall.txt").open("rb") as f:
        next(f)
        for line in f:
            _, time, tag, _ = line.split()
            if tag[1:-1] in marks:
                marks[tag[1:-1]].add(float(time))

    days = {day: {} for day in CLOCKS}
    for tag, (day, offset) in tags.items():
        path = data / "S06" / (tag + "prh10.mat")
        verify(path, pins[path.name])
        m = loadmat(path, variable_names=["p", "fs"])
        assert m["fs"].item() == 10
        on, off = wear[tag]
        stop = min(off, SKIPS.get(tag, off))
        p = m["p"].ravel()[::10][:stop].astype(float)
        p[: max(on, 10)] = np.nan
        for start, end in FAULTS.get(tag, []):
            p[max(0, int(np.ceil(start - 2))) : int(end + 2) + 1] = np.nan
        days[day][tag] = Track(p, sorted(marks[tag.encode()]), offset)
    return days


def crossings(p):
    ready = False
    for t, depth in enumerate(p):
        if not np.isfinite(depth):
            ready = False
        elif depth <= 10:
            ready = True
        elif ready and depth >= 50:
            yield t
            ready = False


def window(times, t):
    return times[bisect_left(times, t - 130) : bisect_left(times, t)]


def decide(b, t, others, shift):
    p = b.depth
    if t < 130 or not np.isfinite(p[t - 130 : t + 1]).all():
        return "short B history"
    if p[t] <= p[t - 30]:
        return "not descending"
    if window(b.marks, t):
        return "prior B mark"
    choices = []
    for tag, a in others.items():
        u = t + b.offset - a.offset - shift
        if 130 <= u and u - 10 < len(a.depth) and np.isfinite(a.depth[u - 130 : u - 9]).all():
            choices.append((-a.depth[u - 10], tag, u))
    if not choices:
        return "no A"
    _, tag, u = min(choices)
    a = others[tag]
    i, j, k = (bisect_left(a.marks, u - lag) for lag in (130, 70, 10))
    if 0 < k - j < 20:
        return "intermediate A"
    q = a.depth
    return (
        tag,
        k - j >= 20,
        j - i >= 20,
        p[t],
        p[t] - p[t - 30],
        p[t - 10] - p[t - 70],
        q[u - 10],
        q[u - 10] - q[u - 70],
        q[u - 10] > 50,
    )


def outcome(b, t, others, shift):
    head = b.marks[bisect_left(b.marks, t) : bisect_left(b.marks, t + 180)]
    remove = set()
    for a in others.values():
        lag = a.offset + shift - b.offset
        marks = a.marks
        for i, first in enumerate(head[:-3]):
            lo, hi = (bisect_left(marks, first - lag + d) for d in (-15, 15))
            for j in range(lo, min(hi, len(marks) - 3)):
                if all(
                    abs((head[i + k + 1] - head[i + k]) - (marks[j + k + 1] - marks[j + k])) < 0.003
                    for k in range(3)
                ):
                    remove.update(head[i : i + 4])
                    break

    def hit(x):
        return any(last - first <= 30 for first, last in zip(x, x[10:]))

    return hit(head), hit([x for x in head if x not in remove])


@dataclass
class Row:
    group: str
    key: tuple
    features: tuple
    labels: tuple


def roster(days, shift):
    counts = Counter()
    rows = []
    for day, tracks in days.items():
        group = "2015-03-31" if day == "2015-04-01" else day
        for tag, b in tracks.items():
            others = {name: a for name, a in tracks.items() if name != tag}
            for t in crossings(b.depth):
                counts["crossings"] += 1
                forecast = decide(b, t, others, shift)
                past = Track(b.depth[: t + 1], window(b.marks, t) + [t], b.offset)
                truncated = {}
                for name, a in others.items():
                    u = t + b.offset - a.offset - shift
                    truncated[name] = Track(a.depth[: max(0, u - 9)], window(a.marks, u), a.offset)
                assert decide(past, t, truncated, shift) == forecast
                if isinstance(forecast, str):
                    counts[forecast] += 1
                elif t + 180 >= len(b.depth):
                    counts["short follow-up active=" + str(forecast[1])] += 1
                else:
                    rows.append(Row(group, (tag, t), forecast, outcome(b, t, others, shift)))
    print("screens", dict(counts))
    return rows


def fit(rows, label, model, groups):
    x = np.array([r.features[3:] + (() if model == 0 else (r.features[model],)) for r in rows], dtype=float)
    y = np.array([r.labels[label] for r in rows], dtype=float)
    pred = np.empty(len(rows))
    slopes = []
    for group in groups:
        test = np.array([r.group == group for r in rows])
        train = x[~test]
        sd = train.std(axis=0)
        z = (x - train.mean(axis=0)) / np.where(sd == 0, 1, sd)
        intercept = y[~test].mean()
        beta = np.linalg.solve(
            z[~test].T @ z[~test] + 10 * np.eye(x.shape[1]), z[~test].T @ (y[~test] - intercept)
        )
        pred[test] = np.clip(intercept + z[test] @ beta, 0, 1)
        slopes.append(beta[-1])
    return pred, slopes


def evaluate(rows, label, detail=False, private=None):
    groups = sorted({r.group for r in rows})
    supported = all(
        len({r.features[1] for r in rows if r.group != g}) == 2
        and len({r.labels[label] for r in rows if r.group != g}) == 2
        for g in groups
    )
    base, (recent, slopes), old = [fit(rows, label, m, groups) for m in range(3)]
    y = np.array([r.labels[label] for r in rows], float)
    pred = np.column_stack((base[0], recent, old[0]))
    errors = (pred - y[:, None]) ** 2
    if private:
        for row, actual, probabilities, loss in zip(rows, y, pred, errors):
            private.writerow([label, *row.key, *row.features[:3], actual, *probabilities, *loss])
    losses = []
    for g, slope in zip(groups, slopes):
        subset = [r for r in rows if r.group == g]
        losses.append(errors[[r.group == g for r in rows]].mean(axis=0))
        if detail:
            arms = [[r.labels[label] for r in subset if r.features[1] == cue] for cue in [True, False]]
            print(g, *(f"{sum(a)}/{len(a)}" for a in arms), np.round(losses[-1], 6), round(slope, 6))
    mean = np.mean(losses, axis=0)
    if detail:
        print(
            "means",
            mean.round(8),
            "gain",
            round(mean[0] - mean[1], 8),
            "supported",
            supported and len(groups) == 7,
        )
    return mean[0] - mean[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--private", type=argparse.FileType("x"))
    args = parser.parse_args()
    days = inputs(args.data)
    for shift in (0, -5, 5):
        print("shift", shift)
        rows = roster(days, shift)
        keys = {r.key: r.features[:2] for r in rows}
        if shift == 0:
            nominal = keys
        common = keys.keys() & nominal.keys()
        print(
            "lost, gained, changed A, changed cue",
            len(nominal) - len(common),
            len(keys) - len(common),
            *(sum(keys[k][j] != nominal[k][j] for k in common) for j in [0, 1]),
        )
        for cue in [True, False]:
            arm = [r for r in rows if r.features[1] == cue]
            print("active", cue, "n/raw/deleted", len(arm), *np.sum([r.labels for r in arm], axis=0))
        for label in (0, 1):
            print("raw" if not label else "deleted", "active zero base recent older slope")
            private = csv.writer(args.private) if args.private and not shift else None
            evaluate(rows, label, True, private)
            if not shift:
                for g in sorted({r.group for r in rows}):
                    print("omit", g, round(evaluate([r for r in rows if r.group != g], label), 8))


if __name__ == "__main__":
    main()
