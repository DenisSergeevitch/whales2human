"""Cross-tag forecast of pitch variability. See buzz-peaks-plan.md."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np


SHA256 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
TRAIN, JUL1, JUL5 = "2005-07-18", "2017-07-01", "2017-07-05"
# Historical attachment labels. Hours >23 continue into the following day.
ON = {TRAIN: {"sw05_199a": "13:05:47", "sw05_199b": "14:43:15", "sw05_199c": "16:57:12"},
      JUL1: {"sw17_182a": "17:00:35", "sw17_182b": "17:17:16"},
      JUL5: {"sw17_186a": "17:03:51", "sw17_186b": "23:08:53"}}
# S148M: recording origin (UTC) minus the attachment label in seconds.
# A shared shift in 2005 does not change any training intervals.
CORRECTION = {"sw05_199a": -7200, "sw05_199b": -7200, "sw05_199c": -7200,
              "sw17_182a": -282, "sw17_182b": 0, "sw17_186a": 0, "sw17_186b": 5}
OFF = {JUL1: "30:00:52", JUL5: "35:46:32"}
RUNS = {JUL1: [("22:18:00", "22:58:01"), ("24:54:00", "25:34:01"),
               ("27:28:00", "28:08:19"), ("29:39:00", "30:19:01")],
        JUL5: [("28:12:00", "28:52:01"), ("32:32:00", "33:12:01"),
               ("34:33:00", "35:13:19"), ("36:37:00", "37:17:01")]}


def seconds(clock):
    h, m, s = map(int, clock.split(":"))
    return 3600*h + 60*m + s


@dataclass(frozen=True)
class Buzz:
    day: str
    tag: str
    key: str
    start: float
    duration: float
    pitch: float
    effort: float
    speed: float
    depth: float
    rate: float
    peaks: float
    fine: bool
    included: bool

    @property
    def end(self):
        return round(self.start + self.duration, 6)

    def valid(self):
        values = (self.duration, self.pitch, self.effort, self.speed,
                  self.depth, self.rate, self.peaks)
        return (all(map(math.isfinite, values)) and min(self.duration, self.rate) > 0
                and min(self.pitch, self.effort, self.peaks) >= 0)

    def features(self, age):
        return [math.sqrt(self.pitch), math.log1p(self.effort), self.speed, self.depth,
                self.depth**2, math.log(self.duration), self.rate, int(self.fine),
                math.log1p(age)]


def read(path, test, attachment=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Check Data Sheet 1 release")
    tags = {tag: day for day in ON if day == TRAIN or test for tag in ON[day]}
    records = defaultdict(list)
    with zipfile.ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f, newline="")):
            tag = r["ind"]
            if tag not in tags:
                continue
            day = tags[tag]
            origin = seconds(ON[day][tag]) + (0 if attachment else CORRECTION[tag])
            start = origin + float(r["sfromtot"])
            # Round away CSV representation noise at inclusive window boundaries.
            duration = round(float(r["duration"]), 6)
            values = [float(r[k]) if r[k] not in ("NA", "") else math.nan
                      for k in ("pitch_var", "odba_rms", "vspeed_mean", "depth_mean",
                                "rMax", "repChange")]
            records[day].append(Buzz(day, tag, r[""], round(start, 6), duration, *values,
                                     r["filtBool1"] == "TRUE", r["buzztype"] not in ("", "NA")))
    return records


@dataclass(frozen=True)
class Case:
    b: Buzz
    p: Buzz
    a: Buzz
    shift: int

    def x(self):
        t = self.b.start
        own = self.p.features(t - self.p.end) + [math.log1p(self.p.peaks)]
        other = self.a.features(t - self.a.end - self.shift)
        return own + other + [abs(self.a.depth - self.p.depth), math.log1p(self.a.peaks)]

    def clean(self):
        return not any(min(self.p.start, self.a.start) <= seconds(end)
                       and self.b.end >= seconds(start) for start, end in RUNS[self.b.day])


def select(records, day, shift=0, details=False):
    previous = {}
    counts = Counter()
    stops = seconds(OFF[day]) if day in OFF else math.inf
    rows = records[day]
    cases = []
    for b in sorted(rows, key=lambda x: (x.start, x.key)):
        p = previous.get(b.tag)
        previous[b.tag] = b  # even excluded rows block substitution of an older buzz
        t = b.start
        if t >= stops:
            reason = "detached"
        elif p is None or not 0 < round(t - p.end, 6) <= 600:
            reason = "history"
        else:
            eligible = (r for r in rows if r.tag != b.tag
                        and 30 <= round(t - r.end - shift, 6) <= 600)
            a = min(eligible, key=lambda r: (-r.end, r.key), default=None)
            if a is None:
                reason = "no_A"
            elif not all(r.included for r in (b, p, a)):
                reason = "unclassified"
            elif not all(r.valid() for r in (b, p, a)):
                reason = "invalid"
            else:
                cases.append(Case(b, p, a, shift))
                reason = "scored"
        counts[reason] += 1
        if details and reason != "scored":
            print("skip", shift, b.key, reason)
    print("inventory", day, shift, len(rows), dict(counts))
    return cases


def fit(cases, n, cue=False):
    x = np.array([c.x()[:n] for c in cases])
    y = (np.log1p([c.a.peaks for c in cases]) if cue
         else np.sqrt([c.b.pitch for c in cases]))
    mu, sd = x.mean(axis=0), x.std(axis=0)
    z = (x - mu) / np.where(sd > 0, sd, 1)
    z[:, sd == 0] = 0
    slopes = np.linalg.solve(z.T @ z + 10*np.eye(n), z.T @ (y - y.mean()))
    if n == 21:
        print("peaks standardized slope", format(slopes[-1], ".12f"))
    beta = slopes / np.where(sd > 0, sd, 1)
    return y.mean() - mu @ beta, beta


def predict(cases, models, details=False):
    x = np.array([c.x() for c in cases])
    y = np.sqrt([c.b.pitch for c in cases])
    preds = [x[:, 0]] + [np.clip(intercept + x[:, :len(beta)] @ beta, 0, 1)
                         for intercept, beta in models]
    losses = (np.array(preds).T - y[:, None])**2
    if details:
        print("case shift B P A age_s target repeat history context peaks context_SE peaks_SE")
        for i, c in enumerate(cases):
            print("case", c.shift, c.b.key, c.p.key, c.a.key,
                  round(c.b.start - c.a.end - c.shift, 6),
                  *(f"{v:.12f}" for v in [y[i], *[p[i] for p in preds], *losses[i, 2:]]))
    return losses


def weights(cases):
    counts = Counter(c.b.tag for c in cases)
    tags = {c.b.tag: c.b.day for c in cases}
    size = Counter(tags.values())
    return np.array([1 / (len(size)*size[c.b.day]*counts[c.b.tag]) for c in cases])


def report(label, cases, losses, keep=lambda c: True):
    index = [i for i, c in enumerate(cases) if keep(c)]
    if not index:
        print(label, "no cases")
        return
    selected = [cases[i] for i in index]
    w = weights(selected)
    mse = w @ losses[index]
    change = losses[index, 2] - losses[index, 3]
    gain = mse[2] - mse[3]
    print(label, len(index), len({c.a.key for c in selected}),
          *(f"{v:.10f}" for v in [*mse, gain]),
          int(sum(change > 0)), int(sum(change < 0)))
    return gain


def breakdown(cases, losses):
    print("group N unique_A repeat history context peaks gain wins losses")
    for day in sorted({c.b.day for c in cases}):
        report(day, cases, losses, lambda c: c.b.day == day)
    for tag in sorted({c.b.tag for c in cases}):
        report(tag, cases, losses, lambda c: c.b.tag == tag)


def best_clipped_loss(base, r, y, w):
    """Hindsight lower bound for weighted MSE of clip(base + k*r, 0, 1)."""
    move = r != 0
    points = np.unique([(edge - base[move]) / r[move] for edge in (0, 1)])

    def loss(k):
        return w @ (np.clip(base + k*r, 0, 1) - y)**2

    best = loss(0)
    for k in points:  # Outside the extreme breakpoints predictions are constant.
        best = min(best, loss(k))
    for lo, hi in zip(points, points[1:]):
        mid = base + (lo + hi)/2*r
        active = w * ((mid > 0) & (mid < 1))
        curvature = active @ (r*r)
        if curvature > 0:
            vertex = (active @ (r*(y-base))) / curvature
            if lo < vertex < hi:
                best = min(best, loss(vertex))
    return best


def direction(cases, models, cue_model):
    """Challenge the sign learned on the training day, without refitting on test."""
    x = np.array([c.x() for c in cases])
    y = np.sqrt([c.b.pitch for c in cases])
    intercept, beta = cue_model
    r = x[:, -1] - (intercept + x[:, :-1] @ beta)
    base, full = [a + x[:, :len(b)] @ b for a, b in models[1:]]
    np.testing.assert_allclose(full - base, models[-1][1][-1]*r, atol=1e-12)
    w = weights(cases)
    mirror = np.clip(2*base - full, 0, 1)
    print("direction", cases[0].b.day, "E[R*error]", f"{w @ (r*(y-base)):.10f}",
          "E[R^2]", f"{w @ (r*r):.10f}", "mirror MSE", f"{w @ (mirror-y)**2:.10f}",
          "clipped base/full", *(sum(p != np.clip(p, 0, 1)) for p in (base, full)))
    for label, mask in [("all", np.ones(len(cases), dtype=bool)),
                        ("buffer", np.array([c.b.start - c.p.end >= 30 for c in cases]))]:
        w = weights([c for c, keep in zip(cases, mask) if keep])
        best = best_clipped_loss(base[mask], r[mask], y[mask], w)
        original = w @ (np.clip(base[mask], 0, 1) - y[mask])**2
        print("hindsight", cases[0].b.day, label, f"min MSE {best:.10f}",
              f"max saving {100*(1-best/original):.6f}%")


def rotations(cases, model, observed):
    # Shift one value per source buzz, even when it informed many forecasts.
    sources = sorted({c.a for c in cases}, key=lambda a: (a.tag, a.start, a.key))
    lookup = {a: i for i, a in enumerate(sources)}
    groups = defaultdict(list)
    for i, a in enumerate(sources):
        band = int(a.depth >= 300) + int(a.depth >= 800)
        groups[a.tag, band, a.duration >= 15].append(i)
    rng = np.random.default_rng(42)
    values = np.array([math.log1p(a.peaks) for a in sources])
    permuted = np.empty((len(sources), 999))
    varying = 0
    for _, ids in sorted(groups.items()):
        if len(set(values[ids])) > 1:
            varying += len(ids)
        offsets = rng.integers(len(ids), size=999)
        permuted[ids] = values[ids][(np.arange(len(ids))[:, None] + offsets) % len(ids)]

    intercept, beta = model
    fixed = np.array([c.x()[:-1] for c in cases]) @ beta[:-1] + intercept
    shifted = permuted[[lookup[c.a] for c in cases]]
    preds = np.clip(fixed[:, None] + shifted*beta[-1], 0, 1)
    y = np.sqrt([c.b.pitch for c in cases])
    w = weights(cases)
    gains = w @ (observed[:, 2, None] - (preds - y[:, None])**2)
    real = w @ (observed[:, 2] - observed[:, 3])
    tail = (1 + sum(gains >= real - 1e-14)) / 1000
    print("rotation", "varying", varying, "of", len(sources),
          "gain 2.5/50/97.5%", *(f"{v:.10f}" for v in np.quantile(gains, [.025, .5, .975])),
          "tail", f"{tail:.3f}")


def challenge(cases, losses, records, model):
    def adjacent(c):
        return c.p.end < c.a.end and not any(
            r.tag == c.a.tag and c.a.start < r.start <= c.b.start for r in records[c.b.day])

    for day in (JUL1, JUL5):
        inside = sum(any(r.tag == c.a.tag and 0 < c.b.start - r.end < 30
                         for r in records[day]) for c in cases if c.b.day == day)
        print("other end inside guard", day, inside)
        used = Counter(c.a.key for c in cases if c.b.day == day)
        for top, n in used.items():
            if n == max(used.values()):
                report(f"omit {top} x{n}", cases, losses, lambda c: c.a.key != top)
        for tag in ON[day]:
            report("omit " + tag, cases, losses, lambda c: c.b.tag != tag)
        for hour in sorted({int(c.b.start//3600) for c in cases if c.b.day == day}):
            report(f"omit {day}+{hour}h", cases, losses,
                   lambda c: c.b.day != day or int(c.b.start//3600) != hour)
    first = {}
    for c in cases:
        first.setdefault(c.a, c)
    for label, keep in [("first", lambda c: c == first[c.a]),
                        ("adjacent", adjacent),
                        ("fine", lambda c: c.a.fine),
                        ("recent", lambda c: c.p.start > c.a.end),
                        ("buffer", lambda c: c.b.start - c.p.end >= 30),
                        ("clean", Case.clean)]:
        report(label, cases, losses, keep)
        for day in (JUL1, JUL5):
            report(label + " " + day, cases, losses, lambda c: keep(c) and c.b.day == day)
    index = [i for i, c in enumerate(cases) if adjacent(c)]
    subset = [cases[i] for i in index]
    print("post hoc adjacency only")
    breakdown(subset, losses[index])
    rotations(subset, model, losses[index])
    changes = losses[index, 2] - losses[index, 3]
    omissions = []
    for i, case in enumerate(subset):
        remaining = subset[:i] + subset[i+1:]
        omissions.append((weights(remaining) @ np.delete(changes, i), case.b.key))
    for gain, key in (min(omissions), max(omissions)):
        print("adjacency omit", key, "gain", f"{gain:.10f}")


def compare_clocks(old, new, details):
    """Join by target, including changes to eligibility and the age of the old donor."""
    for day in (TRAIN, JUL1, JUL5):
        current = {r.key: r for r in new[day]}
        for shift in ((0,) if day == TRAIN else (0, -15, 15)):
            before, after = [{c.b.key: c for c in select(data, day, shift)}
                             for data in (old, new)]
            changes, windows = Counter(), Counter()
            for key in sorted(before.keys() | after.keys()):
                a, b = before.get(key), after.get(key)
                if a and b:
                    assert a.p.key == b.p.key
                    status = "same" if a.a.key == b.a.key else "changed"
                else:
                    status = "lost" if a else "added"
                changes[status] += 1
                age = "-"
                if a:
                    age = round(current[key].start-current[a.a.key].end-shift, 6)
                    windows["future" if age < 0 else "early" if age < 30 else
                            "late" if age > 600 else "inside"] += 1
                if details:
                    print("donor", shift, key, status, a.a.key if a else "-",
                          b.a.key if b else "-", age,
                          round(b.b.start-b.a.end-shift, 6) if b else "-")
            print("migration", day, shift, dict(changes), "old on corrected", dict(windows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--details", action="store_true")
    clock = parser.add_mutually_exclusive_group()
    clock.add_argument("--attachment", action="store_true", help="superseded reconstruction")
    clock.add_argument("--compare-clocks", action="store_true", help="audit all donor changes")
    args = parser.parse_args()
    if args.compare_clocks:
        compare_clocks(read(args.archive, True, True), read(args.archive, True), args.details)
        return
    records = read(args.archive, args.test, args.attachment)
    training = select(records, TRAIN, details=args.details)
    models = [fit(training, n) for n in (10, 20, 21)]
    breakdown(training, predict(training, models, args.details))
    if args.test:
        for shift in (0, -15, 15):
            cases = [c for day in (JUL1, JUL5)
                     for c in select(records, day, shift, args.details)]
            losses = predict(cases, models, args.details)
            breakdown(cases, losses)
            report(f"test {shift:+d}s", cases, losses)
            if shift == 0:
                rotations(cases, models[-1], losses)
                challenge(cases, losses, records, models[-1])
                cue_model = fit(training, 20, cue=True)
                for day in (JUL1, JUL5):
                    direction([c for c in cases if c.b.day == day], models, cue_model)


if __name__ == "__main__":
    main()
