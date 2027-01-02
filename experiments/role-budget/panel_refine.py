"""Independent arithmetic for #4036 following its plan, Python standard library."""
import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, log
from pathlib import Path

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
tags = """sw106a sw114a sw119a sw061b sw078a sw085a sw090a sw091a sw097a
          sw100a sw103a sw115b sw133a sw134a""".split()
with path.open(newline="", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))
blocks = []
for tag in tags:
    relevant = sorted((r for r in rows if r["Tag"] == tag), key=lambda r: D(r["TsTo"]))
    unique = Counter(D(r["TsTo"]) for r in relevant)
    last = None
    for row in relevant:
        mark = D(row["TsTo"])
        if unique[mark] != 1 or row["Focal"] not in {"0.0", "1.0"}:
            last = None
            continue
        if last is None or last[0] != row["REC"] or mark - last[1] > 10:
            blocks.append([])
        blocks[-1].append(int(D(row["Focal"])))
        last = row["REC"], mark


def terms(b):
    n = len(b)
    d = sum(a != z for a, z in zip(b, b[1:]))
    return n, abs(2*sum(b)-n), d, Q(2*sum(b)*(n-sum(b)), n)


parts = list(map(terms, blocks))
total = sum(map(len, blocks)), len(blocks), sum(p[2] for p in parts)
print("N B changes", total)
assert total == (2888, 221, 1278)
