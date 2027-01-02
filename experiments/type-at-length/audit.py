"""Reproduce #2709 and separate matches by both lengths. Python 3.11+."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

PARENT = runpy.run_path(str(Path(__file__).resolve().parents[1] / "heard-type-audit/audit.py"))
T = PARENT["T"]


def history(line, t):
    prior = [r for r in line if r["t0"] < t]
    p = next(r for r in reversed(prior) if r["wear"])
    h = next(r for r in reversed(prior)
             if not r["wear"] and r["t0"] > p["t0"] + p["dur"]
             and r["t0"] + r["dur"] <= t - .5)
    return p, h


def reconstruct(path):
    rows = T.load(path)  # checks the pinned digest
    with open(path, encoding="utf-8-sig") as src:
        data = list(csv.DictReader(src))
    lines = defaultdict(list)
    keep = [(i, r) for i, r in enumerate(data, 2)
            if r["Tag"] not in T.EXCLUDE_TAGS and r["Focal"] in ("1.0", "0.0")]
    for r, (i, raw) in zip(rows, keep, strict=True):
        r.update(row=i, bout=raw["Bout"])
        lines[r["tag"]].append(r)
    for line in lines.values():
        line.sort(key=lambda r: r["t0"])
    cases = PARENT["opportunities"](rows)  # checks deployment bounds digest
    print("input, retained rows, adjacent B pairs, parent cases:", len(data), len(rows),
          sum(max(0, sum(r["wear"] for r in line) - 1) for line in lines.values()), len(cases))
    print("exclusions:", sorted(Counter(w for c in cases for w in c["why"]).items()))
    assert len(cases) == 155
    triples = []
    for c in cases:
        t = c["t"]
        line = lines[c["tag"]]
        x, = [r for r in line if r["wear"] and r["t0"] == t]
        p, h = history(line, t)
        assert history([r for r in line if r["t0"] < t], t) == (p, h)
        assert (p["typ"], h["typ"], x["typ"]) == (c["P"], c["H"], c["X"])
        if not c["why"]:
            triples.append((p, h, x))
    assert len(triples) == 145 and sum(h["typ"] == x["typ"] for p, h, x in triples) == 79
    return triples, T.groups(rows)


def boxes(cases, key):
    groups = defaultdict(list)
    for p, h, x in cases:
        groups[key(p, h, x)].append((p, h, x))
    return groups


def matches(cases, level):
    """Mean under all permutations, sharp bounds and size of variable boxes."""
    def key(p, h, x):
        return (p["tag"], p["typ"], h["n"], x["n"], h["bout"])[:2 + level]

    mean = Fraction()
    low = high = movable = 0
    for box in boxes(cases, key).values():
        a = Counter(h["typ"] for p, h, x in box)
        b = Counter(x["typ"] for p, h, x in box)
        mean += Fraction(sum(a[k] * b[k] for k in a), len(box))
        least = max(0, max((a + b).values()) - len(box))
        most = sum((a & b).values())
        low += least
        high += most
        if most > least:
            movable += len(box)
    return mean, low, high, movable


def report(label, cases, bout=False):
    m = sum(h["typ"] == x["typ"] for p, h, x in cases)
    own = sum(p["typ"] == x["typ"] for p, h, x in cases)
    both = sum(p["typ"] == h["typ"] == x["typ"] for p, h, x in cases)
    e0, e1 = (matches(cases, i)[0] for i in (0, 1))
    e2, lo, hi, movable = matches(cases, 3 if bout else 2)
    verdict = "undefined" if m <= e0 else "below" if 2*(m-e2) < m-e0 else "half+"
    if lo == hi:
        verdict = "fixed"
    print(f"{label:21} {len(cases):3} {m:3} {own:3} {m-both:2} {own-both:2} "
          f"{len(cases)-m-own+both:2} {float(e0):8.4f} {float(e1):8.4f} "
          f"{float(e2):8.4f} {float(m-e2):+8.4f} {lo:2}-{hi:<2} {movable:3} {verdict}")
    if label == "all":
        print("exact E0 E1 E2", e0, e1, e2)
        print("components", e1-e0, e2-e1, m-e2)


def main():
    cases, groups = reconstruct(sys.argv[1])
    marks = {r["row"]: r["n"] for c in cases for r in c}
    print("tags, distinct rows, listed clicks", len({x["tag"] for p, h, x in cases}),
          len(marks), sum(marks.values()))
    print("sample                  n   M   P H+ P+  -       E0       E1    fixed residual range var")
    for label, sample in [("all", cases), ("named fives", [c for c in cases if all(
            r["n"] == 5 and r["typ"] in ("1+1+3", "5R1", "5R2") for r in c)])]:
        same = [c for c in sample if c[0]["bout"] and
                len({(r["date"], r["bout"]) for r in c}) == 1]
        for local, subset in [(False, sample), (True, same)]:
            report(label + (" + bout" if local else ""), subset, local)
            print("H", sorted(Counter(h["typ"] for p, h, x in subset).items()))
    for day, sample in sorted(boxes(cases, lambda p, h, x: x["date"]).items()):
        report(day, sample)
    for group, sample in sorted(boxes(cases, lambda p, h, x: groups[x["tag"]]).items()):
        name = ",".join(sorted({x["tag"][2:] for p, h, x in sample}))
        report(name, sample)
        report("omit " + name, [c for c in cases if groups[c[2]["tag"]] != group])
    if "--rows" in sys.argv:
        print("source rows P H X, H and P predictions (1=correct)")
        for p, h, x in cases:
            print(p["row"], h["row"], x["row"], int(h["typ"] == x["typ"]),
                  int(p["typ"] == x["typ"]))


if __name__ == "__main__":
    main()
