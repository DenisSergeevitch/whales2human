"""Signed changes to angular drift on the T-3626 sampling schedules."""
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from datetime import date, datetime
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
FILES = {}
for line in (ROOT / "steering-onset/inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    path = ROOT / ("aeon" if name.endswith(".gz") else "slow-listeners") / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    FILES[name] = path
assert len(FILES) == 8


def rows(name):
    with (gzip.open if name.endswith(".gz") else open)(FILES[name], "rt") as f:
        yield from csv.DictReader(f)


def distance(a, b):
    return abs((float(a) - float(b) + 180) % 360 - 180)


def schedules(year, prefix):
    tracks = defaultdict(lambda: defaultdict(list))
    for r in rows(prefix + "-tracks.csv.gz"):
        if r["tilt"] == "0":
            tracks[r["recording"]][r["whale"]].append(
                (int(r["second"]), float(r["bearing"])))
    bouts = defaultdict(list)
    for i, r in enumerate(rows(year + "-bouts.csv")):
        bouts[r["recording"]].append((round(100 * float(r["begin"])), i, r["bearing"]))
    used, minutes = set(), {}
    for r in rows(year + "-recordings.csv"):
        name = r["recording"]
        minute = name.split(".")[-1][:13]
        previous = minutes.setdefault(minute, name)
        assert previous == name
    assert set(bouts) <= set(minutes.values())
    counts = Counter()
    matched = set()
    for r in rows(year + "-drifts.csv"):
        name = r["recording"]
        assert minutes[name.split(".")[-1][:13]] == name
        if name not in bouts:
            continue
        matched.add(name)
        eligible = []
        for t, i, bearing in bouts[name]:
            counts["crossed"] += 1
            if 15 <= distance(bearing, r["bearing"]) <= 165:
                eligible.append((t, i))
            else:
                counts["angle"] += 1
        if not eligible:
            continue
        options = []
        for w, points in tracks[name].items():
            times, angles = zip(*sorted(points))
            if (times[0], times[-1]) == (int(r["begin"]), int(r["end"])):
                options.append((distance(mean(angles), r["bearing"]), w, times))
        best, w, times = min(options)
        assert best <= .06 and sum(a == best for a, *_ in options) == 1
        assert (name, w) not in used
        used.add((name, w))
        for t, i in eligible:
            x = tuple(100 * s - t for s in times)
            if sum(s > 0 for s in x) < 4:
                counts["short"] += 1
                continue
            counts["kept"] += 1
            yield (name, w), (t, i), x
    print(year, dict(sorted(counts.items())), "bouts without drift",
          sum(len(bouts[k]) for k in bouts.keys() - matched))


M = 6000  # centiseconds per minute


def slope(x, recover=True, smooth=False):
    # Integer numerators. Integral of a ramp over a centred minute.
    def h(s):
        if smooth:
            return max(s + M//2, 0)**2 - max(s - M//2, 0)**2
        return max(s, 0)
    y = [h(s) - h(s-M) - recover * (h(s-M) - h(s-2*M)) for s in x]
    num = len(x)*sum(s*v for s, v in zip(x, y)) - sum(x)*sum(y)
    den = len(x)*sum(s*s for s in x) - sum(x)**2
    return .5*num/den/(2*M if smooth else 1)


def check(x):
    # Independently use pairwise secants weighted by squared time distance.
    def height(t):
        return max(0, M - abs(t-M))
    a = b = 0
    for u, v in combinations(x, 2):
        a += (v-u)*(height(v)-height(u))
        b += (v-u)**2
    assert slope(x) == .5*a/b


def report(label, values):
    n = len(values)
    neg = sum(v < 0 for v in values)
    zero = values.count(0)
    print(label, n, neg, zero, n-neg-zero, f"{neg/n:.3f}", f"{mean(values):+.5f}")


def main():
    cases = list(schedules("2022", "sides")) + list(schedules("2024", "last"))
    groups = defaultdict(list)
    weeks = defaultdict(list)
    dates = defaultdict(list)
    seen = set()
    for key, bout, x in sorted(cases):
        day = datetime.strptime(key[0].split(".")[-1][:8], "%Y%m%d").date()
        later = [s for s in x if s > 0]
        check(later)
        delta = slope(later)
        dates[day].append(delta)
        weeks[(day-date(1970, 1, 1)).days//7].append(delta)
        groups["recovery"].append(delta)
        groups["retained"].append(slope(later, False))
        groups[key[0].split(".")[0]].append(delta)
        groups["whole"].append(slope(x))
        groups["averaged"].append(slope(later, smooth=True))
        if key not in seen:
            groups["earliest"].append(delta)
            seen.add(key)
        if x[1] <= 0 and x[-1] >= 2*M:
            groups["both"].append(delta)
    print("tracks bouts files dates weeks", len(seen),
          len({(k[0], b) for k,b,_ in cases}), len({k[0] for k in seen}),
          len(dates), len(weeks))
    print("sample n negative zero positive fraction_negative mean_deg/min")
    for label, values in groups.items():
        report(label, values)
    shares = [mean(v < 0 for k in weeks if k != w for v in weeks[k]) for w in weeks]
    print("delete week", min(shares), max(shares))
    for day in sorted(dates):
        report(day, dates[day])


if __name__ == "__main__":
    main()
