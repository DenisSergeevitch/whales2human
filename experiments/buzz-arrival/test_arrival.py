"""T-385. Audit short leads and predict search endings on two tag pairs."""
import argparse
import csv
import hashlib
import math
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np


TRAINS = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
REPORT = "1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889"
# Seconds from midnight UTC on the first day. Elapsed origins from T-119,
# joint attachment windows and approach schedules from S101T Tables 3.7–8.
ORIGIN = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
WINDOW = {"182": (62236, 108052), "186": (83333, 128792)}
NO_SONAR = {"182": (80280, 82681), "186": (101520, 103921)}
ACTIVE = {"182": [(89640, 92041), (98880, 101299), (106740, 109141)],
          "186": [(117120, 119521), (124380, 126799), (131820, 134221)]}
DELAY = {"182": 30, "186": 38}
STEP = 5000  # milliseconds


class Mark(NamedTuple):
    key: int
    tag: str
    start: int
    end: int
    buzz: bool
    depth: float
    pitch: float
    speed: float
    xyz: tuple


def point(lat, lon, depth=0):
    lat, lon = map(math.radians, (lat, lon))
    r = 6371000 - depth
    return (r * math.cos(lat) * math.cos(lon), r * math.cos(lat) * math.sin(lon),
            r * math.sin(lat))


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")


def read(path):
    checked(path, TRAINS)
    tags = {k: {} for k in ORIGIN}
    counts = defaultdict(Counter)
    with path.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            tag = row["ind"].removeprefix("sw17_")
            if tag not in tags:
                continue
            c = counts[tag]
            c["rows"] += 1
            start = ORIGIN[tag] * 1000 + round(float(row["sfromtot"]) * 1000)
            width = round(float(row["duration"]) * 1000)
            midnight = datetime(2017, 7, 1 if tag.startswith("182") else 5)
            printed = (datetime.fromisoformat(row["GMTtime"]) - midnight).total_seconds()
            if not 0 <= start - printed * 1000 < 1000:
                raise ValueError("Check clock origin")
            if width == 0:
                assert float(row["ClickN"]) == 0
                c["empty"] += 1
                continue
            assert width > 0 and row["label"] in ("BUZZ", "RC")
            depth, pitch, speed, lat, lon = (
                float(row[name]) if row[name] not in ("", "NA") else math.nan
                for name in ("depth_first", "pitch_first", "vspeed_mean",
                             "Lat_whale", "Lon_whale"))
            mark = Mark(int(row[""]), tag, start, start + width, row["label"] == "BUZZ",
                        depth, pitch, speed, point(lat, lon))
            if start in tags[tag]:
                assert tags[tag][start][1:] == mark[1:]
                c["duplicate"] += 1
                continue
            c[row["label"]] += 1
            tags[tag][start] = mark
    for tag in tags:
        tags[tag] = sorted(tags[tag].values(), key=lambda m: m.start)
        if any(m.end > n.start for m, n in pairwise(tags[tag])):
            raise ValueError("Competing marks on " + tag)
        print("input", tag, dict(counts[tag]))
    return tags


def check_field(path, tags):
    """Check attachment and step distances, never print or store locations."""
    from pypdf import PdfReader

    checked(path, REPORT)
    pdf = PdfReader(path)
    text = " ".join(" ".join(pdf.pages[i].extract_text() for i in (30, 31)).split())
    for tag, seq in tags.items():
        anchor = re.search("sw17_" + tag + r" Sperm whale .{0,80}? "
                           r"(\d\d\.07\.2017 \d\d:\d{4}) ([\d.]+) ([\d.]+) ", text)
        if not anchor:
            raise ValueError("Cannot read Table 3.7")
        dt = datetime.strptime(anchor[1], "%d.%m.%Y %H:%M%S")
        time = dt.hour * 3600 + dt.minute * 60 + dt.second
        xy = point(float(anchor[2]), float(anchor[3]))
        fixes = [(m.start / 1000, m.xyz) for m in seq if math.isfinite(m.xyz[0])]
        steps = [(u - t, math.dist(x, y)) for (t, x), (u, y) in pairwise(fixes)]
        seconds = fixes[0][0] - time
        delta = math.dist(xy, fixes[0][1])
        print("field", tag, "first_s/m", round(seconds, 1), round(delta),
              "max_step_m/s", round(max(r / t for t, r in steps if t > .1), 3),
              "missing", len(seq) - len(fixes))
        if (any(math.dist(xy, x) > 2000 + 10 * abs(t - time) for t, x in fixes)
                or any(r > 2000 + 10 * t for t, r in steps)):
            raise ValueError("Placement suspect. Withhold path exclusions.")


