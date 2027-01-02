"""Independent row scan and donor enumeration. No imports from the parent or audit."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong input: {path.name}")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def twin(a, b):
    return a["nClicks"] == b["nClicks"] and all(
        abs(float(a[f"ICI{i}"]) - float(b[f"ICI{i}"])) <= .002
        for i in range(1, min(41, int(a["nClicks"]))))


def scan():
    dep = Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv"
    limits = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
              for r in read(dep, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")}
    table = read(Path(sys.argv[1]), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    tags, wearers = defaultdict(list), defaultdict(list)
    for i, r in enumerate(table, 2):
        if r["Tag"] in {"sw114a", "sw133b"} or r["Focal"] not in {"1.0", "0.0"}:
            continue
        r["i"] = i
        r["s"] = float(r["TsTo"])
        r["e"] = r["s"] + float(r["Duration"])
        r["d"] = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        k = r["guy_coda_type"]
        r["k"] = k if k in {"", "5R1", "5R2", "1+1+3", "10i", "4R2"} else "other"
        tags[r["Tag"]].append(r)
        if r["Focal"] == "1.0":
            wearers[r["d"]].append(r)
    count = 0
    kept = []
    for tag, seq in sorted(tags.items()):
        p = None
        others = [o for o in seq if o["Focal"] == "0.0"]
        for x in sorted(seq, key=lambda a: a["s"]):
            if x["Focal"] == "0.0":
                continue
            prev, p = p, x
            if prev is None or not 1 <= x["s"] - prev["e"] <= 20:
                continue
            prior = [a for a in others if a["s"] < x["s"]]
            if any(a["e"] > x["s"] - .5 for a in prior):
                continue
            h = max(prior, key=lambda a: (a["s"], a["i"]), default=None)
            if not h or h["s"] <= prev["e"] or not all(a["k"] for a in (prev, h, x)):
                continue
            count += 1
            start, end = limits["sw" + x["d"][-2:] + "_" + tag[2:]]
            if prev["s"] < start or x["e"] > end:
                continue
            if any(twin(w, b) for b in (prev, x) for w in wearers[b["d"]] if w["Tag"] != tag):
                continue
            if any(w["Focal"] == "1.0" and abs(w["s"]-h["s"]) <= 2 and twin(h, w) for w in seq):
                continue
            kept.append((prev, h, x))
    assert (count, len(kept)) == (155, 145)
    return kept


def compare(cases, n):
    def group(c):
        p, h, x = c
        return (p["Tag"], p["k"], h["nClicks"], x["nClicks"])[:n]

    total = Fraction()
    for c in cases:
        donors = [h["k"] for p, h, x in cases if group((p, h, x)) == group(c)]
        total += Fraction(donors.count(c[2]["k"]), len(donors))
    return total


cases = scan()
expected = [compare(cases, n) for n in (2, 3, 4)]
print("donor expectations", *expected)
assert expected == [Fraction(51773, 693), Fraction(1429, 18), 79]
cohorts = defaultdict(list)
for p, h, x in cases:
    cohorts[p["Tag"], p["k"], h["nClicks"], x["nClicks"]].append((h["k"], x["k"]))
assert sum(h == x for box in cohorts.values() for h, x in box) == 79
variation = Counter((len({a for a, b in box}) > 1, len({b for a, b in box}) > 1)
                    for box in cohorts.values())
print("variation (H, X)", sorted(variation.items()))
assert not variation[True, True]
swaps = changed = 0
for box in cohorts.values():
    for (a, b), (c, d) in combinations(box, 2):
        swaps += 1
        changed += (a != c)
        assert (a == b) + (c == d) == (a == d) + (c == b)
print("boxes, pairs, swaps of different types", len(cohorts), swaps, changed)
fives = [c for c in cases if all(r["nClicks"] == "5" and r["k"] in {"5R1", "5R2", "1+1+3"} for r in c)]
print("fives, H matches, P matches", len(fives), sum(h["k"] == x["k"] for p, h, x in fives),
      sum(p["k"] == x["k"] for p, h, x in fives))
for p, h, x in fives:
    if x["k"] != p["k"]:
        print("own miss", x["d"], p["k"], h["k"], x["k"])
if "--rows" in sys.argv:
    for p, h, x in cases:
        print(p["i"], h["i"], x["i"], int(h["k"] == x["k"]), int(p["k"] == x["k"]))
