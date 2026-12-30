"""Reproduce the timing comparison from the published T-3786 tables."""

import csv
import hashlib
import itertools
import re
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEC = 10000
VIEWS = {
    "several": (25, "ABCEF", 0, 1200),
    "practice": (30, "GHIJ", 0, 600),
    "test": (30, "GHI", 600, 1380),
}
HASHES = {
    row.split("|")[1].strip(): re.findall(r"\b[0-9a-f]{64}\b", row)
    for row in (HERE / "plan.md").read_text(encoding="utf-8").splitlines()
    if row.startswith("| ")
}
CONTROLS = ["joint", "minus10", "plus10"] + [f"rotate{i}" for i in range(1, 30)]


def read(view, kind):
    path = HERE.parent / "echo-ears" / f"{kind}_{view}.csv"
    index = ("arrivals", "lines").index(kind)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[view][index]:
        raise ValueError(f"Wrong version of {path.name}")
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def between(xs, a, b):
    return xs[bisect_left(xs, a) : bisect_left(xs, b)]


def offset(a, b):
    gaps = sorted(y - x for x in a for y in b if abs(y - x) <= 85000)
    if not gaps:
        return None
    n, start = max((bisect_left(gaps, d + 300) - i, -d) for i, d in enumerate(gaps))
    return 150 - start if n >= 6 else None


def support(xs, t):
    return bisect_right(xs, t + 150) - bisect_left(xs, t - 150)


def rank(xs, q, history, panels):
    ds = between(xs, q - 15000, q - 499)
    local = sorted(ds, key=lambda d: -support(history, q - d))
    orders = {"first": ds, "local": local}
    for name, peers in panels.items():

        def count(d, peers=peers):
            return sum(bool(support(times, d + lag)) for lag, times in peers)

        orders[name] = sorted(local, key=count, reverse=True)
    return orders


def predict(peaks, target, start):
    early = {m: between(xs, start, start + 28 * SEC) for m, xs in peaks.items()}
    history = sorted(y - x for x in early[target] for y in early[target] if y > x)
    late = start + 30 * SEC
    peers = []
    for m, xs in peaks.items():
        if m != target and (lag := offset(early[target], early[m])) is not None:
            peers.append((lag, between(xs, late, late + 30 * SEC)))
    panels = {"joint": peers}
    for name, delta in [("minus10", -100), ("plus10", 100)]:
        panels[name] = [(lag + delta, xs) for lag, xs in peers]
    for i in range(1, 30):
        panels[f"rotate{i}"] = [
            (lag, sorted(late + (x - late + i * SEC) % (30 * SEC) for x in xs)) for lag, xs in peers
        ]
    xs = peaks[target]
    for q in between(xs, start + 40 * SEC, start + 50 * SEC):
        orders = rank(xs, q, history, panels)
        prefix = between(xs, start, q + 1)
        assert between(prefix, start, start + 28 * SEC) == early[target]
        again = rank(prefix, q, history, {"joint": peers})
        assert all(orders[k] == again[k] for k in ("local", "joint"))
        yield q, orders, len(peers)


def forecast():
    all_peaks, proposals = {}, {}
    for view, (_, sensors, begin, end) in VIEWS.items():
        peaks = {s: [] for s in sensors}
        for row in read(view, "arrivals"):
            peaks[row["microphone"]].append(int(Decimal(row["s"]) * SEC))
        for xs in peaks.values():
            xs.sort()
            assert all(y - x > 80 for x, y in itertools.pairwise(xs))
        all_peaks[view] = peaks
        for start in range(begin * SEC, end * SEC, SEC * 60):
            for m in sensors:
                for q, orders, n in predict(peaks, m, start):
                    proposals[view, m, q] = orders, n
    return all_peaks, proposals


def labels(all_peaks):
    proxy = defaultdict(set)
    for view, peaks in all_peaks.items():
        for row in read(view, "lines"):
            m = row["microphone"]
            mid, gap, slope = map(Decimal, (row["middle"], row["echo"], row["drift"]))
            for t in map(Decimal, row["clicks"].split()):
                u = SEC * t
                v = u + 10 * (gap + slope * (t - mid))
                xs = peaks[m]
                for d in xs[bisect_left(xs, u - 40) : bisect_right(xs, u + 40)]:
                    for q in xs[bisect_left(xs, v - 40) : bisect_right(xs, v + 40)]:
                        if 500 <= q - d <= 15000:
                            proxy[view, m, q].add(d)
    return proxy


def crossing(xs, a, b):
    x = xs[bisect_right(xs, min(a, b))]
    return x if x < max(a, b) else ""


def score():
    peaks, proposals = forecast()
    proxy = labels(peaks)
    for (view, m, q), (orders, n) in proposals.items():
        ds = orders["first"]
        marks = proxy[view, m, q]
        assert marks.issubset(ds)
        reason = (
            "empty"
            if not ds
            else "unmarked"
            if not marks
            else "conflict"
            if len(marks) > 1
            else "single"
            if len(ds) == 1
            else "scored"
        )
        row = {
            "day": VIEWS[view][0],
            "mic": m,
            "block": q // (300 * SEC),
            "q": q,
            "peers": n,
            "status": reason,
            "candidates": len(ds),
        }
        if reason == "scored":
            (ref,) = marks
            row.update(ref=ref, **{key: order[0] for key, order in orders.items()})
            xs = peaks[view][m]
            row["between"] = crossing(xs, row["local"], row["joint"])
            for key in ("local", "joint"):
                row[key + "_cross"] = crossing(xs, ref, row[key])
                other = next(x for x in orders[key] if x != ref)
                row[key + "_removed"] = other
                row[key + "_forced_cross"] = crossing(xs, ref, other)
        yield row


def summary(rows):
    counts = Counter(r["status"] for r in rows)
    valid = [r for r in rows if r["status"] == "scored"]
    wins = [sum(r[key] == r["ref"] for r in valid) for key in ["first", "local"] + CONTROLS]
    changes = [sum(r["local"] != r["joint"] for r in valid)]
    changes.extend(
        sum(bool(r[key]) for r in valid)
        for key in (
            "between",
            "local_cross",
            "joint_cross",
            "local_forced_cross",
            "joint_forced_cross",
        )
    )
    return (
        [len(rows)]
        + [counts[k] for k in ("empty", "unmarked", "conflict", "single", "scored")]
        + wins[:5]
        + [max(wins[5:])]
        + changes
    )


def main():
    rows = list(score())
    if sys.argv[1:] == ["--cases"]:
        writer = csv.DictWriter(sys.stdout, max(rows, key=len).keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    print(
        "day view total empty unmarked conflict single scored first local joint -10 +10 bestShift different between localX jointX removedLocalX removedJointX"
    )
    for day, sensors in [(25, "ABCEF"), (30, "GHIJ")]:
        group = [r for r in rows if r["day"] == day]
        print(day, "all", *summary(group))
        for mic in sensors:
            print(day, mic, *summary([r for r in group if r["mic"] == mic]))
        for block in sorted({r["block"] for r in group}):
            print(day, f"omit{block}", *summary([r for r in group if r["block"] != block]))
        valid = [r for r in group if r["status"] == "scored"]
        print(day, "rotations", *(sum(r[key] == r["ref"] for r in valid) for key in CONTROLS[3:]))
        print(day, "calibrated peers", sorted(Counter(r["peers"] for r in valid).items()))


if __name__ == "__main__":
    main()
