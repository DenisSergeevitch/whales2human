"""T-101. Predict activity in an annotated pursuit, conditional on its start."""
import argparse
import csv
import hashlib
import io
import math
import random
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def sec(t):
    h, m, s = map(int, t.split(":"))
    return 3600*h + 60*m + s


ON = {"sw05_199a": sec("13:05:47"), "sw05_199b": sec("14:43:15"),
      "sw05_199c": sec("16:57:12"), "sw17_182a": sec("17:00:35"),
      "sw17_182b": sec("17:17:16"), "sw17_186a": sec("17:03:51"),
      "sw17_186b": sec("23:08:53")}
OFF = {"sw17_182": sec("30:00:52"), "sw17_186": sec("35:46:32")}
RUNS = {"sw17_182": [("22:18:00", "22:58:01"), ("24:54:00", "25:34:01"),
                     ("27:28:00", "28:08:19"), ("29:39:00", "30:19:01")],
        "sw17_186": [("28:12:00", "28:52:01"), ("32:32:00", "33:12:01"),
                     ("34:33:00", "35:13:19"), ("36:37:00", "37:17:01")]}


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: float
    duration: float
    effort: float
    rate: float
    depth: float
    speed: float
    included: bool
    fine: bool

    @property
    def end(self):
        return self.start + self.duration

    @property
    def valid(self):
        return (self.included and min(self.duration, self.effort, self.rate) > 0
                and all(map(math.isfinite, (self.duration, self.effort, self.rate,
                                            self.depth, self.speed))))

    @property
    def y(self):
        return math.log(self.effort)

    def state(self):
        return math.log(self.duration), self.depth, self.depth**2, self.speed

    def baseline(self, previous):
        return (previous.y, previous.rate, *previous.state(),
                math.log1p(self.start - previous.end))

    def acoustic(self):
        return self.y, *self.state()


