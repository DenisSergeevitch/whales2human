"""T-153. Predict the pause after a marked buzz. Times are integer ms."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def utc(h, m, s=0):
    return ((h * 60 + m) * 60 + s) * 1000


# S148M recording origins in UTC. Continue past hour 24 on each deployment.
CLOCKS = {
    "199": {"sw05_199a": utc(11, 5, 47), "sw05_199b": utc(12, 43, 15),
            "sw05_199c": utc(14, 57, 12)},
    "182": {"sw17_182a": utc(16, 55, 53), "sw17_182b": utc(17, 17, 16)},
    "186": {"sw17_186a": utc(17, 3, 51), "sw17_186b": utc(23, 8, 58)},
}
WINDOWS = {
    "199": [(0, math.inf)],
    "182": [(utc(17, 36), utc(22, 18)), (utc(22, 58, 1), utc(24, 54)),
            (utc(25, 34, 1), utc(27, 28)), (utc(28, 8, 19), utc(29, 39))],
    "186": [(utc(23, 40), utc(28, 12)), (utc(28, 52, 1), utc(32, 32)),
            (utc(33, 12, 1), utc(34, 33))],
}


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    end: int
    pause: int | None
    rate: float
    depth: float
    speed: float
    effort: float

    @property
    def length(self):
        return (self.end - self.start) / 1000


def read(path, test):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the original Data Sheet 1 ZIP")
    tags = {tag: [] for day in CLOCKS if test or day == "199" for tag in CLOCKS[day]}
    with zipfile.ZipFile(path) as archive:
        data = archive.read("IsojunnoMiller_2018_btab.csv")
    for row in csv.DictReader(io.StringIO(data.decode())):
        tag = row["ind"]
        if tag not in tags:
            continue
        start = CLOCKS[tag[5:8]][tag] + round(float(row["sfromtot"]) * 1000)
        end = start + round(float(row["duration"]) * 1000)
        pause = None if row["pausedurl"] == "NA" else round(float(row["pausedurl"]) * 1000)
        fields = ("rMax", "depth_mean", "vspeed_mean", "odba_rms")
        values = [float(row[k]) if row[k] != "NA" else math.nan for k in fields]
        tags[tag].append(Buzz(row[""], tag, start, end, pause, *values))
    for events in tags.values():
        events.sort(key=lambda x: x.start)
        assert events and all(x.start < y.start for x, y in zip(events, events[1:]))
    return tags


@dataclass(frozen=True)
class Case:
    p: Buzz  # B history
    b: Buzz  # B at prediction
    q: Buzz  # A history
    a: Buzz  # A cue
    age: int

    def features(self, context):
        p, b, a = self.p, self.b, self.a
        x = [p.pause < 2000, math.log1p(p.pause / 1000), p.rate, math.log(p.length),
             p.depth, p.depth**2, p.speed, p.effort, math.log1p((b.start - p.end) / 1000)]
        if context:
            x += [math.log(a.length), a.depth, a.speed, a.effort, abs(a.depth - p.depth),
                  math.log1p(self.age / 1000)]
        return x

    @property
    def sign(self):
        return (self.a.rate > self.q.rate) - (self.a.rate < self.q.rate)


def select(tags, day, shift=0, details=False):
    events = [x for t in CLOCKS[day] for x in tags[t]]
    previous, following = {}, {}
    for tag in CLOCKS[day]:
        for x, y in zip(tags[tag], tags[tag][1:]):
            previous[y] = x
            following[x] = y

    def check(b):
        window = next(((lo, hi) for lo, hi in WINDOWS[day] if lo <= b.start < hi), None)
        if not window:
            return "outside"
        lo, hi = window
        p = previous.get(b)
        if not p or not 0 < b.start - p.end <= 600000:
            return "B history"
        candidates = [a for a in events if a.tag != b.tag
                      and 30000 <= b.start - a.end - shift <= 600000]
        if not candidates:
            return "no A"
        a = min(candidates, key=lambda x: (-x.end, x.tag))
        q = previous.get(a)
        if not q or not 0 < a.start - q.end <= 600000:
            return "A history"
        if min(p.start, q.start + shift) < lo or b.end + 2000 >= hi:
            return "boundary"
        if min(x.length for x in (a, q, b, p)) <= 0:
            return "duration"
        if any(abs(x.start + shift - y.start) <= 1000 and
               abs(x.end + shift - y.end) <= 1000 for x in (q, a) for y in (p, b)):
            return "copy"
        if any(x.pause is None or x.pause < 0 for x in (p, b)):
            return "pause missing"
        if any(x in following and x.end + x.pause > following[x].start for x in (p, b)):
            return "pause overlap"
        case = Case(p, b, q, a, b.start - a.end - shift)
        if not all(x.rate > 0 and math.isfinite(x.rate) for x in (q, a, p)):
            return "rate"
        if not all(map(math.isfinite, case.features(True))):
            return "movement"
        return case

    counts, cases = Counter(), []
    for b in events:
        result = check(b)
        if isinstance(result, Case):
            cases.append(result)
        else:
            counts[result] += 1
            if details:
                print("skip", b.key, result)
    print(day, "shift_ms", shift, "audits", len(events), "kept", len(cases), dict(counts))
    return cases


def outcomes(cases):
    return np.array([c.b.pause < 2000 for c in cases], dtype=float)


def fit(train, context):
    x = np.array([c.features(context) for c in train])
    y = outcomes(train)
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    coef = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))

    def predict(cases):
        features = np.array([c.features(context) for c in cases])
        return np.clip(y.mean() + ((features - center) / scale) @ coef, 0, 1)
    return predict


def score(cases, models, full=False, details=False):
    h, base = [model(cases) for model in models]
    y = outcomes(cases)
    signs = np.array([c.sign for c in cases])
    tags = np.array([c.b.tag for c in cases])
    sources = np.array([c.a.key for c in cases])
    hours = np.array([c.b.start // 3600000 for c in cases])

    def mean(values, keep=None):
        keep = np.ones(len(cases), bool) if keep is None else keep
        return np.mean([values[keep & (tags == t)].mean(axis=0) for t in sorted(set(tags[keep]))],
                       axis=0)

    def update(s):
        return np.clip(base + .05 * s, 0, 1)

    f = update(signs)
    errors = (np.column_stack([h, base, f, update(-signs)]) - y[:, None])**2
    gain = errors[:, 1] - errors[:, 2]
    print("H C F opposite", *("%.8f" % n for n in mean(errors)), "gain %.8f" % mean(gain))
    print("class changes", ((base >= .5) != (f >= .5)).sum(),
          "C and F misses", ((base >= .5) != y).sum(), ((f >= .5) != y).sum())

    # After training only. Bound the gain for any constant positive step.
    stops = np.where(signs > 0, 1 - base, np.where(signs < 0, base, 0))
    points = sorted({0., 1., *stops})
    steps = points.copy()
    for left, right in zip(points, points[1:]):
        active = stops > left
        if active.any():
            optimum = mean(active * signs * (y - base)) / mean(active)
            steps.append(np.clip(optimum, left, right))
    best = min((mean((np.clip(base + k * signs, 0, 1) - y)**2), k) for k in steps)
    print("hindsight step", best[1], "max saving", mean(errors[:, 1]) - best[0])
    # Post hoc controls for the shift in recorded pause lengths.
    repeat = np.array([.75 if c.p.pause < 2000 else .25 for c in cases])
    controls = np.column_stack([update(1), repeat, repeat + .05 * signs])
    print("always raise, repeat, repeat with cue", mean((controls - y[:, None])**2))
    zero = np.array([c.b.pause == 0 for c in cases])
    print("zeros", zero.sum(), "of", int(y.sum()), "short. Nonzero gain", mean(gain, ~zero))
    if details:
        print("case Bprev B Aprev A sign short H C F C_loss F_loss")
        for i, c in enumerate(cases):
            print("case", c.p.key, c.b.key, c.q.key, c.a.key, c.sign, int(y[i]),
                  *(f"{v:.12f}" for v in (h[i], base[i], f[i], *errors[i, 1:3])))
    if not full:
        return
    for t in sorted(set(tags)):
        k = tags == t
        print(t, "short", int(y[k].sum()), "/", k.sum(), "A buzzes", len(set(sources[k])),
              "losses", errors[k].mean(axis=0))
    print("reuse", Counter(sources).most_common(1), "wins/ties/losses",
          (gain > 0).sum(), (gain == 0).sum(), (gain < 0).sum())
    for s in (-1, 0, 1):
        print("sign", s, "short", int(y[signs == s].sum()), "/", (signs == s).sum())
    early = np.array([c.p.end + c.p.pause < c.a.start for c in cases])
    print("history before A", early.sum(), "gain", mean(gain, early))
    for label, group in (("hour", hours), ("A", sources), ("B", tags)):
        gains = [mean(gain, group != value) for value in sorted(set(group))]
        print("omit", label, len(gains), min(gains), max(gains))

    # Each used A buzz keeps the same sign across all its B forecasts.
    rotations = []
    for tag in sorted(set(tags)):
        cues = sorted({c.a: c.sign for c in cases if c.a.tag == tag}.items(),
                      key=lambda pair: pair[0].start)
        keys, values = zip(*cues)
        rotations.append([dict(zip(keys, np.roll(values, n))) for n in range(len(keys))])
    tail = total = 0
    for pair in product(*rotations):
        mapping = {key: value for part in pair for key, value in part.items()}
        rotated = update(np.array([mapping[c.a] for c in cases]))
        tail += mean(errors[:, 1] - (rotated - y)**2) >= mean(gain) - 1e-12
        total += 1
    print("rotation tail", tail, "/", total)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = read(args.archive, args.test)
    train = select(tags, "199", details=args.details)
    models = [fit(train, context) for context in (False, True)]
    score(train, models, details=args.details)
    if args.test:
        for day in ("182", "186"):
            score(select(tags, day, details=args.details), models, True, args.details)
            for shift in (-10000, 10000):
                score(select(tags, day, shift), models)


if __name__ == "__main__":
    main()
