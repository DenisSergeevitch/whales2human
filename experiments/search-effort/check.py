"""Rebuild primary forecasts from raw inputs. Pass D DEV.csv [APRIL.csv]
to check an export, or D --write-dev FILE to save an independent estimate.
"""

import argparse
import csv
import hashlib
import math
from bisect import bisect_left, bisect_right
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

NS = 10**9
# Second clock offsets in hundredths of seconds. The last pair is separate.
PAIRS = [
    ("sw14_119a", "sw14_119b", 187017),
    ("sw15_061b", "sw15_061c", 383384),
    ("sw15_078a", "sw15_078c", 246684),
    ("sw15_090a", "sw15_090b", 144972),
    ("sw15_091a", "sw15_091b", 201147),
]
RELEASE = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
MODELS = ("context", "plus", "own", "no_self")
FIELDS = ("target", *MODELS, "repeat", "cue")


def read_marks(root, pairs):
    tags = {tag: [] for a, b, _ in pairs for tag in (a, b)}
    files = {"clall.txt"} | {f"S06/{tag}prh10.mat" for tag in tags}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if name in files:
            with (root / name).open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(f"Bad checksum for {name}")
            files.remove(name)
    if files:
        raise ValueError(f"Missing input pins for {files}")
    selected = {f'"{tag}"'.encode(): rows for tag, rows in tags.items()}
    with (root / "clall.txt").open("rb") as f:
        next(f)
        for line in f:
            _, time, tag, depth = line.split()
            if tag in selected:
                selected[tag].append((round(float(time) * NS), float(depth)))
    return tags


