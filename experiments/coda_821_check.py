"""Independent counting route for T-821 using the same S120 workbook."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import fmean
import sys

from openpyxl import load_workbook


def files(path):
    if sha256(path.read_bytes()).hexdigest() != "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e":
        raise ValueError("Expected S120")
    book = load_workbook(path, read_only=True, data_only=True)
    mapping = defaultdict(set)
    rows = defaultdict(list)
    for sheet in book:
        stream = sheet.values
        next(stream)
        for y, kind, date, name, t, p, c, a in stream:
            name = name.strip()
            mapping[name].add((sheet.title, y, kind, date))
            rows[name].append(tuple(float(v) if v not in (None, "NA") else float("nan")
                                    for v in (t, p, c, a)))
    book.close()
    for name, keys in mapping.items():
        if len(keys) != 1:
            continue
        sheet, y, kind, d = next(iter(keys))
        if kind != "systematic recordings":
            continue
        times = Counter(r[0] for r in rows[name] if isfinite(r[0]))
        good = sorted(r for r in rows[name] if all(map(isfinite, r)) and times[r[0]] == 1
                      and 1.5 <= r[1] <= 4.5 and min(r[2:]) > 0)
        yield y < 2022, d, name, good


def check(path):
    groups = defaultdict(list)
    for early, d, name, data in files(path):
        for i in range(0, len(data)-SIZE+1, SIZE):
            for h, v in compare(*zip(*data[i:i+SIZE])):
                groups[early, h, d, name].append(v)
    nd = Counter((e, h) for e, h, d in {k[:3] for k in groups})
    nf = Counter(k[:3] for k in groups)
    totals = defaultdict(Counter)
    counts = Counter()
    for (e, h, d, name), values in groups.items():
        counts[e, h] += len(values)
        for j, col in enumerate(zip(*values)):
            totals[e, h][j] += fmean(col)/(nd[e,h]*nf[e,h,d])
    for key in sorted(totals, key=lambda x: (not x[0], x[1])):
        print("early" if key[0] else "late", key[1], counts[key], nd[key],
              *(f"{v:.8f}" for v in totals[key].values()))


SIZE = 64


def compare(t, p, c, a):
    x, y = p[::2], p[1::2]
    total = sum(x)
    q = sum(v*v for v in x)
    candidates = []
    for k in range(8, 25):
        part = sum(x[:k])
        loss = q - part**2/k - (total-part)**2/(32-k)
        candidates.append((round(loss, 10), k))
    j = min(candidates)[1]
    lo, hi = fmean(x[:j]), fmean(x[j:])
    if round(abs(lo-hi), 13) < .2:
        return
    slope = sum((i-15.5)*v for i, v in enumerate(x))/2728
    mean = total/32
    fixed, flat, trend, inside, linear = [], [], [], [], []
    for i, value in enumerate(y, 1):
        err = (value - (lo if i <= j else hi))**2
        fixed.append(err)
        flat.append((value-mean)**2)
        trend.append((value-mean-(i-16.5)*slope)**2)
        if j-4 < i < j+5:
            inside.append(err)
            linear.append((value - ((j+5-i)*lo+(i-j+4)*hi)/9)**2)
    yield 1, tuple(map(fmean, (fixed, flat, trend)))
    votes = []
    for cycle in (0, 16):
        s = [c[2*i+1]+a[2*i+1] for i in range(32)]
        s = s[cycle:] + s[:cycle]
        delta = (sum(s) - sum(s[:j])*32/j)/(32-j)
        votes.append(.5 if abs(delta) <= 2e-12 else int((delta > 0) == (hi > lo)))
    yield 2, votes

    def span(k):
        return t[2*k+1] - t[2*k-1]

    def score(eps):
        rank = 0
        for k in range(j-3, j+4):
            if k != j:
                rank += .5 if abs(span(j)-span(k)) <= eps else int(span(k) < span(j))
        return rank/6
    yield 3, (score(1e-9), .5, score(0))
    yield 4, (fmean(inside), fmean(linear))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
