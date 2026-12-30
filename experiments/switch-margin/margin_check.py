"""Independent check from the plan. No other project code required."""
import csv
import sys
import hashlib
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

TAGS = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
TEN = Decimal("10")


def read(src):
    src = Path(src)
    assert hashlib.sha256(src.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with src.open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    out = {}
    overall = Counter(input=len(data))
    for name in TAGS:
        rows = [r for r in data if r["Tag"] == "sw" + name]
        data = [r for r in data if r["Tag"] != "sw" + name]
        rows.sort(key=lambda r: Decimal(r["TsTo"]))
        times = Counter(Decimal(r["TsTo"]) for r in rows)
        prev = None
        words = []
        for r in rows:
            t = Decimal(r["TsTo"])
            if times[t] != 1:
                prev = None
                overall["tie"] += 1
            elif r["Focal"] not in ("1.0", "0.0"):
                prev = None
                overall["bad"] += 1
            else:
                if not prev or t - prev[0] > TEN or r["REC"] != prev[1]:
                    words.append("")
                words[-1] += r["Focal"][0]
                prev = t, r["REC"]
        out[name] = words
    print(overall, "nonpanel", len(data))
    return out


def turns(word):
    return sum(a != b for a, b in zip(word, word[1:]))


def score(word):
    n, b = len(word), word.count("1")
    return F(turns(word)*n - 2*b*(n-b), n)


def info(data):
    words = sum(data.values(), [])
    n = sum(map(len, words))
    b = sum(w.count("1") for w in words)
    s = sum(map(turns, words))
    assert (n, len(words), s) == (2888, 221, 1278)
    print("n blocks changes pooled local", n, len(words), s,
          float(F(2*b*(n-b)*(n-len(words)), n*(n-1))), float(s-sum(map(score, words))))
    print("longest", sorted(map(len, words), reverse=True)[:15])
    for t, w in data.items():
        print(t, len(w), sum(map(len, w)), float(sum(map(score, w))))


if __name__ == "__main__":
    data = read(sys.argv[1])
    info(data)
