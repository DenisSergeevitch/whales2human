"""Forecast the next opening from completed feeding buzzes. See buzz-opening-plan.md."""
import argparse
import csv
import hashlib
import io
import math
import random
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np


DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# S148M recording origins and S101T earlier detachments via T-119.
# Seconds continue past midnight on the deployment clock.
CLOCKS = {
    "199": ("sw05_199", ["11:05:47", "12:43:15", "14:57:12"], None),
    "182": ("sw17_182", ["16:55:53", "17:17:16"], "30:00:52"),
    "186": ("sw17_186", ["17:03:51", "23:08:58"], "35:46:32"),
}
SECOND = 1_000_000
HALF = SECOND // 2
RUNS = {
    "182": [("22:18:00", "22:58:01"), ("24:54:00", "25:34:01"),
            ("27:28:00", "28:08:19"), ("29:39:00", "30:19:01")],
    "186": [("28:12:00", "28:52:01"), ("32:32:00", "33:12:01"),
            ("34:33:00", "35:13:19"), ("36:37:00", "37:17:01")],
}


def clock(label):
    h, m, s = map(int, label.split(":"))
    return (h * 3600 + m * 60 + s) * SECOND


def micros(text):
    return round(float(text) * SECOND)


def number(text):
    return math.nan if text in ("", "NA") else float(text)


@dataclass(frozen=True)
class Buzz:
    key: str
    tag: str
    start: int
    end: int
    depth: float
    speed: float
    effort: float
    pitch: float


@dataclass(frozen=True)
class Opening:
    row: int
    end: int
    rate: float
    fine: bool


def inputs(path, days):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected unmodified S101B Data Sheet 1")
    origins = {prefix + letter: clock(time) for prefix, times, _ in
               (CLOCKS[d] for d in days) for letter, time in zip("abc", times)}
    records = {tag: [] for tag in origins}
    bins = defaultdict(list)

    def rows(name):
        with archive.open("IsojunnoMiller_2018_" + name + ".csv") as stream:
            for i, r in enumerate(csv.DictReader(io.TextIOWrapper(stream, newline="")), 2):
                tag = r["ind"]
                if tag in origins:
                    start = origins[tag] + micros(r["sfromtot"])
                    yield i, r, tag, start, start + micros(r["duration"])

    with zipfile.ZipFile(path) as archive:
        for i, r, tag, start, end in rows("btab"):
            records[tag].append(Buzz(r[""], tag, start, end, *(
                number(r[k]) for k in ("depth_mean", "vspeed_mean", "odba_rms", "pitch_var"))))
        for i, r, tag, start, end in rows("ltab"):
            bins[tag, start].append(Opening(i, end, number(r["clickrate"]),
                                            r["filtBool1"] == "TRUE"))

    openings = {}
    for tag, series in records.items():
        series.sort(key=lambda b: (b.start, b.key))
        for b in series:
            t = b.start
            while t <= b.start + HALF:
                marks = bins.get((tag, t), [])
                if len(marks) != 1:
                    break
                x = marks[0]
                if not 0 < x.end - t <= HALF or x.end > b.end + 10_000:
                    break
                if any(c != b and c.start <= t and x.end <= c.end + 10_000 for c in series):
                    break
                if x.end - t == HALF:
                    if math.isfinite(x.rate) and x.rate >= 0:
                        openings[b.key] = x
                    break
                t = x.end
    return records, openings


def history(b, opening):
    if (b.end <= b.start or min(b.pitch, b.effort) < 0 or
            not all(map(math.isfinite, (b.depth, b.speed, b.effort, b.pitch)))):
        return None
    return [math.log((b.end - b.start) / SECOND), b.depth, b.depth**2, b.speed,
            math.log1p(b.effort), math.sqrt(b.pitch), int(opening.fine)]


@dataclass
class Case:
    day: str
    p: Buzz
    a: Buzz
    b: Buzz
    x: list
    rate: float
    y: float
    fine: bool


