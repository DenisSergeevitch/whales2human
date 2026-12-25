"""T-956. Does another whale's typical buzz rate predict an earlier return?"""
import argparse
import csv
import hashlib
import io
import runpy
from collections import Counter, defaultdict
from datetime import datetime
from math import asin, cos, hypot, isfinite, log, log1p, radians, sin
from pathlib import Path
from statistics import median
from typing import NamedTuple
from zipfile import ZipFile

import numpy as np

search = runpy.run_path(str(Path(__file__).with_name("search_time.py")))
peaks = runpy.run_path(str(Path(__file__).with_name("buzz_peaks.py")))
Buzz = search["Buzz"]
BOUNDS = {"sw17_182": (62236, 108052), "sw17_186": (83333, 128792)}
LIMIT = log1p(60)
WIDTHS = (6, 7, 13, 14)  # Nested feature sets ending at P tempo, B tempo, A age, A tempo.


class Train(NamedTuple):
    key: str
    start: int
    end: int
    label: str
    count: int


class Trial(NamedTuple):
    b: Buzz
    previous: Buzz
    a: Buzz
    rc: Train
    empty: bool
    clean: bool
    x: list


def read(sheet, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"):
        raise ValueError("Expected S299R Supplement_data.csv")
    buzz = search["read"](sheet, True)  # verifies S101B and corrects recording origins
    origins = {group + k: search["clock"](stamp) + 1000*search["OFFSETS"][group + k]
               for group in BOUNDS for k, stamp in zip("ab", search["GROUPS"][group][0])}
    bins, trains, tempo = defaultdict(list), defaultdict(list), {}
    totals, positions = {}, defaultdict(list)
    with ZipFile(sheet) as z, z.open("IsojunnoMiller_2018_ltab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            tag = r["ind"]
            if tag in origins and round(1000*float(r["duration"])) == 500:
                t = origins[tag] + round(1000*float(r["sfromtot"]))
                bins[tag].append((t, float(r["clickrate"])))
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["ind"]
            if tag in origins:
                t = origins[tag] + round(1000*float(r["sfromtot"]))
                end = t + round(1000*float(r["duration"]))
                stamp = datetime.fromisoformat(r["GMTtime"])
                day = 1 if tag.startswith("sw17_182") else 5
                assert (stamp-datetime(2017, 7, day)).total_seconds() == t//1000
                if r["label"] == "BUZZ":
                    positions[tag, t, end].append((r["Lat_whale"], r["Lon_whale"]))
                trains[tag].append(Train(r[""], t, end, r["label"], int(r["ClickN"])))
    for tag in origins:
        trains[tag].sort(key=lambda x: x.start)
        assert len(set(t for t, _ in bins[tag])) == len(bins[tag])
        for b in buzz[tag]:
            rates = [v for t, v in bins[tag] if b.start <= t and t+500 <= b.end]
            if len(rates) >= 2 and all(map(isfinite, rates)):
                tempo[b.key] = median(rates)
                totals[b.key] = len(rates), sum(rates)/2
        print("input", tag, "buzzes, full bins, trains", len(buzz[tag]),
              len(bins[tag]), len(trains[tag]))
    return (buzz, trains, tempo), totals, positions


def audit(rows, totals, positions):
    marks = {m.key for r in rows for m in (r.b, r.previous, r.a)}
    print("distinct buzzes, full bins, detections", len(marks),
          *np.sum([totals[k] for k in marks], axis=0))
    print("all three fine", sum(r.a.fine and r.b.fine and r.previous.fine for r in rows),
          "wait over cap", sum(r.rc.start-r.b.end > 60000 for r in rows))
    # Model positions at buzz starts only. No measured arrivals or location output.
    leads = [(r.b.start-r.a.end)/1000 for r in rows]
    print("lead range s", min(leads), max(leads))
    margins = []
    for r in rows:
        points = [positions[m.tag, m.start, m.end] for m in (r.a, r.b)]
        if any(len(p) != 1 or "NA" in p[0] for p in points):
            continue
        (a, x), (b, y) = [[radians(float(v)) for v in p[0]] for p in points]
        h = sin((b-a)/2)**2 + cos(a)*cos(b)*sin((y-x)/2)**2
        distance = hypot(12742000*asin(h**0.5), r.a.depth-r.b.depth)
        margins.append((r.b.start-r.a.end)/1000 - distance/1450)
    print("linked tracks, minimum nominal margin s", len(margins), min(margins, default=None))


def follow(b, seq, stop):
    if sum(r.label == "BUZZ" and (r.start, r.end) == (b.start, b.end) for r in seq) != 1:
        return "link", None
    if any(r.start < b.end < r.end for r in seq):
        return "overlap", None
    later = [r for r in seq if b.end <= r.start < r.end and r.start < stop]
    if not later:
        return "missing", None
    first = later[0]
    if len(later) > 1 and later[1].start == first.start:
        return "tie", None
    if first.end > stop:
        return "truncated", None
    if first.label != "RC":
        return "other", None
    if not 5 <= first.count <= (first.end-first.start)/200:
        return "quality", None
    return "scored", first


def select(data, day, shift=0, details=False):
    buzz, trains, tempo = data
    lo, hi = (s*1000 for s in BOUNDS[day])
    date = peaks["JUL1"] if day == "sw17_182" else peaks["JUL5"]
    runs = [(search["clock"](s), search["clock"](e)) for s, e in peaks["RUNS"][date]]
    rows, counts = [], Counter()
    for k, j in ("ab", "ba"):
        seq = buzz[day+k]
        for i, b in enumerate(seq):
            if b.start < lo or b.end >= hi:
                counts["outside"] += 1
                continue
            p = seq[i-1] if i else None
            if p is None or p.start < lo or not 0 < b.start-p.end <= 600000:
                counts["history"] += 1
                continue
            eligible = [a for a in buzz[day+j] if 60000 <= b.start-a.end-shift <= 600000]
            if not eligible:
                counts["no cue"] += 1
                continue
            a = max(eligible, key=lambda r: r.end)
            if a.start+shift < lo or sum(r.end == a.end for r in eligible) != 1:
                counts["boundary or tie"] += 1
                continue
            if any(max(abs(a.start+shift-r.start), abs(a.end+shift-r.end)) <= 1000
                   for r in (b, p)):
                counts["copy"] += 1
                continue
            if not all(r.key in tempo for r in (p, b, a)):
                counts["tempo"] += 1
                continue
            # features() supplies log seconds, mean depth and vertical speed.
            x = [*b.features(), b.depth**2, log1p((b.start-p.end)/1000), tempo[p.key],
                 tempo[b.key], *a.features(), a.depth**2, abs(a.depth-b.depth),
                 log((b.start-a.end-shift)/1000), tempo[a.key]]
            if not all(map(isfinite, x)):
                counts["motion"] += 1
                continue
            status, rc = follow(b, trains[b.tag], hi)
            counts[status] += 1
            if not rc:
                if details:
                    print("unknown", b.key, p.key, a.key, status)
                continue
            empty = any(r.start == r.end == b.end for r in trains[b.tag])
            clean = all(rc.end <= s or min(p.start, a.start+shift) >= e for s, e in runs)
            rows.append(Trial(b, p, a, rc, empty, clean, x))
    assert counts.total() == sum(len(buzz[day+k]) for k in "ab")
    print("inventory", day, shift, dict(counts))
    return rows


def arrays(rows):
    return (np.array([r.x for r in rows]),
            np.log1p([min(60, (r.rc.start-r.b.end)/1000) for r in rows]))


def rotations(rows, full, y, slope):
    # Every use of one A buzz gets the same rotated rate.
    weights = search["weights"](rows)
    totals = np.zeros(1)
    for tag in sorted({r.a.tag for r in rows}):
        ids = [i for i, r in enumerate(rows) if r.a.tag == tag]
        rates = {rows[i].a.key: rows[i].x[-1] for i in ids}
        order = list(rates)  # B and hence latest A are chronological within a tag
        pos = [order.index(rows[i].a.key) for i in ids]
        v = np.array(list(rates.values()))
        losses = []
        for k in range(len(v)):
            pred = full[ids] + slope*(np.roll(v, k)[pos]-v[pos])
            losses.append(weights[ids] @ (np.clip(pred, 0, LIMIT)-y[ids])**2)
        totals = np.add.outer(totals, losses).ravel()
    print("rotations as good", sum(totals <= totals[0]+1e-12), "of", len(totals))


def support(rows, u, target, x, y, models, w):
    print("B depth range", x[:, 1].min(), x[:, 1].max(),
          "training mean loss", w @ (target.mean()-y)**2)
    # With everything else fixed, the clipped forecast is monotone in A's tempo.
    bounds = []
    for endpoint in (min, max):
        v = x.copy()
        for tag in {r.a.tag for r in rows}:
            ids = [i for i, r in enumerate(rows) if r.a.tag == tag]
            v[ids, -1] = endpoint(x[ids, -1])
        bounds.append(np.clip(models[-1](v), 0, LIMIT))
    low, high = np.sort(bounds, axis=0)
    print("fixed zero / cap, positive waits at fixed zero", sum(high == 0), sum(low == LIMIT),
          sum((high == 0) & (y > 0)),
          "ideal loss", w @ (np.clip(y, low, high)-y)**2)

    v = x.copy()
    for i in (1, 8):
        v[:, i] = np.clip(x[:, i], u[:, i].min(), u[:, i].max())
        v[:, i+2] = v[:, i]**2
    v[:, 11] = abs(v[:, 1]-v[:, 8])
    pred = forecasts(models, v)
    print("bounded depth losses", w @ (pred-y[:, None])**2)


def forecasts(models, x):
    return np.clip(np.column_stack([m(x[:, :n]) for m, n in zip(models, WIDTHS)]), 0, LIMIT)


def score(rows, train, shift, details):
    fit = search["ridge"]
    u, target = arrays(train)
    x, y = arrays(rows)
    models = [fit(u[:, :n], target) for n in WIDTHS]
    pred = forecasts(models, x)
    losses = (pred-y[:, None])**2

    def report(label, ids):
        if len(ids) == 0:
            print(label, "no cases")
            return
        part = [rows[i] for i in ids]
        avg = np.average(losses[ids], axis=0, weights=search["weights"](part))
        print(label, len(ids), len({r.a.key for r in part}), *np.round(avg, 8))

    print("sample N unique_A history own context full")
    report("shift="+str(shift), list(range(len(rows))))
    if shift:
        return
    for tag in sorted({r.b.tag for r in rows}):
        report(tag, [i for i, r in enumerate(rows) if r.b.tag == tag])
    report("no-empty", [i for i, r in enumerate(rows) if not r.empty])
    report("run-free", [i for i, r in enumerate(rows) if r.clean])
    report("P-before-A", [i for i, r in enumerate(rows) if r.previous.end <= r.a.start])
    gain = losses[:, 2]-losses[:, 3]
    print("full vs context wins ties losses", sum(gain > 0), sum(gain == 0), sum(gain < 0))
    if details:
        print("B P A RC lead_s empty clean B_Hz A_Hz wait_s four_predictions_s four_log_losses")
        for i, r in enumerate(rows):
            print(r.b.key, r.previous.key, r.a.key, r.rc.key, (r.b.start-r.a.end)/1000,
                  int(r.empty), int(r.clean), r.x[6], r.x[-1], (r.rc.start-r.b.end)/1000,
                  *np.expm1(pred[i]), *losses[i])
    for name, keys in (("A", [r.a.key for r in rows]),
                       ("hour", [r.b.end//3600000 for r in rows])):
        gains = []
        for key in set(keys):
            ids = [i for i, k in enumerate(keys) if k != key]
            w = search["weights"]([rows[i] for i in ids])
            gains.append(w @ (losses[ids, 1:3]-losses[ids, 3:]))
        print("omit", name, "gain vs own, context", np.min(gains, axis=0), np.max(gains, axis=0))

    # Same standardization and penalty give the partial regression identity below.
    effect = models[-1](np.eye(14)[-1]) - models[-1](np.zeros(14))
    residual = x[:, -1] - fit(u[:, :-1], u[:, -1])(x[:, :-1])
    context, full = models[2](x[:, :-1]), models[3](x)
    np.testing.assert_allclose(full-context, effect*residual, atol=1e-11)
    w = search["weights"](rows)
    print("mean absolute errors s", w @ abs(np.expm1(pred)-np.expm1(y[:, None])))
    best = LIMIT**2 * peaks["best_clipped_loss"](context/LIMIT, -residual, y/LIMIT, w)
    print("A slope", effect, "best shortening MSE", best, "vs context", w @ losses[:, 2])
    rotations(rows, full, y, effect)
    support(rows, u, target, x, y, models, w)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("trains", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    data, totals, positions = read(args.sheet, args.trains)
    by_day = {day: select(data, day, details=args.rows) for day in BOUNDS}
    first, second = BOUNDS
    for test, train in ((first, second), (second, first)):
        print("test", test, "train", train)
        audit(by_day[test], totals, positions)
        score(by_day[test], by_day[train], 0, args.rows)
        for ms in (-10000, 10000):
            score(select(data, test, ms), by_day[train], ms, False)
