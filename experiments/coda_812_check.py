"""Independent counting route for T-812 using the same S120 workbook."""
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


SIZE = 32


def compare(times, phase, cepstrum, autocorr):
    p, c, a = [[D(str(v)) for v in col] for col in (phase, cepstrum, autocorr)]

    def hit(x, y, center=200):
        small, large = sorted((x, y))
        return abs(large*100 - center*small) <= small*5

    def near(v, i):
        err = abs(v-p[i])-abs(v-a[i])
        return .5 if err == 0 else float(err < 0)

    m = [hit(x, y) for x, y in zip(p, a)]
    for i, z in enumerate(a):
        yield 1, (m[i], hit(p[i], z, 180), hit(p[i], z, 220),
                  sum(hit(p[i], a[(i+j)%32]) for j in range(1, 32))/31)
        if m[i]:
            yield 2, (near(c[i], i), near(c[i-1], i), near(c[(i+1)%32], i))
            if i < 31:
                yield 4, (m[i+1], sum(m[:i]+m[i+1:])/31)
        if hit(z, c[i]):
            shift = z*D("0.5") if z > c[i] else z+z
            yield 3, tuple(float(abs(v-p[i])) for v in (shift, z, c[i]))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
