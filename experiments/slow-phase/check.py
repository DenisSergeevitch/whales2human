"""Recount from compressed exports using sorted searches and nearest grid points."""

import csv
import gzip
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha1
from pathlib import Path
from statistics import mean, stdev

BLOBS = {
    2022: "59a408ef163af985558acaaf8cde454271fc2638",
    2023: "acabb3cc29c1ec02b9f23cab0111a1387c591061",
    2024: "f5a046ad3c739bfe9f8ec57d5780e022498413d3",
}
MS = 20  # 50 microseconds per unit


def parse(s):
    return tuple(int(v.replace(".", "")) * 2 for v in s.split())


def bracket(series, t):
    return bisect_left(series, t + 60000) - bisect_left(series, t - 60000)


def pace(h, t):
    j = bisect_left(h, t - 5000)
    if j >= 3 and h[j - 3] >= t - 40000:
        x, y, z = h[j - 3 : j]
        a, b = y - x, z - y
        if 5000 < a < 32000 and 5000 < b < 32000 and 4 * a <= 5 * b and 4 * b <= 5 * a:
            return z, a, b


def residuals(h, center, beat, delay=0):
    last, a, b = beat
    step = (a + b) // 2
    i = bisect_left(h, center + 20000 - delay)
    result = []
    for mark in h[i : i + 3]:
        if mark + delay >= center + 60000:
            break
        d = mark + delay - last
        k = d // step
        grid = range((k - 1) * step, (k + 3) * step, step)
        result.append(tuple(min(abs(d - g - q) for g in grid) for q in (0, 400)))
    return result


def recount():
    for year, digest in BLOBS.items():
        path = Path(__file__).resolve().parents[1] / "slow-click-beat" / f"trains-{year}.csv.gz"
        data = path.read_bytes()
        if sha1(f"blob {len(data)}\0".encode() + data).hexdigest() != digest:
            raise ValueError(path.name)
        with gzip.open(path, "rt") as source:
            rows = list(csv.reader(source))[1:]
        by_file = defaultdict(dict)
        for rec, _, az, _, _, slow, _ in rows:
            by_file[rec][az, slow] = parse(slow)
        for rec, case, _, _, _, slow, hunt in rows:
            ticks = sorted(x for seq in by_file[rec].values() for x in seq)
            s, h = parse(slow), parse(hunt)
            week = datetime.strptime(rec.split(".")[1][:8], "%Y%m%d").isocalendar()[:2]
            for i, (a, t, b) in enumerate(zip(s, s[1:], s[2:]), 2):
                if abs(t - a - (b - t)) <= 4 or t < s[0] + 60000 or t > s[-1] - 60000:
                    continue
                real = pace(h, t)
                if not real or bracket(ticks, t) != 1:
                    continue
                best = None
                for z in reversed(h):
                    u = t - real[0] + z
                    if not s[0] + 60000 <= u <= t - 120000 or bracket(ticks, u):
                        continue
                    ref = pace(h, u)
                    if not ref or ref[0] != z:
                        continue
                    if all(85 * y <= 100 * x <= 115 * y for x, y in zip(ref[1:], real[1:])):
                        cost = sum(abs(x - y) for x, y in zip(ref[1:], real[1:]))
                        if best is None or cost < best[0]:
                            best = cost, u, ref
                if best:
                    _, u, ref = best
                    yield (
                        (year, rec, int(case), i, u // 2),
                        week,
                        (residuals(h, t, real), residuals(h, u, ref), residuals(h, u, ref, 400)),
                    )


def main():
    rows = list(recount())
    print("matched", len(rows))
    for title, arm in (("primary", 0), ("plant", 2)):
        by_week = defaultdict(list)
        outcome = Counter()
        for _, week, arms in rows:
            if len(arms[arm]) == len(arms[1]) == 3:
                delta = sum(a - b for a, b in arms[arm]) - sum(a - b for a, b in arms[1])
                outcome[(delta > 0) - (delta < 0)] += 1
                by_week[week].append(delta)
        points = [mean(v) / (3 * MS) for v in by_week.values()]
        avg = mean(points)
        width = 1.96 * stdev(points) / len(points) ** 0.5
        print(
            title,
            sum(outcome.values()),
            len(points),
            sorted(outcome.items()),
            f"{avg:+.4f} [{avg - width:+.4f}, {avg + width:+.4f}]",
        )


if __name__ == "__main__":
    main()
