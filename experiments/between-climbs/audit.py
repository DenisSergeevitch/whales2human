"""Offline chronology on T-2404's published links. Python 3.11+, no packages."""

import csv
import hashlib
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import groupby, pairwise, product
from math import isfinite
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "behaviour-labels"
DAYS = {
    "sw14_119": ([0, 1870.17], ["ab"], [("a2b2", 834.13, 401.30)]),
    "sw15_061": (
        [0, 3833.84],
        ["bc"],
        [("c2b3", 626.97, 233.20), ("c3b4", 252.35, 30.73)],
    ),
    "sw15_078": (
        [0, 1224.22, 2466.84, 3053.39],
        ["abc", "cd"],
        [("a1c1", 517.47, 162.52), ("a2c2", 453.98, 404.94)],
    ),
    "sw15_091": (
        [0, 2011.47],
        ["ab"],
        [("a5b4", 895.59, 1579.67), ("b6a8", 447.34, -300.95)],
    ),
}


def verify(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Digest mismatch: {path.name}")
    return data


def rows(path, delimiter=","):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def lists(folder, day, offsets, pin):
    raw = defaultdict(dict)
    data = verify(folder / (day + ".txt"), pin["sha256"])
    if len(data) != int(pin["byte_stop"]) - int(pin["byte_start"]):
        raise ValueError(day)
    for line in data.splitlines():
        _, t, name, z = line.split()
        tag = name.strip(b'"').decode()
        if tag[:-1] != day:
            raise ValueError(tag)
        raw[tag[-1]].setdefault(float(t), float(z) if z != b"NA" else float("nan"))
    marks, depths, runs = {}, {}, {}
    for k, shift in offsets.items():
        times = sorted(raw[k])
        u = [
            t
            for i, t in enumerate(times)
            if (not i or t - times[i - 1] > 0.2)
            and (i + 1 == len(times) or times[i + 1] - t > 0.2)
        ]
        marks[k] = [t + shift for t in u]
        depths[k] = [raw[k][t] for t in u]
        runs[k] = []
        left = 0
        for i, (a, b) in enumerate(pairwise(u)):
            if b - a >= 480:
                z = [v for v in depths[k][left : i + 1] if isfinite(v)]
                if (
                    (left or u[0] >= 480)
                    and a - u[left] >= 600
                    and z
                    and median(z) >= 200
                ):
                    runs[k].append((u[left] + shift, a + shift))
                left = i + 1
    print(
        day,
        "rows/usual/candidate runs",
        len(data.splitlines()),
        sum(map(len, marks.values())),
        sum(map(len, runs.values())),
    )
    return marks, depths, runs, raw


def copies(u, v):
    for i, t in enumerate(u[:-4]):
        pos = bisect_left(v, t)
        for j in range(max(0, pos - 9), min(pos + 10, len(v) - 4)):
            if abs(v[j] - t) < 2.5 and all(
                abs((u[i + n + 1] - u[i + n]) - (v[j + n + 1] - v[j + n])) < 0.002
                for n in range(4)
            ):
                yield from u[i : i + 5]
                break


def onset(tag, run, offset, parts, wear, field, last=False):
    def time(s):
        return (
            offset + int(s) + (11.23 if tag == "sw15_091a" and int(s) >= 6432.4 else 0)
        )

    mid, end = sum(run) / 2, run[1]
    chunks = groupby(parts, lambda r: r[field] in {"descent", "bottom", "ascent"})
    for deep, group in chunks:
        rr = list(group)
        if not deep or not time(rr[0]["start_s"]) <= mid <= end < time(rr[-1]["end_s"]):
            continue
        up = [
            r
            for i, r in enumerate(rr)
            if r[field] == "ascent" and (not i or rr[i - 1][field] != "ascent")
        ]
        if last:
            up = up[-1:]
        if len(up) != 1:
            return None
        x = time(up[0]["start_s"])
        lo, hi = min(mid, x), max(end, x)
        if not time(wear["on_whale_s"]) <= lo <= hi < time(wear["off_whale_s"]):
            return None
        if tag == "sw15_078c" and hi >= offset + 16316:
            return None
        if tag == "sw15_091a" and lo < offset + 6443.63 and hi >= offset + 6432.4:
            return None
        if field == "phase" and any(
            r["tag_position"] != "ok"
            and time(r["start_s"]) <= hi
            and time(r["end_s"]) > lo
            for r in rr
        ):
            return None
        return x
    return None


def prior(times, z, c):
    def depth(a, b):
        values = [
            x
            for t, x in zip(times, z)
            if c + a <= t < c + b and t + 0.2 < c and isfinite(x)
        ]
        return median(values) if len(values) >= 3 else None

    a, b = depth(-70, -60), depth(-10, 0)
    if a is None or b is None:
        return "NA"
    return f"{a - b:+.2f}" + ("*" if a - b > 30 else "")


def order(x, y):
    # Times relative to A's last mark
    if y is None or x is None:
        return "NA"
    if y == x or y == 0:
        return "tie"
    if y < min(x, 0):
        return "before"
    if y > max(x, 0):
        return "after"
    return "gap-first" if x > 0 else "rise-first"


def stress(xs, ys, d):
    if None in (*xs, *ys):
        return "NA"
    answers = {
        order(x + i, y + j + k)
        for x, y, i, j, k in product(xs, ys, [-5, 5], [-5, 5], [-d, d])
    }
    return answers.pop() if len(answers) == 1 else "uncertain"


def run(folder, extra):
    pins = ROOT / "hunt-design/pins.tsv"
    verify(pins, "3125101ee9421ffe1ec8e4601b8c7b3a8087fa73c7d469c9ca8d4e05bb0bc6c3")
    ranges = {r["datekey"]: r for r in rows(pins, "\t")}
    verify(
        LABELS / "bouts.csv",
        "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7",
    )
    verify(
        LABELS / "deployments.csv",
        "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    )
    parts = defaultdict(list)
    for p in rows(LABELS / "bouts.csv"):
        parts[p["tag"]].append(p)
    wear = {r["tag"]: r for r in rows(LABELS / "deployments.csv")}
    results = []
    for day, (offsets, groups, targets) in DAYS.items():
        off = dict(zip(ranges[day]["suffixes"], offsets, strict=True))
        marks, z, runs, raw = lists(folder, day, off, ranges[day])
        flagged = defaultdict(set)
        for group in groups:
            for a, b in product(group, repeat=2):
                if a != b:
                    flagged[a].update(copies(marks[a], marks[b]))
        for name, dt, de in targets:
            a, b = name[0], name[2]
            hits = [
                (u, v)
                for u, v in product(runs[a], runs[b])
                if abs(v[0] - u[0] - dt) <= 0.0051 and abs(v[1] - u[1] - de) <= 0.0051
            ]
            if len(hits) != 1:
                print(name, "matches", len(hits))
                continue
            u, v = hits[0]
            c = u[1]
            start, end = [
                any(
                    abs(t - r[idx]) < 60
                    for k, r in [(a, u), (b, v)]
                    for t in flagged[k]
                )
                for idx in (0, 1)
            ]
            if end:
                print(name, "shared end")
                continue

            def shifts(k, r, day=day, off=off, c=c):
                values = [
                    onset(day + k, r, off[k], parts[day + k], wear[day + k], f)
                    for f in ("phase_b", "phase")
                ]
                return [None if x is None else x - c for x in values]

            xs, ys = shifts(a, u), shifts(b, v)
            x, y = xs[0], ys[0]
            print(
                name,
                "shared start",
                start,
                "prior A B",
                prior(marks[a], z[a], c),
                prior(marks[b], z[b], c),
            )
            for method, i in [("depth", 0), ("pitch", 1)]:
                xx, yy = xs[i], ys[i]
                print(
                    " ",
                    method,
                    "X-C Y-C Y-X",
                    *[
                        f"{n:+.2f}" if n is not None else "NA"
                        for n in (xx, yy, None if xx is None or yy is None else yy - xx)
                    ],
                    order(xx, yy),
                )
            stats = {
                "depth": order(x, y),
                "pitch": order(xs[1], ys[1]),
                "stress3": stress(xs, ys, 3),
                "stress30": stress(xs, ys, 30),
            }
            if x is not None and y is not None:
                stats.update(advance=order(x + 600, y + 600), known=480.2 < y < x)
            if extra:
                final = []
                for tag, span in [(a, u), (b, v)]:
                    moment = onset(
                        day + tag,
                        span,
                        off[tag],
                        parts[day + tag],
                        wear[day + tag],
                        "phase_b",
                        last=True,
                    )
                    final.append(None if moment is None else moment - c)
                print(
                    " final",
                    *[None if m is None else round(m, 2) for m in final],
                    order(*final),
                )
                stats["final"] = order(*final)
                if day == "sw15_061":
                    print(" raw after C", sum(c < t + off[a] < c + 480 for t in raw[a]))
                    for tag, shift in [(a, 0), (b, -3), (b, 0), (b, 3)]:
                        bins = []
                        for left in range(-60, 0, 10):
                            vals = [
                                v
                                for t, v in zip(marks[tag], z[tag])
                                if c + left <= t + shift < c + left + 10
                                and t + shift + 0.2 < c
                                and isfinite(v)
                            ]
                            bins.append(median(vals) if len(vals) >= 3 else None)
                        print(
                            " drops",
                            tag,
                            shift,
                            *[
                                None if None in (l, r) else round(l - r, 2)
                                for l, r in pairwise(bins)
                            ],
                        )
            results.append((day, start, stats))
    for k in ("depth", "pitch", "stress3", "stress30", "advance", "known", "final"):
        if k == "final" and not extra:
            continue

        def count(drop="", strict=False, k=k):
            return Counter(
                s.get(k, "NA")
                for day, start, s in results
                if day != drop and not (strict and start)
            )

        print(
            k,
            dict(count()),
            "clean starts",
            dict(count(strict=True)),
            "delete one",
            {label: [count(day)[label] for day in DAYS] for label in count()},
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]), "--checks" in sys.argv)
