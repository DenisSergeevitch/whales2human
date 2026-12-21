"""Replay the regularity plan with Sharma et al. S01 and Jacobs et al. S06 v2."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from math import log
from pathlib import Path
from statistics import pstdev

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

# Times are integer 100 ns ticks to compare rounded input strings exactly.
S = 10_000_000
MS = S // 1000
DATES = dict(zip(("106", "114", "119", "061", "078", "085", "090"),
                 ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
                  "2015-03-19", "2015-03-26", "2015-03-31")))
# W02 release flags in tag seconds.
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
PRIMARY = "106a 114b 119a 061b 078a 085a 090a".split()
ALTERNATE = "106b 114b 119b 061b 078c 085a 090b".split()


def ticks(value):
    return int(Decimal(value) * S)


class Call:
    def __init__(self, line, row):
        self.line, self.rec = line, row["REC"]
        self.tag, self.role = self.rec[2:6], int(row["Whale"])
        self.date = DATES[self.tag[:3]]
        self.t = ticks(row["TsTo"])
        gaps = [ticks(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
        self.clicks = list(accumulate(gaps, initial=self.t))
        self.g = gaps[:4]
        self.disputed = False
        self.conflict = self.echo = float("inf")
        if len(self.g) == 4:
            self.span = sum(self.g)
            self.fifth = self.t + self.span
            self.cv = 400 * pstdev(self.g) / self.span

    def problem(self, lower, until):
        if len(self.g) < 4:
            return "short"
        if min(self.g) < lower * MS or max(self.g) > 500 * MS:
            return "gap"
        if self.disputed:
            return "disputed"
        if self.conflict <= until:
            return "collision"
        if self.echo <= until:
            return "echo"
        return None


def audit(calls):
    """Record when another mark or matching prefix would be observable."""
    for c in calls:
        if len(c.g) < 4:
            continue
        for x in calls:
            if x is c or c.date != x.date:
                continue
            if x.tag == c.tag and x.t <= c.fifth + 2*MS and x.clicks[-1] >= c.t - 2*MS:
                for t in x.clicks:
                    if any(abs(t - u) <= 2*MS for u in c.clicks[:5]):
                        c.conflict = min(c.conflict, t)
            if len(x.g) < 4 or any(abs(a-b) > 2*MS for a, b in zip(c.g, x.g)):
                continue
            if c.tag != x.tag and c.role == x.role == 1:
                c.disputed = True
            if c.tag == x.tag and abs(x.t - c.t) <= S:
                c.echo = min(c.echo, x.fifth)


def inputs(folder):
    hashes = {name: h for h, name in (line.split() for line in
              Path(__file__).with_name("inputs.sha256").read_text().splitlines())}

    def checked(name):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Wrong release or damaged input: {name}")
        return path

    with checked("S01/sperm-whale-dialogues.csv").open(newline="", encoding="utf-8-sig") as f:
        calls = [Call(i, r) for i, r in enumerate(csv.DictReader(f), 2) if r["REC"][2:5] in DATES]
    audit(calls)
    sensors = {}
    for tag in sorted(set(PRIMARY + ALTERNATE)):
        year = DATES[tag[:3]][2:4]
        data = loadmat(checked(f"S06/sw{year}_{tag}prh10.mat"), squeeze_me=True,
                       variable_names=["fs", "p", "pitch"])
        if data["fs"] != 10:
            raise ValueError("Expected 10 Hz")
        values = np.column_stack((data["p"], data["pitch"]))
        if tag in FLAGS:
            values = values[:10 * (FLAGS[tag]-30)]
        sensors[tag] = values
    return calls, sensors


def movement(values, onset, decision):
    i = (onset - S) // (S // 10)
    if i < 54 or decision // (S // 10) >= len(values):
        return None
    windows = np.stack((values[i-4:i+1], values[i-54:i-49]))
    if not np.isfinite(windows).all():
        return None
    now, before = np.median(windows, axis=1)
    return [*now, *(now - before)]


def features(p, a, segment, motion, lower, decision):
    recent = [x for x in segment if a.t - 16*S <= x.t < a.t]
    own = [x for x in recent if x.role == 1]
    earlier = [x for x in recent if x is not p and len(x.g) == 4 and
               x.fifth < a.t and not x.problem(lower, decision)]
    b = next((x for x in reversed(earlier) if x.role == 1), None)
    o = next((x for x in reversed(earlier) if x.role != 1), None)
    pace = log(a.span / S)
    i, j, k, m = a.g
    split = (200*MS <= min(i, j) and max(i, j) <= 320*MS and
             100*MS <= min(k, m) and max(k, m) <= 200*MS and 5*(i+j) >= 7*(k+m))
    return [p.cv, log(p.span/S), (a.t-p.t)/S, len(own), len(recent)-len(own),
            p.cv - b.cv if b else 0, bool(b), o.cv if o else 0, bool(o), *motion,
            pace, pace**2, 2*max(a.g) <= 3*min(a.g), split, a.cv]


@dataclass
class Trial:
    p: Call
    a: Call
    y: Call
    margin: int
    clean: bool
    predictors: list


def select(calls, sensors, tags, lower, details):
    groups = defaultdict(list)
    for c in calls:
        if c.tag in tags:
            groups[c.rec].append(c)
    trials, counts, dated = [], Counter(), defaultdict(Counter)
    used = set()

    def attempt(a):
        if len(a.g) < 4:
            return "A-short"
        decision = a.fifth + 2*MS
        if reason := a.problem(lower, decision):
            return "A-" + reason
        past = [x for x in wearers if x.t <= decision]
        if not past or past[-1].t < a.t - 16*S:
            return "no-recent-B"
        p = past[-1]
        if any(a.t <= t <= decision for x in past for t in x.clicks):
            return "B-in-progress"
        if reason := p.problem(lower, decision):
            return "prior-" + reason
        if p.fifth >= a.t:
            return "prior-incomplete"
        motion = movement(sensors[a.tag], a.t, decision)
        if motion is None:
            return "sensor"
        if p in used:
            return "already-issued"
        used.add(p)
        predictors = features(p, a, segment, motion, lower, decision)

        # First return only, even when it cannot be scored.
        y = next((x for x in wearers if x.t > decision), None)
        if not y:
            return "return-unobserved"
        margin = y.t - decision
        if margin < 250*MS:
            return "return-early"
        if margin > 8*S:
            return "return-late"
        if reason := y.problem(lower, y.t + sum(y.g) + 2*MS):
            return "return-" + reason
        clean = not any(a.t <= t <= y.fifth for x in segment if x not in (a, y)
                        for t in x.clicks) and not any(y.t <= t <= y.fifth for t in a.clicks)
        trials.append(Trial(p, a, y, margin, clean, predictors))
        return "scored"

    for rec, segment in sorted(groups.items()):
        segment.sort(key=lambda x: (x.t, x.line))
        wearers = [x for x in segment if x.role == 1]
        others = [x for x in segment if x.role != 1]
        for a in sorted(others, key=lambda x: (x.t + sum(x.g), x.line)):
            result = attempt(a)
            counts[result] += 1
            dated[a.date][result] += 1
            if details:
                print("gate", a.line, result)
    rows = [x for segment in groups.values() for x in segment]
    print("calls", len(rows), "clicks", sum(len(x.clicks) for x in rows),
          "REC", len(groups), "A", counts.total(), "issued", len(used), "scored", len(trials),
          "scored REC", len({r.a.rec for r in trials}), "disputed B", sum(x.disputed for x in rows))
    print("gates", dict(sorted(counts.items())))
    for date, gates in sorted(dated.items()):
        issued = gates["scored"] + sum(v for k, v in gates.items() if k.startswith("return-"))
        print(date, "A", gates.total(), "issued", issued, "scored", gates["scored"])
    print("reused target as prior", len({r.p for r in trials} & {r.y for r in trials}))
    return sorted(trials, key=lambda r: (r.a.date, r.a.rec, r.a.t, r.a.line))


def predict(x, y, dates):
    """Predict change without the held date. Return standardized A slopes."""
    guesses, slopes = np.empty_like(y), []
    for d in np.unique(dates):
        test = dates == d
        train, target = x[~test], y[~test]
        center, scale = train.mean(0), train.std(0)
        z = np.divide(x - center, scale, out=np.zeros_like(x), where=np.ptp(train, axis=0) > 0)
        w = z[~test]
        coef = np.linalg.solve(w.T @ w + 10*np.eye(x.shape[1]), w.T @ (target - target.mean()))
        guesses[test] = target.mean() + z[test] @ coef
        slopes.append(coef[-1])
    return guesses, np.array(slopes)


def by_date(loss, dates):
    return np.array([loss[dates == d].mean(0) for d in np.unique(dates)])


def shifts(rows, x, y, dates, observed):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        a = r.a
        groups[a.rec, a.role, a.t // (60*S), a.span // (200*MS)].append(i)
    blocks = [idx for idx in groups.values() if np.ptp(x[idx, -1]) > 0]
    rng, shifted, gains = np.random.default_rng(20261220), x.copy(), []
    for _ in range(999):
        for idx in blocks:
            shifted[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        guess, _ = predict(shifted, y, dates)
        gains.append(observed[1] - by_date(abs(y-guess), dates).mean())
    tail = 1 + np.count_nonzero(np.array(gains) >= observed[1] - observed[2] - 1e-12)
    movable = sum(map(len, blocks))
    print(f"shifts: {len(blocks)} blocks {movable} movable mean {np.mean(gains):.8f} tail {tail}/1000")
    return movable >= 20 and tail <= 50


def bound(rows, dates, change, baseline, augmented):
    """Exploratory follow-up, with outcomes visible. See regularity-bound.md."""
    prev = np.array([r.p.cv for r in rows])
    forecasts = prev[:, None] + np.column_stack((baseline, augmented))
    losses = abs(forecasts.clip(min=0) - (prev+change)[:, None])
    print("negative forecasts", (forecasts < 0).sum(0),
          "clipped MAE", by_date(losses, dates).mean(0))

    diff = np.array([r.a.cv - r.p.cv for r in rows])
    n, counts = len(rows), Counter(dates)
    weight = np.array([1/(len(counts)*counts[d]) for d in dates])
    gap, rank = np.unique(abs(diff), return_inverse=True)
    for label, design, limit in (
        ("constant", diff[:, None], [1.]),
        ("monotone", np.sign(diff)[:, None] * np.eye(len(gap))[rank], gap)
    ):
        # One parameter per unique gap for the monotone rule. Error e_i must
        # be at least both signs of the residual. Enforce adjacent ordering.
        k = len(limit)
        lhs = np.block([[design, -np.eye(n)], [-design, -np.eye(n)],
                        [-np.diff(np.eye(k), axis=0), np.zeros((k-1, n))]])
        result = linprog(np.r_[np.zeros(k), weight], lhs, np.r_[change, -change, np.zeros(k-1)],
                         bounds=[(0, t) for t in limit] + [(0, None)]*n, method="highs")
        if not result.success:
            raise RuntimeError(result.message)
        steps = result.x[:k]
        gain = weight @ abs(change) - result.fun
        print(label, f"hindsight MAE {result.fun:.8f} gain {gain:z.8f}",
              f"fraction {steps[0]:.8f}" if k == 1 else f"max step {steps[-1]:.8f}")


def roles_check(path, rows, dates, errors):
    """Optional post-primary coding check. Never used to select or fit."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Expected the Assayag et al. CSV at aab40e2")
    records = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            tag = row["Tag"][2:]
            if tag in PRIMARY:
                vector = [float(row[name]) for name in ("TsTo", "ICI1", "ICI2", "ICI3", "ICI4")]
                records[tag].append((vector, row["Focal"]))

    def match(call):
        target = [call.t, *call.g]
        links = [flag for vector, flag in records[call.tag]
                 if all(abs(v*S-t) <= 2*MS + 1e-4 for v, t in zip(vector, target))]
        if len(links) != 1:
            return "multiple" if links else "missing"
        return "agree" if links[0] and float(links[0]) == int(call.role == 1) else "conflict"

    keep = np.ones(len(rows), bool)
    for label in ("p", "a", "y"):
        checks = Counter()
        for i, trial in enumerate(rows):
            call = getattr(trial, label)
            result = match(call)
            checks[result] += 1
            if result != "agree":
                print("role", call.line, result)
                keep[i] = False
        print("role audit", label, dict(checks))
    if keep.any():
        print("role agreements", keep.sum(), "MAE", by_date(errors[keep], dates[keep]).mean(0))