def read(path, transfer):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check Data Sheet 1 release")
    by_tag = defaultdict(list)
    counts = Counter()
    with zipfile.ZipFile(path) as archive, archive.open("IsojunnoMiller_2018_btab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            tag = r["ind"]
            if tag == "NA":
                counts["padding"] += 1
                continue
            if tag[:-1] in OFF and not transfer:
                continue
            vals = [float(r[k]) if r[k] != "NA" else math.nan
                    for k in ("duration", "odba_rms", "rMax", "depth_mean", "vspeed_mean")]
            b = Buzz(r[""], tag, ON.get(tag, 0) + float(r["sfromtot"]), *vals,
                     r["buzztype"] != "NA", r["filtBool1"] == "TRUE")
            by_tag[tag].append(b)
            counts.update(rows=1, coarse=b.included, valid=b.valid, fine=b.fine)
    print("loaded", len(by_tag), dict(counts))
    for group in by_tag.values():
        group.sort(key=lambda b: b.start)
        assert all(a.start < b.start and a.end >= a.start for a, b in zip(group, group[1:]))
    return by_tag


def ridge(data):
    x, y = zip(*data)
    mu, sd = np.mean(x, axis=0), np.std(x, axis=0)
    z = (x - mu)/sd
    slope = np.linalg.solve(z.T @ z + 10*np.eye(len(mu)), z.T @ (y - np.mean(y)))
    intercept = np.mean(y)
    return lambda v: intercept + ((v - mu)/sd) @ slope


def recent(b, p):
    return p.valid and 0 < b.start - p.end <= 600


def fit(rows):
    tags = sorted(set(rows) - set(ON))
    train = [b for tag in tags for b in rows[tag] if b.valid]
    pairs = [(b.baseline(p), b.y) for tag in tags
             for p, b in zip(rows[tag], rows[tag][1:]) if b.valid and recent(b, p)]
    rate = ridge([(b.acoustic(), b.rate) for b in train])
    sd = np.std([b.rate - rate(b.acoustic()) for b in train])
    y = [b.y for b in train]
    print("training tags / buzzes / histories", len(tags), len(train), len(pairs),
          "rate residual SD", round(float(sd), 5))
    return ridge(pairs), rate, sd, np.mean(y), np.std(y)


@dataclass
class Case:
    b: Buzz
    p: Buzz
    a: Buzz
    c: float
    shared: float


def windows(day, rows, models, offset=0):
    base, _, _, mu, sd = models
    group = [tag for tag in ON if tag.startswith(day)]
    counts = Counter()
    result = []
    for tag in group:
        donors = sorted((a for other in group if other != tag for a in rows[other]),
                        key=lambda a: (a.end, a.key), reverse=True)
        for i, b in enumerate(rows[tag]):
            t = b.start
            if not b.valid:
                counts["excluded_or_invalid"] += 1
            elif t >= OFF.get(day, math.inf):
                counts["past_pair"] += 1
            elif i == 0 or not recent(b, rows[tag][i-1]):
                counts["no_history"] += 1
            else:
                p = rows[tag][i-1]
                a = next((v for v in donors if 30 <= t-v.end-offset <= 600), None)
                if a is None:
                    counts["no_recent_donor"] += 1
                elif not a.valid:
                    counts["excluded_donor"] += 1
                else:
                    counts["scored"] += 1
                    result.append(Case(b, p, a, base(b.baseline(p)),
                                       .1*np.clip((a.y-mu)/sd, -2, 2)))
    if not offset:
        print(day, "audited", sum(counts.values()), dict(counts))
    return result


def weights(cases):
    counts = Counter(r.b.tag for r in cases)
    tags = Counter(k[:-1] for k in counts)
    return np.array([1/(len(tags)*tags[r.b.tag[:-1]]*counts[r.b.tag]) for r in cases])


def gain(cases, cue, shared=False):
    if not cases:
        return math.nan
    return weights(cases) @ [cue[r.a.key]*(2*(r.b.y-r.c-(r.shared if shared else 0))
                                          - cue[r.a.key]) for r in cases]


def describe(label, cases, cue):
    if not cases:
        print(label, "no cases")
        return
    losses = np.array([[(v-r.b.y)**2 for v in (
        r.p.y, r.c, r.c+cue[r.a.key], r.c-cue[r.a.key],
        r.c+r.shared, r.c+r.shared+cue[r.a.key])] for r in cases])
    print(label, "n", len(cases), "unique A", len({r.a.key for r in cases}),
          "wins", sum(losses[:, 2] < losses[:, 1]), "L C F opposite shared shared+cue",
          *(f"{v:.7f}" for v in weights(cases) @ losses), "gain", f"{gain(cases, cue):+.7f}")


def rotate(cases, pool, cue):
    if not cases:
        return
    rng = random.Random(42)
    groups = defaultdict(list)
    for a in pool:
        groups[band(a)].append(a.key)
    null = []
    for _ in range(999):
        draws = {}
        for keys in groups.values():
            k = rng.randrange(len(keys))
            draws.update((s, cue[t]) for s, t in zip(keys, keys[k:]+keys[:k]))
        null.append(gain(cases, draws))
    print("rotation", "mean", round(float(np.mean(null)), 7), "tail",
          (1+sum(v >= gain(cases, cue)-1e-12 for v in null))/1000)


def band(a):
    return a.tag, int(a.depth >= 300) + int(a.depth >= 800)


def challenge(day, cases, pool, cue, rows, base):
    if not cases:
        return
    print(day, "post hoc")
    rotate(cases, pool, cue)
    means = defaultdict(list)
    for a in pool:
        means[band(a)].append(cue[a.key])
    placebo = {a.key: np.mean(means[band(a)]) for a in pool}
    centered = {k: cue[k]-v for k, v in placebo.items()}
    key, n = Counter(r.a.key for r in cases).most_common(1)[0]
    print("most reused", key, n, "gain without",
          f"{gain([r for r in cases if r.a.key != key], cue):+.7f}")
    adjusted = []
    for r in cases:
        seq = rows[r.b.tag]
        past = [b.y-base(b.baseline(p)) for p, b in zip(seq, seq[1:])
                if b.end < r.b.start and b.valid and recent(b, p)]
        adjusted.append(replace(r, c=r.c+(np.mean(past[-5:]) if past else 0)))
    for label, group in [("original", cases), ("recent", adjusted)]:
        mse = weights(group) @ [(r.b.y-r.c)**2 for r in group]
        print(label, "MSE C / raw / placebo / centered",
              *(f"{v:.7f}" for v in [mse, *(mse-gain(group, variant)
                                             for variant in (cue, placebo, centered))]))


def clock_check(rows, models):
    # T-148 recording origins minus T-101 attachment origins in seconds.
    shifts = {"sw17_182a": -282, "sw17_186b": 5}
    moved = {tag: [replace(b, start=b.start+shifts.get(tag, 0)) for b in group]
             for tag, group in rows.items()}
    for day in OFF:
        before = windows(day, rows, models)
        after = windows(day, moved, models)
        issued = {r.b.key: r.a.key for r in after}
        counts = Counter()
        for r in before:
            lead = (r.b.start+shifts.get(r.b.tag, 0)) - (r.a.end+shifts.get(r.a.tag, 0))
            counts["future_start"] += r.a.start+shifts.get(r.a.tag, 0) > r.b.start+shifts.get(r.b.tag, 0)
            counts["unfinished" if lead < 0 else "too_close" if lead < 30
                   else "too_old" if lead > 600 else "in_window"] += 1
            counts["lost" if r.b.key not in issued else "unchanged"
                   if issued[r.b.key] == r.a.key else "replaced"] += 1
        counts["new"] = len(set(issued) - {r.b.key for r in before})
        print(day, "clock check", dict(counts))
    return moved


def run(rows, days, details, recording=False):
    models = fit(rows)
    if recording:
        rows = clock_check(rows, models)
    _, rate, sd, _, _ = models
    pool = [b for tag in ON if tag[:-1] in days for b in rows[tag] if b.valid]
    cue = {a.key: .1*np.clip((a.rate-rate(a.acoustic()))/sd, -2, 2) for a in pool}
    all_cases = []
    for day in days:
        cases = windows(day, rows, models)
        all_cases.extend(cases)
        for tag in ON:
            if tag.startswith(day):
                describe(tag, [r for r in cases if r.b.tag == tag], cue)
        describe(day, cases, cue)
        if recording:
            describe("away from edges", [r for r in cases
                     if 30.000001 < r.b.start-r.a.end < 599.999999], cue)
        if details:
            for r in cases:
                print("case", r.b.key, r.p.key, r.a.key, *(f"{v:.9f}" for v in
                      (r.b.start, r.b.start-r.a.end, r.a.rate, r.b.y, r.c, cue[r.a.key],
                       r.shared, gain([r], cue))))
        for shift in (-15, 15):
            describe(f"A clock {shift:+d}", windows(day, rows, models, shift), cue)
        describe("fine", [r for r in cases if r.b.fine and r.a.fine and r.p.fine], cue)
        describe("history after A", [r for r in cases if r.p.end > r.a.end], cue)
        if day in RUNS:
            describe("no run", [r for r in cases if not any(
                min(r.a.start, r.p.start) < sec(end) and r.b.end > sec(start)
                for start, end in RUNS[day])], cue)
        for label, key in [("donor", lambda r: r.a.tag), ("UTC hour", lambda r: int(r.b.start//3600))]:
            for group in sorted({key(r) for r in cases}):
                keep = [r for r in cases if key(r) != group]
                print("omit", label, group, len(keep), f"{gain(keep, cue):+.7f}")
        challenge(day, cases, [a for a in pool if a.tag.startswith(day)], cue, rows, models[0])
    describe("combined", all_cases, cue)
    rotate(all_cases, pool, cue)
    print("opposite", end=" ")
    rotate(all_cases, pool, {k: -v for k, v in cue.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--recording", action="store_true", help="T-148 timing sensitivity")
    args = parser.parse_args()
    if args.recording and not args.transfer:
        parser.error("--recording requires --transfer")
    run(read(args.archive, args.transfer), list(OFF) if args.transfer else ["sw05_199"],
        args.details, args.recording)
