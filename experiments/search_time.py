"""T-127. Forecast the next marked feeding buzz. See search-time-plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
from math import isfinite, log, log1p
from pathlib import Path
from zipfile import ZipFile

import numpy as np


DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# Printed attachment labels and fixed UTC windows. Hours >23 continue past midnight.
GROUPS = {
    "sw05_199": (["13:05:47", "14:43:15", "16:57:12"], [("00:00:00", "48:00:00")]),
    "sw17_182": (["17:00:35", "17:17:16"], [
        ("17:36:00", "22:18:00"), ("22:58:01", "24:54:00"),
        ("25:34:01", "27:28:00"), ("28:08:19", "29:39:00")]),
    "sw17_186": (["17:03:51", "23:08:53"], [
        ("23:40:00", "28:12:00"), ("28:52:01", "32:32:00"),
        ("33:12:01", "34:33:00")]),
}
# S148M Start_UTC minus sfromtot, relative to the labels above (seconds).
OFFSETS = {
    "sw05_199a": -7200, "sw05_199b": -7200, "sw05_199c": -7200,
    "sw17_182a": -282, "sw17_182b": 0, "sw17_186a": 0, "sw17_186b": 5,
}


def clock(text):
    h, m, s = map(int, text.split(":"))
    return ((h * 60 + m) * 60 + s) * 1000


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    end: int
    depth: float
    speed: float
    classified: bool
    fine: bool

    def features(self):
        return log((self.end - self.start) / 1000), self.depth, self.speed


def read(path, test, attachment=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected Data Sheet 1 ZIP from S101B")
    series = defaultdict(list)
    with ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        for row in csv.DictReader(io.TextIOWrapper(f)):
            tag = row["ind"]
            if tag[:-1] not in GROUPS or (not test and not tag.startswith("sw05")):
                continue
            origin = clock(GROUPS[tag[:-1]][0]["abc".index(tag[-1])])
            if not attachment:
                origin += 1000 * OFFSETS[tag]
            t, d = float(row["sfromtot"]), float(row["duration"])
            if not (isfinite(t) and isfinite(d) and d > 0):
                raise ValueError(row[""])
            series[tag].append(Buzz(row[""], tag, origin + round(t * 1000),
                                    origin + round((t + d) * 1000),
                                    float(row["depth_mean"].replace("NA", "nan")),
                                    float(row["vspeed_mean"].replace("NA", "nan")),
                                    row["buzztype"] != "NA", row["filtBool1"] == "TRUE"))
    for events in series.values():
        events.sort(key=lambda b: b.start)
        assert len({b.start for b in events}) == len(events)
    return series


@dataclass(frozen=True)
class Trial:
    b: Buzz
    a: Buzz
    previous_b: Buzz
    previous_a: Buzz
    following: Buzz
    age: int
    earlier: bool

    @property
    def wait(self):
        return (self.following.start - self.b.end) / 1000

    @property
    def pace(self):
        return log1p((self.a.start - self.previous_a.end) / 1000)

    def inputs(self, onset=False):
        motion = self.previous_b if onset else self.b
        return [log1p((self.b.start - self.previous_b.end) / 1000),
                *motion.features(), motion.depth**2, *self.a.features(),
                abs(motion.depth - self.a.depth), log1p(self.age / 1000)]


def select(series, group, shift=0, *, audit=False):
    clocks, windows = GROUPS[group]
    tags = [group + letter for letter in "abc"[:len(clocks)]]
    periods = [(clock(s), clock(e)) for s, e in windows]
    excluded = {}
    trials = []
    for tag in tags:
        others = [(a, j) for name in tags if name != tag
                  for j, a in enumerate(series[name])]
        for i, b in enumerate(series[tag]):
            period = next(((s, e) for s, e in periods if s <= b.start and b.end < e), None)
            if period is None:
                excluded[b.key] = "outside"
                continue
            lo, hi = period
            prev = series[tag][i - 1] if i else None
            if not prev or prev.start < lo or not 0 < b.start - prev.end <= 600000:
                excluded[b.key] = "B_history"
                continue
            pair = min(((a, j) for a, j in others
                        if 30000 <= b.start - (a.end + shift) <= 600000),
                       key=lambda item: (-item[0].end, item[0].tag), default=None)
            if pair is None:
                excluded[b.key] = "no_A"
                continue
            a, j = pair
            old = series[a.tag][j - 1] if j else None
            if not old or old.start + shift < lo or not 0 < a.start - old.end <= 600000:
                excluded[b.key] = "A_history"
                continue
            if not all(map(isfinite, (a.depth, a.speed, b.depth, b.speed))):
                excluded[b.key] = "sensors"
                continue
            # Only now look for a mark to score. Missing follow-up is not a long wait.
            if i + 1 == len(series[tag]):
                excluded[b.key] = "last"
                continue
            after = series[tag][i + 1]
            if after.start >= hi or after.start <= b.end:
                excluded[b.key] = "boundary" if after.start >= hi else "overlap"
                continue
            trials.append(Trial(b, a, prev, old, after, b.start - a.end - shift,
                                prev.end < a.start + shift))
    if audit:
        return {r.b.key: r for r in trials}, excluded
    print(group, shift, "inventory", sum(len(series[t]) for t in tags), dict(Counter(excluded.values())),
          "scored", len(trials), "capped", sum(r.wait > 600 for r in trials))
    return trials


def compare_clocks(path):
    """Track every original and newly eligible B, re-timing the old A even if dropped."""
    original = read(path, True, attachment=True)
    corrected = read(path, True)
    marks = {b.key: b for events in corrected.values() for b in events}
    print("B,change,old_A,new_A,old_lead_s,old_A_to_start_s,old_A_to_end_s,new_lead_s,exclusion")
    for group in ("sw17_182", "sw17_186"):
        before, old_excluded = select(original, group, audit=True)
        after, new_excluded = select(corrected, group, audit=True)
        for key in sorted(before.keys() | after.keys(), key=lambda k: (marks[k].start, k)):
            old, new = before.get(key), after.get(key)
            if old and new:
                change = "same" if old.a.key == new.a.key else "replaced"
            else:
                change = "lost" if old else "added"
            old_end = marks[old.a.key].end if old else None
            print(key, change, old.a.key if old else "", new.a.key if new else "",
                  old.age / 1000 if old else "",
                  (marks[key].start - old_end) / 1000 if old else "",
                  (marks[key].end - old_end) / 1000 if old else "",
                  new.age / 1000 if new else "",
                  new_excluded.get(key, old_excluded.get(key, "")), sep=",")


def arrays(rows, onset=False):
    x = np.array([r.inputs(onset) for r in rows])
    assert np.isfinite(x).all()
    waits = [(r.following.start - r.b.start) / 1000 if onset else r.wait for r in rows]
    return x, np.log1p(np.minimum(600, waits))


def ridge(x, y):
    center, sd = x.mean(axis=0), x.std(axis=0)
    scale = np.where(sd > 0, sd, 1)
    z = (x - center) / scale
    coef = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (y - y.mean()))
    return lambda v: y.mean() + ((v - center) / scale) @ coef


def clip(v):
    return np.clip(v, 0, log1p(600))


def weights(rows):
    counts = Counter(r.b.tag for r in rows)
    return np.array([1 / (len(counts) * counts[r.b.tag]) for r in rows])


def rotations(rows, base, y, context=None):
    # Each sender contributes a vector of weighted losses, one per offset.
    # Combine by addition so even the three-tag development group is exact.
    losses = np.zeros(1)
    w = weights(rows)
    for tag in sorted({r.a.tag for r in rows}):
        idx = [i for i, r in enumerate(rows) if r.a.tag == tag]
        values = {rows[i].a: rows[i].pace for i in idx}
        order = sorted(values, key=lambda a: a.start)
        ids = {a: i for i, a in enumerate(order)}
        positions = [ids[rows[i].a] for i in idx]
        gaps = np.array([values[a] for a in order])
        if context:
            x = arrays([rows[i] for i in idx])[0]
            attrs = np.array([a.features() for a in order])
        loss = []
        for k in range(len(order)):
            if context:
                x[:, 5:8] = np.roll(attrs, k, axis=0)[positions]
                x[:, 8] = abs(x[:, 2] - x[:, 6])
                pred = clip(context(x))
            else:
                pred = clip(base[idx] + 0.1 * np.roll(gaps, k)[positions])
            loss.append(w[idx] @ (pred - y[idx])**2)
        losses = np.add.outer(losses, loss).ravel()
    print("context" if context else "pace", "rotation tail",
          np.count_nonzero(losses <= losses[0] + 1e-12),
          "/", losses.size, "mean loss", round(losses.mean(), 8))


def best_weight(c, diff, y, w):
    """Best possible loss in retrospect along the fixed direction, after clipping."""
    cuts = {0., 1.}
    for level in (0., log1p(600)):
        slopes = diff != 0
        crossings = (level - c[slopes]) / diff[slopes]
        cuts.update(k for k in crossings if 0 < k < 1)
    points = sorted(cuts)
    candidates = list(points)
    for left, right in zip(points, points[1:]):
        mid = c + (left + right) / 2 * diff
        active = (mid > 0) & (mid < log1p(600))
        denom = w[active] @ diff[active]**2
        if denom:
            k = (w[active] * diff[active]) @ (y - c)[active] / denom
            if left < k < right:
                candidates.append(k)
    return min((w @ (clip(c + k * diff) - y)**2, k) for k in candidates)


def diagnostics(rows, c, y, b_gap, train_mean, gain):
    a_gap = np.array([r.pace for r in rows])
    w = weights(rows)
    for label, delta in [("A only", a_gap - train_mean), ("B only", train_mean - b_gap)]:
        print(label, round(w @ (clip(c + 0.1 * delta) - y)**2, 8))
    best, k = best_weight(c, a_gap - b_gap, y, w)
    print("minimum loss", round(best, 8), "weight", round(k, 8))
    hours = np.array([r.b.end // 3600000 for r in rows])
    gains = []
    for hour in sorted(set(hours)):
        keep = hours != hour
        if keep.any():
            gains.append(weights([r for r, ok in zip(rows, keep) if ok]) @ gain[keep])
    if gains:
        print("hour deletions", len(gains), round(min(gains), 8), round(max(gains), 8))
        for hour, reduced in zip(sorted(set(hours)), gains):
            if reduced * (w @ gain) < 0:
                print("sign change omitting UTC hour from deployment midnight", hour,
                      "gain", round(reduced, 8))


def score(rows, history, context, train_mean, details=False, checks=True, onset=False):
    if not rows:
        return
    x, y = arrays(rows, onset)
    c = context(x)
    change = 0.1 * (np.array([r.pace for r in rows]) - x[:, 0])
    pred = clip(np.column_stack([history(x[:, :5]), c, c + change, c - change]))
    error = (pred - y[:, None])**2
    gain = error[:, 1] - error[:, 2]

    def show(label, idx):
        if not idx:
            print(label, "no cases")
            return
        mse = weights([rows[i] for i in idx]) @ error[idx]
        print(label, len(idx), *(f"{v:.8f}" for v in mse),
              "gain", f"{mse[1] - mse[2]:+.8f}", "wins/losses",
              sum(gain[idx] > 1e-12), sum(gain[idx] < -1e-12))

    show("onset H C F opposite" if onset else "H C F opposite", list(range(len(rows))))
    if not checks:
        return
    for tag in sorted({r.b.tag for r in rows}):
        show(tag, [i for i, r in enumerate(rows) if r.b.tag == tag])
    reuse = Counter(r.a.key for r in rows)
    print("distinct A", len(reuse), "max reuse", max(reuse.values()))
    for key in sorted(k for k in reuse if reuse[k] == max(reuse.values())):
        show("omit " + key, [i for i, r in enumerate(rows) if r.a.key != key])
    show("earlier", [i for i, r in enumerate(rows) if r.earlier])
    show("classified", [i for i, r in enumerate(rows) if all(b.classified for b in
                        (r.previous_a, r.a, r.previous_b, r.b, r.following))])
    print("both fine", sum(r.a.fine and r.b.fine for r in rows))
    rotations(rows, c - 0.1 * x[:, 0], y)
    diagnostics(rows, c, y, x[:, 0], train_mean, gain)
    if details:
        for r, p, g in zip(rows, pred, gain):
            print("trial", r.b.key, r.a.key, r.previous_b.key, r.previous_a.key,
                  r.following.key, int(r.earlier), f"{r.wait:.3f}",
                  *(f"{v:.9f}" for v in np.expm1(p)), f"{g:+.9f}")
    earlier = [i for i, r in enumerate(rows) if r.earlier]
    omissions = []
    for key in sorted({rows[i].a.key for i in earlier}):
        keep = [i for i in earlier if rows[i].a.key != key]
        if keep:
            omissions.append((weights([rows[i] for i in keep]) @ gain[keep], key))
    if omissions:
        print("earlier deletion range", *min(omissions), *max(omissions))
    rotations(rows, None, y, context)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--attachment", action="store_true", help="replay the superseded labels")
    parser.add_argument("--compare-clocks", action="store_true", help="write the 2017 pair audit as CSV")
    args = parser.parse_args()
    if args.compare_clocks:
        if args.attachment or args.details or args.test:
            parser.error("Use --compare-clocks alone for the two 2017 groups")
        compare_clocks(args.archive)
        return
    series = read(args.archive, args.test, args.attachment)
    train = select(series, "sw05_199")
    x, y = arrays(train)
    history, context = ridge(x[:, :5], y), ridge(x, y)
    train_mean = np.mean([r.pace for r in train])
    x0, y0 = arrays(train, onset=True)
    history0, context0 = ridge(x0[:, :5], y0), ridge(x0, y0)
    for group in GROUPS:
        if group != "sw05_199" and not args.test:
            break
        rows = train if group == "sw05_199" else select(series, group)
        score(rows, history, context, train_mean, args.details)
        score(rows, history0, context0, train_mean, checks=False, onset=True)
        for shift in (-10000, 10000):
            score(select(series, group, shift), history, context, train_mean, checks=False)


if __name__ == "__main__":
    main()
