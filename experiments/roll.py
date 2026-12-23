import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, combinations, product
from math import ceil
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAGS = {
    "2014-04-16": ("106a", "106b"),
    "2014-04-24": ("114b",),
    "2014-04-29": ("119a", "119b"),
    "2015-03-02": ("061b",),
    "2015-03-19": ("078a", "078c"),
    "2015-03-26": ("085a",),
    "2015-03-31": ("090a", "090b"),
}
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}


@dataclass
class Window:
    date: str
    tag: str
    row: int
    time: Decimal
    slow: bool
    history: list
    change: float
    level: bool


def inputs(root):
    manifest = Path(__file__).with_name("inputs.sha256")
    digests = {name: digest for digest, name in map(str.split, manifest.read_text().splitlines())}

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
            raise ValueError(f"Wrong version of {name}")
        return path

    calls = defaultdict(list)
    with checked("S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if not any(tag[:3] == group[0][:3] for group in TAGS.values()):
                continue
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Nonpositive gap on row {row}")
            times = list(accumulate(gaps, initial=Decimal(r["TsTo"])))
            calls[tag].append((row, int(r["Whale"]), times))

    sensors = {}
    for date, tags in TAGS.items():
        for tag in tags:
            data = loadmat(checked(f"S06/sw{date[2:4]}_{tag}prh10.mat"), squeeze_me=True,
                           variable_names=["fs", "p", "pitch", "roll"])
            if data["fs"] != 10:
                raise ValueError(f"Expected 10 Hz for {tag}")
            trace = np.column_stack([data["p"], data["pitch"], data["roll"]])
            if tag in RELEASE:
                trace = trace[:10 * (RELEASE[tag] - 30)]
            sensors[tag] = trace
    return calls, sensors


def distance(a, b):
    return abs((a - b + 180) % 360 - 180)


def measure(trace, start, end):
    section = trace[max(0, start - 110):end + 51]
    if start < 110 or end + 50 >= len(trace) or not np.isfinite(section).all():
        return "coverage"
    pitch = np.convolve(np.degrees(trace[end - 54:end + 51, 1]), np.ones(5) / 5, "valid")
    if np.max(abs(pitch[:51])) >= 45:
        return "steep"

    def roll(i):
        angles = trace[i - 4:i + 1, 2]
        return np.angle(np.exp(1j * angles).mean(), deg=True)

    depth = trace[end - 4:end + 1, 0].mean()
    prior = trace[end - 54:end - 49, 0].mean()
    r, past = roll(end), roll(end - 50)
    history = [depth, pitch[50], np.sin(np.radians(r)), np.cos(np.radians(r)),
               depth - prior, pitch[50] - pitch[0], distance(r, past),
               distance(past, roll(end - 100)), distance(r, roll(start))]
    return history, distance(r, roll(end + 50)), np.max(abs(pitch[51:])) < 45


def select(calls, sensors, alternate=False, offset=0, separation=10):
    counts = Counter()
    windows = []
    for date, tags in TAGS.items():
        tag = tags[-1] if alternate else tags[0]
        previous = counts.copy()
        rows = calls[tag]
        counts.update(rows=len(rows), marks=sum(len(times) for _, _, times in rows))
        marks = sorted((t, row) for row, _, times in rows for t in times)
        clock = [t for t, _ in marks]
        starts = sorted((times[0], role) for _, role, times in rows)
        openings = []
        for row, role, times in rows:
            if role != 2:
                counts["other_role"] += 1
            elif len(times) < 5:
                counts["short"] += 1
            else:
                openings.append((times[4], row, times[:5]))
        last = -10
        margin = Decimal(separation) / 1000
        for t, row, clicks in sorted(openings):
            if any(other != row for c in clicks
                   for _, other in marks[bisect_left(clock, c - margin):
                                         bisect_right(clock, min(c + margin, t))]):
                counts["conflict"] += 1
                continue
            first = clicks[0]
            m = measure(sensors[tag], int(first * 10) + offset, int(t * 10) + offset)
            if isinstance(m, str):
                counts[m] += 1
                continue
            if t - last <= 5:
                counts["overlap"] += 1
                continue
            last = t
            history, change, level = m
            recent = starts[bisect_left(starts, (first - 10,)):bisect_left(starts, (first,))]
            wearer = sum(role == 1 for _, role in recent)
            history.extend([wearer, len(recent) - wearer])
            windows.append(Window(date, tag, row, t, t - first >= Decimal(".5"),
                                  history, change, level))
        counts["retained"] = len(windows)
        if not alternate and offset == 0 and separation == 10:
            print("Selection", date, tag, dict(counts - previous))
    return windows, counts


def fit(x, y, dates, test):
    train = ~test
    a, b = x[train], y[train]
    _, idx, n = np.unique(dates[train], return_inverse=True, return_counts=True)
    weights = len(b) / (len(n) * n[idx])
    center = np.average(a, axis=0, weights=weights)
    scale = np.sqrt(np.average((a - center)**2, axis=0, weights=weights))
    z = (x - center) / np.where(scale > 1e-12, scale, 1)
    mean = np.average(b, weights=weights)
    weighted = z[train].T * weights
    coef = np.linalg.solve(weighted @ z[train] + 10 * np.eye(x.shape[1]), weighted @ (b - mean))
    return np.clip(mean + z[test] @ coef, 0, 1), coef[-1]


def score(x, y, dates, slow):
    predictions = np.empty((len(x), 2))
    slopes = []
    losses = []
    for day in np.unique(dates):
        test = dates == day
        predictions[test, 0], _ = fit(x, y, dates, test)
        predictions[test, 1], slope = fit(np.column_stack((x, slow)), y, dates, test)
        slopes.append(slope)
        losses.append(np.mean((predictions[test] - y[test, None])**2, axis=0))
    losses = np.array(losses)
    return (losses[:, 0] - losses[:, 1]).mean(), losses, slopes, predictions


def controls(windows, x, y, dates, slow, gain):
    deletions = []
    for day in np.unique(dates):
        keep = dates != day
        value = score(x[keep], y[keep], dates[keep], slow[keep])[0]
        print(f"Omit {day} gain {value:+.8f}")
        deletions.append(value)
    print(f"Date jackknife SE {np.std(deletions) * np.sqrt(len(deletions) - 1):.8f}")

    blocks = defaultdict(list)
    for i, w in enumerate(windows):
        blocks[w.tag, int(w.time // 300)].append(i)
    movable = [ix for ix in blocks.values() if len(set(slow[ix])) == 2]
    rng = np.random.default_rng(0)
    null = []
    for _ in range(999):
        shuffled = slow.copy()
        for ix in movable:
            shuffled[ix] = np.roll(slow[ix], rng.integers(len(ix)))
        null.append(score(x, y, dates, shuffled)[0])
    tail = sum(v >= gain - 1e-12 for v in null)
    print(f"Mixed blocks {len(movable)}/{len(blocks)} windows {sum(map(len, movable))}/{len(y)}")
    print(f"Rotations mean {np.mean(null):+.8f} tail {tail}/999 corrected {(tail + 1)/1000:.3f}")


def partners(calls):
    def gaps(times):
        return [b - a for a, b in zip(times[:4], times[1:5])]

    def openings(tag):
        return [(row, role, t[0], gaps(t)) for row, role, t in calls[tag] if len(t) >= 5]

    links = defaultdict(list)
    disputed = set()
    for left, right in combinations(sorted(calls), 2):
        if left[:3] != right[:3]:
            continue
        pairs = [(round(b - a), r, s, u, v)
                 for (r, u, a, g), (s, v, b, h) in product(openings(left), openings(right))
                 if all(abs(x - y) < Decimal(".002") for x, y in zip(g, h))]
        modes = Counter(p[0] for p in pairs).most_common()
        if not modes or modes[0][1] < 5 or (len(modes) > 1 and modes[0][1] == modes[1][1]):
            print("No offset", left, right, "best bins", modes[:2])
            continue
        offset, n = modes[0]
        decoys = sum(1 <= abs(k - offset) <= 10 for k, *_ in pairs)
        double = 0
        for k, r, s, u, v in pairs:
            if k != offset:
                continue
            links[r].append(s)
            links[s].append(r)
            if u == v == 1:
                disputed.update((r, s))
                double += 1
        print("Offset", left, right, offset, "pairs", n, "20 decoy bins", decoys, "double", double)
    return links, disputed


def frequencies(windows, details):
    losses = []
    for day in sorted({w.date for w in windows}):
        train = defaultdict(list)
        errors = []
        for w in windows:
            if w.date != day:
                train[w.history[6] >= 10, w.slow].append(int(w.change >= 10))
        for w in windows:
            if w.date != day:
                continue
            state = w.history[6] >= 10
            cell = train[state, w.slow]
            if not cell:
                print("Frequency abstention", day, w.row)
                continue
            p = np.array([np.mean(train[state, False] + train[state, True]), np.mean(cell)])
            errors.append((p - int(w.change >= 10))**2)
            if details:
                print("Frequency", day, w.row, "probabilities", p, "errors", errors[-1])
        losses.append(np.mean(errors, axis=0))
        print("Cells", day, "scored", len(errors), "training n", [len(train[k]) for k in
              product((False, True), repeat=2)], "Brier", losses[-1])
    print("Frequency Brier", np.mean(losses, axis=0))


def challenges(windows, calls, sensors, predictions, details):
    links, disputed = partners(calls)
    rows = {r: (tag, role, t) for tag in calls for r, role, t in calls[tag]}
    clean = []
    matched = []
    pre = Counter()
    for w, prob in zip(windows, predictions):
        first = rows[w.row][2][0]
        i = ceil(10 * first) - 1
        roll = sensors[w.tag][:, 2]
        before = np.angle(np.exp(1j * roll[i-54:i-49]).mean(), deg=True)
        now = np.angle(np.exp(1j * roll[i-4:i+1]).mean(), deg=True)
        prior = distance(now, before)
        pre[w.slow, bool(prior >= 10), bool(w.change >= 10)] += 1
        if details:
            print("Pre-onset", w.date, w.row, f"{prior:.6f}")
        if any(r in disputed and first - 10 <= t[0] < first for r, _, t in calls[w.tag]):
            if details:
                print("Disputed history", w.row)
            continue
        clean.append(w)
        if len(links[w.row]) != 1:
            continue
        partner = links[w.row][0]
        tag, role, times = rows[partner]
        if len(links[partner]) != 1 or role != 1 or partner in disputed:
            continue
        if w.slow != (times[4] - times[0] >= Decimal(".5")):
            continue
        if any(abs(c - t) <= Decimal(".01") for r, _, ts in calls[tag] if r != partner
               for t in ts if t <= times[4] for c in times[:5]):
            continue
        matched.append(w)
        print("Link", w.date, w.row, partner, "slow", int(w.slow), "event", int(w.change >= 10),
              "squared errors", np.round((prob - int(w.change >= 10))**2, 8))
    for slow, prior in product((False, True), repeat=2):
        hits = pre[slow, prior, True]
        print("Slow", int(slow), "prior event", int(prior), "future", hits, "/", hits + pre[slow, prior, False])
    for slow in (False, True):
        group = [w for w in matched if w.slow == slow]
        print("Linked slow", int(slow), "events", sum(w.change >= 10 for w in group), "/", len(group))
    report("simple", windows, {}, details)
    report("clean", clean, {"removed": len(windows) - len(clean)}, details)
    frequencies(windows, details)


def report(name, windows, counts, details):
    dates = np.array([w.date for w in windows])
    x = np.array([w.history for w in windows])
    prior = x[:, 6] >= 10
    if name == "simple":
        x = np.column_stack((x[:, :6], prior, x[:, 9:]))
    slow = np.array([w.slow for w in windows])
    y = np.array([int(w.change >= 10) for w in windows])
    gain, losses, slopes, predictions = score(x, y, dates, slow)
    errors = (predictions - y[:, None])**2
    misses = (predictions >= .5) != y[:, None]
    print(name, dict(counts))
    print("Date tag fast-events/n slow-events/n baseline augmented gain standardized-slope")
    mixed = 0
    for day, loss, slope in zip(np.unique(dates), losses, slopes):
        subset = dates == day
        mixed += int(len(set(slow[subset])) == 2)
        print(day, windows[np.flatnonzero(subset)[0]].tag, end=" ")
        for group in (~slow, slow):
            print(f"{y[subset & group].sum()}/{(subset & group).sum()}", end=" ")
        print(f"{loss[0]:.8f} {loss[1]:.8f} {loss[0]-loss[1]:+.8f} {slope:+.8f}")
    for label, group in (("fast", ~slow), ("slow", slow)):
        print(f"{label} events {y[group].sum()}/{group.sum()}")
    print(f"{name} mixed {mixed} events {y.sum()}/{len(y)} prior5>=10 {prior.sum()}",
          f"both {y[prior].sum()} misses {misses.sum(axis=0).tolist()}")
    print(f"{name} Brier {losses[:,0].mean():.8f} {losses[:,1].mean():.8f} gain {gain:+.8f}")
    if details:
        print("Set date tag row slow prior5 sinceFirst next5 event baseline augmented err0 err1 miss0 miss1")
        for w, event, p, e, m in zip(windows, y, predictions, errors, misses):
            print(name, w.date, w.tag, w.row, int(w.slow),
                  f"{w.history[6]:.6f} {w.history[8]:.6f} {w.change:.6f}", event,
                  f"{p[0]:.8f} {p[1]:.8f} {e[0]:.8f} {e[1]:.8f}", int(m[0]), int(m[1]))
    if name == "primary":
        controls(windows, x, y, dates, slow, gain)
    return predictions


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls, sensors = inputs(args.root)
    primary, counts = select(calls, sensors)
    predictions = report("primary", primary, counts, args.details)
    settled = [w for w in primary if max(w.history[6], w.history[8]) < 5]
    level = [w for w in primary if w.level]
    for name, subset in [("settled", settled), ("level", level)]:
        report(name, subset, {"removed": len(primary) - len(subset)}, args.details)
    for name, options in [("alternate", {"alternate": True}), ("early", {"offset": -5}),
                          ("late", {"offset": 5}), ("strict", {"separation": 50})]:
        report(name, *select(calls, sensors, **options), args.details)
    challenges(primary, calls, sensors, predictions, args.details)