def select(data, day, shift=0, details=False):
    records, openings = data
    prefix, _, stop = CLOCKS[day]
    limit = clock(stop) if stop else math.inf
    all_buzzes = [b for tag in records if tag.startswith(prefix) for b in records[tag]]
    counts = Counter()
    cases = []
    for tag, series in records.items():
        if not tag.startswith(prefix):
            continue
        for i, p in enumerate(series):
            t = p.end

            def skip(reason):
                counts[reason] += 1
                if details:
                    print("skip", shift, p.key, reason)

            if t >= limit:
                skip("past_cutoff")
                continue
            candidates = [a for a in all_buzzes if a.tag != tag and
                          30 * SECOND <= t - a.end - shift * SECOND <= 600 * SECOND]
            if not candidates:
                skip("no_A")
                continue
            a = min(candidates, key=lambda a: (-a.end, a.key))
            if p.key not in openings or a.key not in openings:
                skip("missing_prior_bin")
                continue
            po, ao = openings[p.key], openings[a.key]
            ph, ah = history(p, po), history(a, ao)
            if ph is None or ah is None or po.end > t or ao.end + shift * SECOND > t:
                skip("invalid_history")
                continue
            x = [po.rate] + ph + ah + [abs(a.depth - p.depth),
                                       math.log((t - a.end) / SECOND - shift)]
            # Everything above can be formed without the next B mark.
            if i + 1 == len(series):
                skip("last_mark")
                continue
            b = series[i + 1]
            if not 0 < b.start - t <= 600 * SECOND:
                skip("outside_horizon")
                continue
            bo = openings.get(b.key)
            if bo is None:
                skip("missing_target_bin")
                continue
            if bo.end >= limit:
                skip("late_target")
                continue
            cases.append(Case(day, p, a, b, x, ao.rate, bo.rate, ao.fine and po.fine and bo.fine))
            counts["scored"] += 1
    assert sum(counts.values()) == len(all_buzzes)
    print("inventory", day, shift, len(all_buzzes), "with_bin",
          sum(b.key in openings for b in all_buzzes), dict(counts))
    return cases


def fit(cases, n, outcome):
    x = np.array([c.x[:n] for c in cases])
    y = np.array([getattr(c, outcome) for c in cases])
    mu, sd = x.mean(axis=0), x.std(axis=0)
    scale = np.where(sd > 0, sd, 1)
    z = (x - mu) / scale
    z[:, sd == 0] = 0
    beta = np.linalg.solve(z.T @ z + 10 * np.eye(n), z.T @ (y - y.mean())) / scale
    return y.mean() - mu @ beta, beta


def predict(cases, models, openings, details):
    x = np.array([c.x for c in cases])
    own, context, expected = [k + x[:, :len(v)] @ v for k, v in models]
    residual = np.array([c.rate for c in cases]) - expected
    pred = np.column_stack((x[:, 0], own, context, context + .25 * residual))
    error = pred - np.array([c.y for c in cases])[:, None]
    if details:
        print("case P A B bin_P bin_A bin_B age_s wait_s y repeat own context cue SE_context SE_cue")
        for i, c in enumerate(cases):
            print("case", c.p.key, c.a.key, c.b.key,
                  *(openings[b.key].row for b in (c.p, c.a, c.b)),
                  (c.p.end - c.a.end) / SECOND, (c.b.start - c.p.end) / SECOND,
                  c.y, *(f"{v:.10f}" for v in [*pred[i], *error[i, 2:]**2]))
    return error, residual


def weights(cases):
    tags = Counter(c.p.tag for c in cases)
    days = Counter(tag[:-1] for tag in tags)
    return np.array([1 / (len(days) * days[c.p.tag[:-1]] * tags[c.p.tag]) for c in cases])


def report(label, cases, errors, residual, keep=lambda c: True):
    mask = [keep(c) for c in cases]
    rows = [c for c, selected in zip(cases, mask) if selected]
    if not rows:
        print(label, "no cases")
        return
    w = weights(rows)
    e, r = errors[mask], residual[mask]
    mse = w @ (e**2)
    delta = e[:, 2]**2 - e[:, 3]**2
    # Minimize sum w (context - observed + k * residual)^2 over k >= 0.
    k = max(0, -(w @ (e[:, 2] * r)) / (w @ r**2)) if np.any(r) else 0
    best = w @ (e[:, 2] + k * r)**2
    print(label, len(rows), len({c.a.key for c in rows}), *(f"{m:.8f}" for m in mse),
          "closer/worse", sum(delta > 0), sum(delta < 0),
          f"oracle k={k:.6f} mse={best:.8f} saving={100*(1-best/mse[2]):.6f}%")