def score(rows, primary=False, details=False, roles=None):
    x = np.array([r.predictors for r in rows], float)
    dates = np.array([r.a.date for r in rows])
    y = np.array([r.y.cv - r.p.cv for r in rows])
    base, _ = predict(x[:, :-1], y, dates)
    full, slopes = predict(x, y, dates)
    errors = abs(np.column_stack((y, y-base, y-full)))
    daily = by_date(errors, dates)
    overall = daily.mean(0)
    gain = overall[1] - overall[2]
    wins = errors[:, 1] > errors[:, 2]
    print("date n repeat history augmented gain slope wins")
    for d, scores, slope in zip(np.unique(dates), daily, slopes):
        print(d, sum(dates == d), *[f"{s:.8f}" for s in (*scores, scores[1]-scores[2], slope)],
              sum(wins[dates == d]))
    print("equal-date", *[f"{s:.8f}" for s in (*overall, gain)])
    print("pooled", errors.mean(0), "wins", sum(wins), "ties", sum(errors[:, 1] == errors[:, 2]))
    if details:
        print("REC prior A return gap_s clean CV_prior CV_A CV_return history augmented"
              " error_repeat error_history error_augmented")
        for r, b, f, e in zip(rows, base, full, errors):
            print(r.a.rec, r.p.line, r.a.line, r.y.line, r.margin/S, int(r.clean),
                  *[f"{s:.10f}" for s in (r.p.cv, r.a.cv, r.y.cv, r.p.cv+b, r.p.cv+f, *e)])
    if not primary:
        return gain

    gains = daily[:, 1] - daily[:, 2]
    flips = sum(np.dot(s, gains) >= gains.sum() - 1e-12
                for s in product([-1, 1], repeat=len(daily)))
    print(f"date flips {flips}/{2**len(daily)}")
    robust = shifts(rows, x, y, dates, overall) and flips / 2**len(daily) <= .05
    for d in np.unique(dates):
        keep = dates != d
        b, _ = predict(x[keep, :-1], y[keep], dates[keep])
        f, _ = predict(x[keep], y[keep], dates[keep])
        delta = by_date(abs(y[keep]-b) - abs(y[keep]-f), dates[keep]).mean()
        print(f"delete {d} refit gain {delta:.8f}")
        robust &= delta > 0
    for label, keep in (("1s", [r.margin >= S for r in rows]), ("clean", [r.clean for r in rows])):
        scores = by_date(errors[keep], dates[keep])
        restricted = scores.mean(0)
        print(label, sum(keep), "dates", len(scores), "MAE", restricted,
              "gain", restricted[1]-restricted[2])
        robust &= restricted[1] > restricted[2]
    bound(rows, dates, y, base, full)
    if roles:
        roles_check(roles, rows, dates, errors)
    adequate = len(rows) >= 40 and len(daily) >= 5
    failed = gain < .5 or overall[2] >= overall[0] or sum(slopes > 0) <= len(daily)/2
    return adequate, failed, robust


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--roles", type=Path, help="Optional Assayag et al. CSV for focal audit")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls, sensors = inputs(args.folder)
    main = select(calls, sensors, PRIMARY, 20, args.details)
    adequate, failed, robust = score(main, True, args.details, args.roles)
    for tags, lower in ((PRIMARY, 30), (ALTERNATE, 20)):
        print("sensitivity", tags, lower, "ms")
        other = select(calls, sensors, tags, lower, args.details)
        robust &= score(other, details=args.details) > 0
        same = {(r.p.line, r.a.line, r.y.line) for r in main}
        print("same triples", sum((r.p.line, r.a.line, r.y.line) in same for r in other))
    print("verdict", "inconclusive" if not adequate else "retire" if failed
          else "candidate" if robust else "inconclusive")
