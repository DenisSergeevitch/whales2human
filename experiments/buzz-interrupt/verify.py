"""Separate primary count. Uses direct interval scans and exact Brier arithmetic."""

from collections import defaultdict
from csv import DictReader
from fractions import Fraction as Q
from gzip import open as read_gzip
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
EXTRACT = HERE.parent / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
DIGEST = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"


def source():
    if sha256(EXTRACT.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("input mismatch")
    rows = defaultdict(list)
    with read_gzip(EXTRACT, "rt") as handle:
        for row_id, r in enumerate(DictReader(handle), 1):
            start = round(1000 * float(r["GMTtime"]))
            length = round(1000 * float(r["duration"]))
            if length > 0:
                rows[r["ind"][2:], r["label"]].append((start, start + length, row_id))
    for k, intervals in rows.items():
        merged = []
        for left, right, key in sorted(intervals, reverse=True):
            while merged and merged[-1][0] <= right:
                right = max(right, merged.pop()[1])
            merged.append((left, right, key))
        rows[k] = sorted(merged)
    return rows


def pairs(rows, a, b):
    a_rc, a_buzz = rows[a, "RC"], rows[a, "BUZZ"]
    b_rc, b_buzz = rows[b, "RC"], rows[b, "BUZZ"]
    first, last = [max(min(v)[0] for v in (a_rc + a_buzz, b_rc + b_buzz)),
                   min(max(r for l, r, k in v) for v in (a_rc + a_buzz, b_rc + b_buzz))]

    def history(idx, point, trigger):
        lo = b_buzz[idx][0]
        if idx < 3 or point < first + 60000 or point + 7000 > last:
            return None
        if any(l < point + 2000 and r > lo for l, r, _ in b_rc):
            return None
        prior = [point - l for l, r, _ in a_rc if l <= point - 5000 and
                 (point - 1000 <= r <= point if trigger else r >= point + 2000)]
        if not prior:
            return None
        edge = point if trigger else point + 2000
        if any(x < edge and y > point - 5000 for x, y, _ in a_buzz):
            return None
        older = sorted(r - l for l, r, _ in b_buzz[idx - 3:idx])
        return (log2(prior[0]), log2(older[1]),
                sum(point - 60000 <= l < point - 5000 for l, _, _ in a_buzz))

    marks = []
    for i, (l, r, b_key) in enumerate(b_buzz):
        possible = [a_mark for a_mark in a_buzz if l + 1000 < a_mark[0] < r]
        if not possible:
            continue
        point, end, a_key = possible[0]
        if min(r, end) < point + 2000:
            continue
        f = history(i, point, True)
        if not f:
            continue
        match = []
        for j, (x, y, ident) in enumerate(b_buzz[:i]):
            cut = point - l + x
            if y < cut + 2000 or cut + 7000 > l:
                continue
            g = history(j, cut, False)
            if g:
                dist = abs(f[0] - g[0]) + abs(f[1] - g[1]) + abs(f[2] - g[2])
                match.append((dist, -x, ident, int(y <= cut + 7000)))
        chosen = sorted(match)[:10]
        if len(chosen) >= 3:
            marks.append((a_key, b_key, point - l, r - point, int(r <= point + 7000),
                          sum(x[3] for x in chosen), *(x[2] for x in chosen)))
    return marks


def brier(row):
    y, count = row[4:6]
    p = Q(count + 1, len(row) - 4)
    return (y - p) ** 2, (y - p - (1 - p) / 5) ** 2


def main():
    inputs = source()
    summary = (HERE / "results.txt").read_text().split(" A shift", 1)[0].splitlines()
    expected = [tuple(map(int, s.split())) for s in summary if s and s[0].isdigit()]
    marks, gains = [], []
    for group in ("05_199a 05_199b 05_199c", "17_182a 17_182b", "17_186a 17_186b",
                  "19_241a 19_241b", "19_244a 19_245a", "19_255b 19_255c", "19_259a 19_259b"):
        tags = group.split()
        rows = [row for a, b in zip(tags, tags[1:] + tags[:1]) for row in pairs(inputs, a, b)]
        marks.extend(rows)
        if not rows:
            continue
        old, new = [mean(col) for col in zip(*map(brier, rows))]
        line = next(s for s in summary if s.startswith("sw" + tags[0] + "  "))
        if f"history={float(old):.6f} cue={float(new):.6f} gain={float(old - new):+.6f}" not in line:
            raise ValueError(line)
        if len(rows) >= 5:
            gains.append(old - new)
    if marks != expected:
        raise ValueError("a primary comparison differs")
    print(len(marks), "outcomes,", sum(len(r) - 6 for r in marks), "control links, all agree")
    print("Equal-group gain", mean(gains), f"= {float(mean(gains)):+.9f}")


if __name__ == "__main__":
    main()
