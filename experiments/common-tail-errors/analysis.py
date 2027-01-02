"""When three readers all miss a planted endpoint, how much does independent-error arithmetic understate the count?"""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
import re

FILES = {
    "experiments/own-clicks/made-gulf.csv":
        "31b591a46ee07880b7e423528eb33d1f1c2edfa4c41d7b18326b92ca9c0b8d12",
    "experiments/own-clicks/made-pacific.csv":
        "0e0b6cbc7d48aa08e610acd1c2914ed71cd3af5c6b79df365b1729a6dc25973a",
    "experiments/own-clicks/slow-gulf.csv":
        "3f3f5ec5a5ea9c90ca7c199c802d1ab3d6cd18130dde4eefb9a8f5b1ccf46c92",
    "experiments/own-clicks/slow-pacific.csv":
        "28d35d56924623cbf044897dd7538227408ae3e6423f063ce632af34853d247b",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2, table3, table4 = map(load, FILES)


def day(s):
    match = re.search(r"([0-9]{8})_[0-9]{6}", s)
    date = match.group(1)
    assert not ("_s9_" in s and date >= "20200402")
    return date


def test(data, check=False):
    grouped = defaultdict(list)
    for key, flags, host, donor in data:
        grouped[key].append(flags)
    lower = upper = observed = 0
    expected = Fraction()
    for cases in grouped.values():
        n = len(cases)
        a, b, c = map(sum, zip(*cases))
        expected += Fraction(a * b * c, n * n)
        if check:
            assert Fraction(a * b * c, n * n) == sum(
                Fraction(b * c, n * n) for x, _, _ in cases if x)
        observed += sum(all(x) for x in cases)
        lower += max(0, a + b + c - 2 * n)
        upper += min(a, b, c)
    assert lower <= observed <= upper
    return observed, expected, lower, upper


def describe(data):
    observed, expected, lo, hi = test(data, True)
    print(len(data), "triple misses", observed, "conditional %.4f" % expected,
          "feasible", lo, hi)
    a, b, c = map(sum, zip(*(r[1] for r in data)))
    print("marginal errors", a, b, c, "unstratified %.4f" % (a*b*c/len(data)**2))
    for order in sorted({r[0][0] for r in data}):
        part = [r for r in data if r[0][0] == order]
        t, exp, _, _ = test(part)
        print(order, len(part), t, "vs %.4f" % exp)
    for col, name in [(2, "host"), (3, "donor")]:
        contrasts = []
        for d in sorted({r[col] for r in data}):
            t, exp, _, _ = test([r for r in data if r[col] != d])
            contrasts.append((t - exp, d))
        print(name, len(contrasts), "omission excess %.4f (%s) to %.4f (%s)"
              % (*min(contrasts), *max(contrasts)))
    by_day = []
    for d in sorted({r[2] for r in data}):
        t, exp, _, _ = test([r for r in data if r[2] == d])
        by_day.append((t-exp, d, t, exp))
    print("lowest within-date excess %.4f on %s, %d vs %.4f" % min(by_day))


for path, rows in zip(FILES, [table1, table2, table3, table4]):
    data = []
    for r in rows:
        words = [r[x + "_end"] for x in ("place", "voice", "second")]
        if r["found"] != "1" or not all(words):
            continue
        key = r["order"], int(r["clicks"]), int(Decimal(r["loud"]) // 3)
        flags = tuple(int(x != "right") for x in words)
        data.append((key, flags, day(r["host"]), day(r["donor"])))
    print(path, "excluded", len(rows) - len(data))
    if data:
        describe(data)