class Tag:
    def __init__(self, root, name, marks, offset, corrected):
        self.name = name
        self.offset = offset * (NS // 100)
        data = loadmat(
            root / "S06" / f"{name}prh10.mat",
            squeeze_me=True,
            variable_names=["p", "pitch", "A", "fs"],
        )
        self.p, self.pitch = data["p"], data["pitch"]
        self.norm = np.linalg.norm(data["A"], axis=1)
        self.end = len(self.p) * NS // 10
        if name[5:] in RELEASE:
            self.end = min(self.end, (RELEASE[name[5:]] - 30) * NS)
        discrepancy = median(abs(self.p[t * 10 // NS] - z) for t, z in marks)
        if data["fs"] != 10 or not discrepancy <= 2:
            raise ValueError(f"Check clock for {name}: {discrepancy} m")
        self.times = sorted({t + self.offset for t, _ in marks})
        self.jump = None
        if corrected and name[5:] in ("078c", "091a"):
            sample = 163456 if name[5:] == "078c" else 64324
            self.jump = self.offset + sample * (NS // 10)
            self.end += 11_230_000_000
            if name[5:] == "078c":
                self.times = [
                    t if t < self.jump else t + 11_230_000_000 for t in self.times
                ]
        self.gaps = [b - a for a, b in zip(self.times, self.times[1:])]

    def sample(self, time):
        if self.jump is not None and time >= self.jump + 11_230_000_000:
            time -= 11_230_000_000
        return (time - self.offset) * 10 // NS

    def complete(self, time):
        if self.jump is None:
            return True
        return (time + 10 * NS <= self.jump - NS // 10
                or time - 60 * NS >= self.jump + 11_230_000_000)

    def activity(self, end, size=100):
        sd = self.norm[end - size + 1 : end + 1].std()
        return math.log(sd) if sd > 0 else math.nan

    def block(self, end, size=100):
        speed = (self.p[end] - self.p[end - size]) * 10 / size
        return [
            self.p[end],
            self.pitch[end],
            speed,
            abs(speed),
            self.activity(end, size),
        ]

    def history(self, u):
        end = self.sample(u)
        if self.p[end] < 100:
            return
        groups, last = [[], []], None
        for i in range(
            max(1, bisect_right(self.times, u - 20 * NS)), bisect_right(self.times, u)
        ):
            gap = self.gaps[i - 1]
            if gap <= NS // 200:
                return
            if NS // 5 <= gap <= NS * 3 // 2:
                groups[self.times[i] > u - 10 * NS].append(gap)
                last = self.times[i]
        if last is None or last < u - 2 * NS or min(map(len, groups)) < 5:
            return
        early, late = map(median, groups)
        x = self.block(end - 100) + self.block(end) + [math.log(early / NS)]
        return x, math.log(early / late), self.p[end]


def copy_ends(a, b):
    # The latest mark is enough to test both completion and recency.
    ends = []
    for i, t in enumerate(a.times[:-4]):
        lo = bisect_left(b.times, t - 3 * NS)
        hi = min(len(b.times) - 4, bisect_right(b.times, t + 3 * NS))
        for j in range(lo, hi):
            if all(abs(a.gaps[i + k] - b.gaps[j + k]) <= 3_000_000 for k in range(4)):
                ends.append(max(a.times[i + 4], b.times[j + 4]))
    return sorted(ends)


def examples(first, second):
    copies = copy_ends(first, second)
    start = second.offset + 60 * NS
    stop = min(first.end, second.offset + second.end)
    step = 10 * NS
    for t in range(start + (-start % step), stop, step):
        if not (first.complete(t) and second.complete(t)):
            continue
        u = t - 5 * NS
        if bisect_right(copies, u) != bisect_right(copies, u - 30 * NS):
            continue
        left, right = first.history(u), second.history(u)
        if not (left and right):
            continue
        for b, (bx, bc, bp), (ax, ac, ap) in [
            (first, left, right),
            (second, right, left),
        ]:
            end = b.sample(t)
            if not b.p[end] >= 100 or t + step >= b.end + b.offset:
                continue
            own = bx + b.block(end, 50)
            both = own + ax + [abs(bp - ap)]
            y, repeat = b.activity(end + 100), b.activity(end)
            if np.isfinite([*both, y, repeat]).all():
                yield {
                    "date": b.name[5:8],
                    "B": b.name,
                    "t": t // NS,
                    "target": y,
                    "repeat": repeat,
                    "cue": ac,
                    "own": own + [bc],
                    "no_self": both,
                    "context": both + [bc],
                    "plus": both + [bc, ac],
                }


def predict(train, test, model):
    # Augment weighted least squares with one synthetic row per penalized slope.
    weights = np.concatenate(
        [np.full(len(d), 1 / (len(d) * len(train))) for d in train]
    )
    x = np.array([row[model] for d in train for row in d])
    y = np.array([row["target"] for d in train for row in d])
    center = weights @ x
    scale = np.sqrt(weights @ ((x - center) ** 2))
    scale[scale == 0] = 1
    design = np.column_stack((np.ones(len(y)), (x - center) / scale))
    penalty = np.eye(design.shape[1])[1:] * 0.1
    lhs = np.vstack((design * np.sqrt(weights[:, None]), penalty))
    rhs = np.r_[y * np.sqrt(weights), np.zeros(len(penalty))]
    beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
    return beta[0] + ((np.array([r[model] for r in test]) - center) / scale) @ beta[1:]


def rebuild(root, april, corrected):
    pairs = PAIRS if april else PAIRS[:-1]
    marks = read_marks(root, pairs)
    days = [
        list(examples(Tag(root, a, marks[a], 0, corrected), Tag(root, b, marks[b], dt, corrected)))
        for a, b, dt in pairs
    ]
    result = []
    for test in days:
        train = [day for day in days[:4] if day is not test]
        predictions = {key: predict(train, test, key) for key in MODELS}
        losses = []
        for key in (*MODELS, "repeat"):
            values = predictions[key] if key in predictions else [r[key] for r in test]
            mse = np.mean(
                [(v - r["target"]) ** 2 for v, r in zip(values, test, strict=True)]
            )
            losses.append(f"{key}={mse:.10f}")
        print(test[0]["date"], len(test), *losses)
        for i, row in enumerate(test):
            result.append(row | {k: v[i] for k, v in predictions.items()})
    return result


def indexed(rows):
    index = {}
    for row in rows:
        key = row["date"], row["B"], int(row["t"])
        if key in index:
            raise ValueError(f"Duplicate forecast {key}")
        index[key] = [float(row[k]) for k in FIELDS]
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("exports", type=Path, nargs="*")
    parser.add_argument("--write-dev", type=Path)
    parser.add_argument("--corrected", action="store_true")
    args = parser.parse_args()
    if args.write_dev and not args.exports:
        rows = rebuild(args.root, False, args.corrected)
        with args.write_dev.open("x", newline="") as out:
            writer = csv.DictWriter(out, ("date", "B", "t", *FIELDS))
            writer.writeheader()
            writer.writerows(rows)
        return
    if args.write_dev or len(args.exports) not in (1, 2):
        parser.error("Provide DEV.csv [APRIL.csv] or --write-dev FILE")
    ours = indexed(rebuild(args.root, len(args.exports) == 2, args.corrected))
    exports = []
    for i, path in enumerate(args.exports):
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                if (row["date"] == "091") != (i == 1):
                    raise ValueError(f"{row['date']} in wrong export")
                exports.append(row)
    theirs = indexed(exports)
    if ours.keys() != theirs.keys():
        missing, extra = ours.keys() - theirs.keys(), theirs.keys() - ours.keys()
        raise ValueError(f"Missing {sorted(missing)[:5]}, extra {sorted(extra)[:5]}")
    for key in ours:
        np.testing.assert_allclose(
            ours[key],
            theirs[key],
            atol=1e-8,
            rtol=0,
            equal_nan=False,
            err_msg=f"{key} {FIELDS}",
        )
    print(f"Matched {len(ours)} rows within 1e-8")


if __name__ == "__main__":
    main()
