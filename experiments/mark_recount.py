"""Rebuild T-242 from source with a separate BFGS fit. Print cases to stdout."""

import csv
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import accumulate
from math import fsum, log, tanh
from pathlib import Path
from statistics import fmean, pstdev
from typing import NamedTuple

import xlrd


DEV = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
MS = 1_000_000


def ns(value):
    return int((Decimal(str(value)) * 10**9).to_integral_value(ROUND_HALF_EVEN))


def sources(root):
    first = root / "S01/sperm-whale-dialogues.csv"
    later = root / "S19A/retag.csv"
    may = sorted((root / "S04").glob("*.xls"))
    fingerprint = sha256()
    for path in [first, *may, later]:
        fingerprint.update(path.name.encode() + sha256(path.read_bytes()).digest())
    if fingerprint.hexdigest() != "16ca116f4c250553f9b085a1689a533c193e0b7a6b2a3eff8d0c6ab62d800a20":
        raise ValueError("Unexpected source files")

    for path, tags in [(first, DEV), (later, ("sw103a",))]:
        with path.open(encoding="utf8", newline="") as handle:
            for line, row in enumerate(csv.DictReader(handle), 2):
                rec = row["REC"]
                if rec[:6] in tags:
                    gaps = (ns(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"])))
                    times = tuple(accumulate(gaps, initial=ns(row["TsTo"])))
                    yield rec[:6], rec, line, int(row["Whale"]), times
    for path in may:
        if path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if set(sheet.col_values(1, 1)) - {0, 1}:
            continue
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = tuple(ns(v) for v in row[4:] if v != "")
            yield path.stem[:5], path.stem, i + 1, int(row[1]), times


class Case(NamedTuple):
    key: tuple  # excerpt, B line, k, A line, A index (all one-based)
    y: int
    phase: int
    pace: int
    clean: int
    indicators: tuple
    history: tuple


def window(index, lo, hi):
    return index[bisect_left(index, (lo,)):bisect_left(index, (hi + 1,))]


def decisions(root):
    by_excerpt = defaultdict(dict)
    microphones = defaultdict(list)
    for day, rec, line, role, times in sources(root):
        scope = rec if "_Coda_" in rec else day
        by_excerpt[day, rec, scope][line] = role, times
        microphones[scope].extend((t, line) for t in times)
    for clicks in microphones.values():
        clicks.sort()

    for (day, rec, scope), rows in by_excerpt.items():
        marks = sorted((t, line, j) for line, (_, times) in rows.items()
                       for j, t in enumerate(times))
        for b, (role, times) in rows.items():
            for k in range(3, len(times) + 1):
                first, left, right = times[k - 3:k]
                p, g = left - first, right - left
                if not (30 * MS <= min(p, g) and max(p, g) <= 300 * MS
                        and 5 * max(p, g) <= 6 * min(p, g)):
                    continue
                hits = [m for m in window(marks, left, right) if m[1] != b]
                if len(hits) != 1:
                    continue
                t, a, j = hits[0]
                other, train = rows[a]
                if role == other or min(t - left, right - t) <= 2 * MS:
                    continue
                if not j or train[j - 1] >= left:
                    continue
                h = t - train[j - 1]
                if not 30 * MS <= h <= 300 * MS:
                    continue

                phase = (t - left < right - t) - (t - left > right - t)
                short, long = sorted((g, h))
                pace = (10 * long <= 11 * short) - (4 * long >= 5 * short)
                early = [r for r, seq in rows.values()
                         if times[0] - 10_000 * MS <= seq[0] < times[0]]
                history = (log(g / MS), log(g / p), log((times[1] - times[0]) / MS),
                           log((right - times[0]) / MS), early.count(role),
                           len(early) - early.count(role))
                pos = tuple(int(min(k, 8) == i) for i in range(3, 9))
                disputed = day in DEV and {a, b} & {2100, 2152}
                collision = any(
                    owner != line
                    for line, prefix in [(b, (first, left, right)), (a, (t - h, t))]
                    for stamp in prefix
                    for _, owner in window(microphones[scope], stamp - 2 * MS,
                                           min(right, stamp + 2 * MS)))
                yield day, Case((rec, b, k, a, j + 1), int(k < len(times)), phase, pace,
                                int(not (disputed or collision)), pos + (int(role == 1),),
                                history)
                break


def dot(x, y):
    return fsum(a * b for a, b in zip(x, y))


def logistic(z):
    return 0.5 + 0.5 * tanh(z / 2)


def bfgs(x, y):
    """Inverse BFGS. Halve steps that overshoot the directional minimum."""
    cols = list(zip(*x))
    n = len(cols)

    def grad(w):
        errors = [logistic(dot(row, w)) - target for row, target in zip(x, y)]
        return [dot(col, errors) + (w[j] if j else 0) for j, col in enumerate(cols)]

    w = [0.0] * n
    inverse = [[float(i == j) for j in range(n)] for i in range(n)]
    g = grad(w)
    for _ in range(200):
        if max(map(abs, g)) < 1e-10:
            return w
        step = [-dot(row, g) for row in inverse]
        for _ in range(50):
            new = [a + b for a, b in zip(w, step)]
            ng = grad(new)
            if dot(ng, step) <= -0.1 * dot(g, step):
                break
            step = [s / 2 for s in step]
        else:
            raise ArithmeticError("BFGS line search failed")
        change = [a - b for a, b in zip(ng, g)]
        v = [dot(row, change) for row in inverse]
        curvature = dot(step, change)
        if curvature <= 0:
            raise ArithmeticError("Nonpositive curvature")
        scale = 1 + dot(change, v) / curvature
        for i in range(n):
            for j in range(n):
                inverse[i][j] += (scale * step[i] * step[j] - step[i] * v[j]
                                  - v[i] * step[j]) / curvature
        w, g = new, ng
    raise ArithmeticError("BFGS did not converge")


def fit(training):
    stats = [(fmean(col), pstdev(col) or 1) for col in zip(*(c.history for c in training))]

    def design(c):
        centered = tuple((v - m) / sd for v, (m, sd) in zip(c.history, stats))
        return (1,) + c.indicators + centered

    x = [design(c) for c in training]
    y = [c.y for c in training]
    position = bfgs([row[:7] for row in x], y)
    baseline = bfgs(x, y)

    def predict(c):
        row = design(c)
        z = dot(row, baseline)
        signs = (0, c.phase, c.pace, -c.phase, -c.pace)
        return [logistic(dot(row[:7], position))] + [logistic(z + s * log(1.5)) for s in signs]

    return predict


def main(root):
    groups = defaultdict(list)
    for day, c in decisions(root):
        groups[day].append(c)
    print("day n y phase_changes pace_changes clean position base phase pace reverse_phase reverse_pace",
          file=sys.stderr)
    transfer = fit([c for d in DEV for c in groups[d]])
    for day in (*DEV, "sw103a", "sw140", "sw143"):
        predict = transfer
        if day in DEV:
            predict = fit([c for d in DEV if d != day for c in groups[d]])
        cases = groups[day]
        losses = []
        for c in cases:
            probs = predict(c)
            print(*c.key, c.y, c.phase, c.pace, *(f"{p:.14f}" for p in probs[:4]),
                  c.clean, sep="\t")
            losses.append([(p - c.y)**2 for p in probs])
        print(day, len(cases), sum(c.y for c in cases), sum(abs(c.phase) for c in cases),
              sum(abs(c.pace) for c in cases), sum(c.clean for c in cases),
              *(f"{fmean(col):.12f}" for col in zip(*losses)), file=sys.stderr)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