def challenges(cases, errors):
    w = weights(cases)
    delta = errors[:, 2]**2 - errors[:, 3]**2
    distinct = {c.a.key: c.a for c in cases}
    drops = []
    for key in distinct:
        keep = [c.a.key != key for c in cases]
        rest = [c for c in cases if c.a.key != key]
        drops.append((weights(rest) @ delta[keep], key))
    print("drop one A, gain extremes", min(drops), max(drops))

    bands = defaultdict(list)
    for a in distinct.values():
        bands[a.tag, math.floor(a.depth / 250)].append(a.key)
    groups = [sorted(keys, key=lambda k: (distinct[k].start, k))
              for _, keys in sorted(bands.items())]
    rates = {c.a.key: c.rate for c in cases}
    rng = random.Random(20261220)
    gains = []
    for _ in range(999):
        new = {}
        for keys in groups:
            offset = rng.randrange(len(keys))
            for i, key in enumerate(keys):
                new[key] = rates[keys[(i + offset) % len(keys)]]
        diff = np.array([new[c.a.key] - c.rate for c in cases])
        gains.append(w @ (errors[:, 2]**2 - (errors[:, 3] + .25 * diff)**2))
    hits = sum(g >= w @ delta - 1e-10 for g in gains)
    movable = sum(len(g) for g in groups if len({rates[k] for k in g}) > 1)
    print("movable A", movable, "rotation >= observed", hits, "tail", (hits+1)/1000,
          "gain quantiles", np.quantile(gains, [.025, .5, .975]))


def substitutions(data, cases, errors):
    """Post hoc controls in buzz-opening-checks.md. No refitting."""
    records, openings = data
    older = {a.key: prev for seq in records.values() for prev, a in zip(seq, seq[1:])
             if 0 < a.start - prev.end <= 600 * SECOND and prev.key in openings}
    bands = defaultdict(dict)
    for c in cases:
        bands[c.a.tag, math.floor(c.a.depth / 250)][c.a.key] = c.rate

    def compare(label, indices, replacement):
        if not indices:
            return
        w = weights([cases[i] for i in indices])
        losses = []
        for i in indices:
            c = cases[i]
            alt = [errors[i, 3] + .25 * (r - c.rate) for r in replacement(c)]
            losses.append([*errors[i, 2:]**2, np.mean(np.square(alt))])
        print(label, len(indices), "context cue alternative", w @ np.array(losses))

    for day in ("182", "186", "both"):
        ids = [i for i, c in enumerate(cases) if day == "both" or c.day == day]
        compare(day + "/all_offsets", ids,
                lambda c: bands[c.a.tag, math.floor(c.a.depth / 250)].values())
        compare(day + "/older", [i for i in ids if cases[i].a.key in older],
                lambda c: [openings[older[c.a.key].key].rate])
        rates = np.array([[cases[i].rate, cases[i].x[0], cases[i].y] for i in ids])
        print(day, "zero A P B", (rates == 0).sum(axis=0))
        positive = [i for i, r in zip(ids, rates) if min(r) > 0]
        if positive:
            w = weights([cases[i] for i in positive])
            print(day, "positive only", len(positive), "context cue", w @ errors[positive, 2:]**2)


def outside_runs(c, openings):
    start = min(c.p.start, c.a.start)
    end = openings[c.b.key].end
    return all(end < clock(left) or start > clock(right) for left, right in RUNS[c.day])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--test", action="store_true", help="include both 2017 dates")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = inputs(args.archive, list(CLOCKS) if args.test else ["199"])
    train = select(data, "199", details=args.details)
    if len(train) < 30:
        raise ValueError("Insufficient training support")
    n = len(train[0].x)
    models = [fit(train, 8, "y"), fit(train, n, "y"), fit(train, n, "rate")]
    print("label N unique_A repeat own context cue (MSE Hz^2)")
    report("train", train, *predict(train, models, data[1], args.details))
    if not args.test:
        return
    days = ["182", "186"]
    for shift in (0, -15, 15):
        cases = [c for d in days for c in select(data, d, shift, args.details and not shift)]
        errors, residual = predict(cases, models, data[1], args.details and not shift)
        first = {}
        for c in sorted(cases, key=lambda c: (c.b.start, c.b.key)):
            first.setdefault(c.a.key, c.b.key)
        for day in days + ["both"]:
            def on_day(c):
                return day == "both" or c.day == day

            label = f"{day}/{shift}"
            report(label, cases, errors, residual, on_day)
            if shift:
                continue
            for name, check in [
                ("quality", lambda c: c.fine),
                ("first", lambda c: first[c.a.key] == c.b.key),
                ("before_P", lambda c: c.a.end < c.p.start),
                ("wait30", lambda c: c.b.start - c.p.end >= 30 * SECOND),
                ("outside_runs", lambda c: outside_runs(c, data[1])),
            ]:
                report(label + "/" + name, cases, errors, residual, lambda c: on_day(c) and check(c))
            if day != "both":
                for tag in sorted({c.p.tag for c in cases if on_day(c)}):
                    report(tag, cases, errors, residual, lambda c: c.p.tag == tag)
        if not shift:
            challenges(cases, errors)
            substitutions(data, cases, errors)


if __name__ == "__main__":
    main()
