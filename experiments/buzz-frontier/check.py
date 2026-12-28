"""Recount from decimal click lists using frozen windows, then bound a partial move."""

import re
import sys
from bisect import bisect_left
from decimal import Decimal
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
from statistics import mean

# Seconds relative to the pair's first origin. Screen endpoints on that clock.
PAIRS = [
    ("sw18_140", "ab", "2093.46", 0, None),
    ("sw19_241", "ab", "4230", 8646, 29371),
    ("sw19_255", "bc", "3092", "3257.6", "31637.6"),
    ("sw19_259", "ab", "3804", "6624.8", 21061),
    ("sw21_215", "ab", "13570.05", 0, None),
]
S = 1000000


def micros(x):
    return round(Decimal(x) * S)


class ListView:
    def __init__(self, ticks):
        self.t = sorted(ticks)
        self.z = list(map(ticks.get, self.t))
        gaps = [b - a for a, b in zip(self.t, self.t[1:])]
        self.starts = [0] + [i + 1 for i, g in enumerate(gaps) if g >= 480 * S]
        self.hunt = [
            r for r, end in zip(self.starts, self.starts[1:] + [len(self.t)]) for _ in range(r, end)
        ]
        s = "".join("x" if g < 100000 else "." for g in gaps)
        self.short = [self.t[i + 1] for i, flag in enumerate(s) if flag == "x"]
        self.copies = [self.t[m.start() + 10] for m in re.finditer(r"(?=x{10})", s)]
        self.train = []
        previous = -S
        for match in re.finditer(r"x+", s):
            i, j = match.span()
            if j - i >= 10 and self.t[i] - previous >= S and self.z[i + 10] >= 200:
                self.train.append(i + 10)
            previous = self.t[j]


def read(path):
    tags = {}
    for pair, letters, delay, start, end in PAIRS:
        for tag, lag in zip(letters, [0, delay]):
            tags[pair + tag] = micros(lag), micros(start), micros(end) if end else 10**14
    groups = {name: {} for name in tags}
    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == (
            "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
        )
    with path.open() as f:
        next(f)
        for row in f:
            _, seconds, name, depth = row.replace('"', "").split()
            if name in tags:
                delay, start, end = tags[name]
                t = micros(seconds) + delay
                if start <= t < end:
                    groups[name].setdefault(t, Decimal(depth))
    return {name: ListView(x) for name, x in groups.items()}


def recalculate(a, b, label, shift):
    first = {}
    for i in a.train:
        first.setdefault((a.hunt[i], int(a.z[i] // 50)), i)
    for (run, band), i in first.items():
        anchor = a.t[i] - 60 * S
        m = bisect_left(a.t, anchor + 1) - 1
        if m < run or anchor - a.t[m] > 10 * S:
            continue
        t = a.t[i] + (5 + shift) * S
        j = bisect_left(b.t, t) - 1
        k = bisect_left(b.t, t - 60 * S) - 1
        if k < 0 or t - b.t[j] > 10 * S or t - b.t[k] > 70 * S:
            continue
        r = b.hunt[j]
        if k < r or b.t[r] > t - 65 * S or min(b.z[k], b.z[j]) < 200:
            continue
        if any(t - 2 * S <= p < t for p in b.short):
            continue
        if any(abs(p - t + 5 * S) <= 2500000 for p in b.copies):
            continue
        x, d = a.z[i], b.z[j]
        history = [b.z[l] for l in b.train if r <= l <= j]
        if not history or min(abs(h - x) for h in history) < 30:
            continue
        h = min(history, key=lambda val: abs(val - x))
        z = b.z[r : j + 1]
        e = min(z, key=lambda val: abs(val - x))
        outer = max(min(z) - x, x - max(z)) >= 30
        whole = b.z[: j + 1]
        full = max(min(whole) - x, x - max(whole)) >= 30
        trend = d + d - b.z[k]
        away = (d - b.z[k]) * (x - d) <= 0
        key = f"{label}/{run}/{band}"
        answer = next(
            (p for p in b.train if j < p and b.hunt[p] == r and b.t[p] <= t + 180 * S), None
        )
        values = ()
        if answer is None:
            answer = "short" if b.t[-1] < t + 180 * S else "missing"
        elif b.t[answer - 10] < t:
            answer = "early"
        else:
            values = tuple(v - b.z[answer] for v in (x, e, h, a.z[m], d, trend))
            if shift == 0 and outer and abs(values[0]) < abs(values[1]):
                progress = []
                for lag in (-10, 0, 10):
                    stop = a.t[i - 10] + lag * S
                    marks = []
                    for tick in (stop - 60 * S, stop):
                        index = bisect_left(b.t, tick) - 1
                        if index < r or tick - b.t[index] > 10 * S:
                            break
                        marks.append(abs(x - b.z[index]))
                    progress.append(f"{marks[0] - marks[1]:.4f}" if len(marks) == 2 else "unknown")
                print(key, "pre-start progress (-10,0,+10 s)", *progress)
        record = [int(outer), int(full), int(away), answer]
        errors = [f"{abs(v):.4f}" for v in values] or ["-"]
        yield key, list(map(str, record)) + errors, values if outer else ()


def ceiling(days, col):
    weights = {Decimal(0), Decimal(1)}
    for rows in days.values():
        for row in rows:
            if row[col] != row[0]:
                weights.add(row[col] / (row[col] - row[0]))

    def loss(w):
        return mean(mean(abs(r[col] + w * (r[0] - r[col])) for r in rows) for rows in days.values())

    error, w = min((loss(w), w) for w in weights if 0 <= w <= 1)
    return f"weight {w:.6f} saving {loss(0) - error:.4f}"


def main():
    data = read(Path(sys.argv[1]) / "clall.txt")
    expected = {}
    for line in Path(__file__).with_name("output.txt").read_text().splitlines():
        if line.startswith("clock "):
            shift = int(line.split()[1])
            expected[shift] = {}
        if re.match(r"^\d{3}[a-c]{2}/", line):
            key, *result = line.split()
            expected[shift][key] = result

    primary = {}
    for shift in (0, -10, 10):
        seen = {}
        for pair, letters, *_ in PAIRS:
            for u, v in (letters, letters[::-1]):
                label = pair[-3:] + u + v
                for key, result, values in recalculate(
                    data[pair + u], data[pair + v], label, shift
                ):
                    assert result == expected[shift][key], (key, result, expected[shift][key])
                    seen[key] = result
                    if not shift and values:
                        primary[key] = values
        assert seen == expected[shift]
        print(shift, len(seen), "issues and outcomes agree to 0.0001 m")

    days = {
        day: [primary[k] for k in keys]
        for day, keys in groupby(sorted(primary), key=lambda k: k[:3])
    }
    print("primary", len(primary), "date means pooled equally")
    print(
        *(f"{mean(mean(abs(r[i]) for r in rows) for rows in days.values()):.4f}" for i in range(6))
    )
    for omit in ["none", *days]:
        panel = {day: rows for day, rows in days.items() if day != omit}
        print("omit", omit, "E", ceiling(panel, 1), "trend", ceiling(panel, 5))


if __name__ == "__main__":
    main()