def window(day):
    return tuple(v * 1000 for v in WINDOW[day])


def early(tags, day, details):
    """Reconstruct #350. Each cell compares every buzz to every regular start."""
    lo, hi = window(day)
    counts, cells = Counter(), defaultdict(list)
    for role, other in ("ab", "ba"):
        callers = tags[day + role]
        times = [a.start for a in callers]
        for b in tags[day + other]:
            if b.buzz:
                continue
            i = bisect_left(times, b.start + STEP)
            if not lo <= b.start < hi:
                counts["outside"] += 1
            elif i == len(times) or times[i] + 7000 > hi:
                counts["uncovered"] += 1
            elif b.end <= times[i] - STEP:
                counts["ended"] += 1
            elif not math.isfinite(b.depth + callers[i].depth):
                counts["depth"] += 1
            elif callers[i].end <= times[i] + 2000:
                counts["short"] += 1
            elif b.end <= times[i] + 2000:
                counts["pre" if b.end <= times[i] else "guard"] += 1
            else:
                counts["live"] += 1
                age = times[i] + 2000 - b.start
                band = bisect_right((15000, 30000, 60000, 120000), age)
                cells[b.tag, band, b.depth // 200].append((callers[i], b))

    sums, mass = [0., 0.], 0.
    # Label 0 is regular, 1 buzz. For each row the weight is the opposite
    # class's fraction in the cell (one comparison per opposite-class row).
    need = []
    for cell in cells.values():
        n = sum(a.buzz for a, _ in cell)
        if n in (0, len(cell)):
            counts["unmatched"] += len(cell)
            continue
        mass += n * (len(cell) - n) / len(cell)
        for a, b in cell:
            lag = (b.end - a.start) / 1000
            name = "buzz" if a.buzz else "regular"
            counts[name] += 1
            if details:
                print("early", b.tag, b.key, a.key, int(a.buzz), lag, int(lag <= 7))
            if lag > 7:
                continue
            counts[name + "_hit"] += 1
            sums[a.buzz] += (len(cell) - n if a.buzz else n) / len(cell)
            # Assume transmission at onset and allow an immediate reaction.
            x = tuple(u * (1 - a.depth / 6371000) for u in a.xyz)
            y = tuple(u * (1 - b.depth / 6371000) for u in b.xyz)
            d = math.dist(x, y)
            slack = d - 1600 * (lag + 2) - 2000 - 10 * ((b.end - b.start) / 1000 + 2)
            if not math.isfinite(d):
                counts[name + "_unknown"] += 1
            elif slack > 0:
                counts[name + "_early"] += 1
            if a.buzz and math.isfinite(slack):
                need.append((1 if b.tag.endswith("a") else -1, slack / 1600))
            print("hit", b.tag, b.key, a.key, name, lag, round(d / 1500, 3), round(slack, 1))
    # A shift of physical tag a by x seconds adds x to the lead for B=a
    # and subtracts x for B=b. The maximum is reached at a breakpoint.
    offsets = {0., *(sign * seconds for sign, seconds in need)}
    possible = max(sum(sign * x >= bound for sign, bound in need) for x in offsets)
    print("one_clock", day, "at_most", possible + counts["buzz_unknown"],
          "of", counts["buzz_hit"], "same buzz hits compatible")
    print("short", day, dict(counts), "rates_RC_buzz", *(round(v / mass, 8) for v in sums),
          "difference", round((sums[1] - sums[0]) / mass, 8))


def history(seq, i, t):
    """Only onset fields from the active train. The previous mark has ended."""
    m = seq[i]
    p = seq[i - 1] if i and seq[i - 1].end > t - 300000 else None
    buzzes = 0
    for j in range(i - 1, -1, -1):
        if seq[j].end <= t - 300000:
            break
        buzzes += int(seq[j].buzz)
    pitch = math.isfinite(m.pitch)
    velocity = bool(p and math.isfinite(p.speed))
    return (math.log((t - m.start) / 1000), m.depth, m.pitch if pitch else 0,
            not pitch, bool(p), math.log1p((p.end - p.start) / 1000) if p else 0,
            p.speed if velocity else 0, not velocity, bool(p and p.buzz), buzzes)


class Tick(NamedTuple):
    mark: Mark
    past: tuple
    # None = neither a sustained switch nor continued search
    cue: int | None
    buzz_key: int


def timeline(seq, day):
    lo, hi = window(day)
    ticks = {}
    for i, m in enumerate(seq):
        if m.buzz or m.start < lo:
            continue
        after = seq[i + 1] if i + 1 < len(seq) else None
        # Grid s is on five-second boundaries. Depending on the delay,
        # receiver decisions t can have a different whole-second phase.
        first = ((m.start + 999) // 1000) * 1000 + STEP
        for t in range(first, min(hi, m.end), 1000):
            cue, key = None, 0
            if m.end > t + STEP:
                cue = 0
            elif (after and after.buzz and after.start <= t + STEP
                  and after.end > after.start + 2000):
                cue, key = 1, after.key
            ticks[t] = Tick(m, history(seq, i, t), cue, key)
    return ticks


class Decision(NamedTuple):
    t: int
    a: Tick
    b: Tick
    own: tuple
    both: tuple
    y: bool


def decisions(ticks, day, delay, offset=0, report=False):
    """Shift the physical a clock relative to b. Use unshifted B as reference."""
    lo, hi = window(day)
    counts, result = Counter(), []
    for k, other in ("ab", "ba"):
        shift = offset * 1000 * (1 if k == "a" else -1)
        for t, b in ticks[day + other].items():
            s = t - (7 + delay) * 1000
            if s % STEP:
                continue
            u = s - shift
            a = ticks[day + k].get(u)
            if min(t, s, u) < lo or max(t + STEP, s + 7000, u + 7000) > hi:
                counts["uncovered"] += 1
            elif a is None or a.mark.start + shift < lo:
                counts["no_prior_A"] += 1
            elif a.cue is None:
                counts["other_transition"] += 1
            elif not math.isfinite(a.mark.depth + b.mark.depth):
                counts["depth"] += 1
            else:
                ns0, ns1 = NO_SONAR[day]
                own = b.past + ((t - lo) / 3600000, ns0 <= t / 1000 < ns1,
                                any(x <= t / 1000 < y for x, y in ACTIVE[day]))
                both = own + a.past + (abs(a.mark.depth - b.mark.depth),)
                result.append(Decision(t, a, b, own, both, b.mark.end <= t + STEP))
                counts["buzz" if a.cue else "control"] += 1
    if report:
        print("grid", day, delay, "B_ticks", sum(counts.values()), dict(counts))
    return result


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


def fit(train, field):
    x = np.asarray([getattr(d, field) for d in train], float)
    y = np.asarray([d.y for d in train], float)
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1
    x = np.column_stack((np.ones(len(x)), (x - mu) / sd))
    w = np.zeros(x.shape[1])
    penalty = np.diag([0.] + [10.] * (len(w) - 1))
    for _ in range(60):
        p = sigmoid(x @ w)
        g = x.T @ (p - y) + penalty @ w
        h = (x.T * (p * (1 - p))) @ x + penalty
        step = np.linalg.solve(h, g)
        w -= step
        if max(abs(step)) < 1e-10:
            def predict(test):
                v = np.asarray([getattr(d, field) for d in test], float)
                return sigmoid(w[0] + ((v - mu) / sd) @ w[1:])
            return predict
    raise ArithmeticError("Fit did not converge")


def errors(test, p, own):
    y = np.array([d.y for d in test], float)
    cue = np.array([d.a.cue for d in test])
    forecasts = np.column_stack((own, p, np.minimum(1, p + .05 * cue)))
    return forecasts, (forecasts - y[:, None]) ** 2, cue == 1


def gain(loss):
    return (loss[:, 1] - loss[:, 2]).mean()


def display(v):
    return " ".join(f"{n:.8f}" for n in v)


def evaluate(ticks, train, test, day, delay, details):
    model = fit(train, "both")
    p = model(test)
    forecasts, loss, warned = errors(test, p, fit(train, "own")(test))
    warnings = [d for d in test if d.a.cue]
    hours = np.array([d.t // 3600000 for d in warnings])
    hits = sum(d.y for d in warnings)
    controls = len(test) - len(warnings)
    n = len({d.a.buzz_key for d in warnings})
    assert n == len(warnings) and hits == len({d.b.mark.key for d in warnings if d.y})
    ok = n >= 30 and hits >= 3 and n - hits >= 30 and controls >= 30
    print("sample", day, delay, "warn_end/N", hits, n, "control_end/N",
          sum(d.y for d in test) - hits, controls, "B_trains_warn/all",
          len({d.b.mark.key for d in warnings}), len({d.b.mark.key for d in test}),
          "support", ok)
    print("Brier", day, delay, "warnings", display(loss[warned].mean(axis=0)),
          "all", display(loss.mean(axis=0)), "gain", display([gain(loss[warned])]))
    if delay != DELAY[day]:
        return
    if details:
        for d, pred in zip(test, forecasts):
            print("forecast", d.b.mark.tag, d.t, d.b.mark.key, d.a.mark.key, d.a.buzz_key,
                  int(d.y), *(f"{v:.12f}" for v in pred))
    for label in "ab":
        match = np.array([d.b.mark.tag.endswith(label) for d in warnings])
        print("recipient", day + label, "end/N",
              sum(d.y for d, keep in zip(warnings, match) if keep), match.sum(),
              "Brier", display(loss[warned][match].mean(axis=0)))
    leave = [gain(loss[warned][hours != h]) for h in np.unique(hours)]
    print("drop_UTC_hour", day, len(leave), display([min(leave), max(leave)]))
    null = []
    for k in range(-300, 301, 5):
        if k:
            moved = [d for d in decisions(ticks, day, delay, k) if d.a.cue]
            pred = model(moved)
            null.append(gain(errors(moved, pred, pred)[1]))
    actual = gain(loss[warned])
    print("shifts", day, sum(g >= actual - 1e-12 for g in null), len(null),
          "median", display([median(null)]))
    boost_range(day, p[warned], np.array([d.y for d in warnings], float))


def boost_range(day, p, y):
    """Exact in-sample envelope over additive boosts h in [0,1], capped at 1."""
    # Between successive caps loss(h)-loss(0) = a*h^2 + b*h + c.
    caps = 1 - p
    intervals = []
    best = (0., 0.)
    for lo, hi in pairwise(sorted({0., 1., *caps})):
        moving = caps > lo
        a = moving.sum()
        b = 2 * (p - y)[moving].sum()
        c = ((1 - y[~moving]) ** 2 - (p - y)[~moving] ** 2).sum()
        h = min(hi, max(lo, -b / (2 * a))) if a else lo
        best = min(best, (((a * h + b) * h + c) / len(p), h))
        disc = b * b - 4 * a * c
        if a and disc <= 0 or not a and c >= 0:
            continue
        if a:
            lo = max(lo, (-b - math.sqrt(disc)) / (2 * a))
            hi = min(hi, (-b + math.sqrt(disc)) / (2 * a))
        if hi > lo:
            if intervals and intervals[-1][1] == lo:
                lo = intervals.pop()[0]
            intervals.append((lo, hi))
    print("boost", day, "helpful_intervals", [display(z) for z in intervals],
          "best_h/gain", display([best[1], -best[0]]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--field", type=Path, help="check the original S101T PDF")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = read(args.csv)
    if args.field:
        check_field(args.field, tags)
    else:
        print("Field checks omitted. All distances conditional on reconstructed positions.")
    for day in WINDOW:
        early(tags, day, args.details)
    ticks = {k: timeline(seq, k[:3]) for k, seq in tags.items()}
    for name in ("delayed", "early", "late", "before"):
        lag = {d: dict(delayed=v, early=0, late=2*v, before=-12)[name] for d, v in DELAY.items()}
        sets = {d: decisions(ticks, d, lag[d], report=True) for d in WINDOW}
        for day, other in (("182", "186"), ("186", "182")):
            evaluate(ticks, sets[other], sets[day], day, lag[day], args.details)


if __name__ == "__main__":
    main()
