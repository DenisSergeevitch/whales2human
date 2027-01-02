"""Exploratory calculation on published summaries. See plan.md for the estimand."""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
from fractions import Fraction

digests = {
    "coda-catalogue/codas-gulf.csv":
        "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "coda-catalogue/codas-pacific.csv":
        "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
}


def read(name):
    path = Path("experiments") / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError("Input differs from plan: " + name)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def groups(days):
    result = {}
    last = None
    for day in sorted(set(days)):
        if last is None or (date.fromisoformat(day) - date.fromisoformat(last)).days > 1:
            first = day
        result[day] = first
        last = day
    return result


def clear(sea):
    raw = read("coda-catalogue/codas-" + sea + ".csv")
    rows = []
    for x in raw:
        if x["grade"] != "clear" or not x["utc"]:
            continue
        rec = x["recorder"]
        day = x["utc"][:10]
        if (rec.endswith("_s9") and day >= "2020-04-02") or rec in {"kauai_a_01", "phr_a_05"}:
            continue
        n = int(x["nClicks"])
        gaps = tuple(round(float(x[f"ICI{i}"]) * 10000) for i in range(1, n))
        assert min(gaps) > 0
        rows.append((day, (rec, x["recording"]), float(x["start_s"]), x["coda"], gaps))
    block = groups(r[0] for r in rows)
    print(sea, "raw, retained, dates, blocks, clicks", len(raw), len(rows), len(block),
          len(set(block.values())), sum(len(r[-1]) + 1 for r in rows))
    return [(block[day], key, t, name, gaps) for day, key, t, name, gaps in rows]


def report(scores):
    # Rows hold a paired difference and its opportunity count separately.
    n = sum(s[0] for s in scores.values())
    a = sum(s[1] for s in scores.values())
    b = sum(s[2] for s in scores.values())
    print("block n observed reference")
    for day, (k, x, y) in sorted(scores.items()):
        print(day, k, f"{x:.5f} {y:.5f}")
    print("total", n, f"{a:.6f} {b:.6f}", "difference per opportunity", (a-b)/n)
    if len(scores) > 1:
        omit = {day: ((a-x)-(b-y))/(n-k) for day, (k, x, y) in scores.items()}
        print("omissions, extremal blocks", min(omit.values()), min(omit, key=omit.get),
              max(omit.values()), max(omit, key=omit.get))

for sea in ("gulf", "pacific"):
    scores = defaultdict(lambda: [0, 0, 0.])
    counts = Counter()
    example = None
    for block, key, t, name, g in clear(sea):
        if len(g) < 5:
            counts["short"] += 1
            continue
        beat = sorted(g[:3])[1]
        last = g[-1]
        if not 3*beat <= 2*last < 7*beat:
            counts["outside"] += 1
            continue
        d = 10*min(abs(last-2*beat), abs(last-3*beat))
        center, side = int(d <= beat), int(beat < d <= 3*beat)
        # Check the bin assignment with exact rational endpoints.
        x = Fraction(last, beat)
        assert center == sum(i-1 <= 10*x <= i+1 for i in (20,30))
        assert side == sum(i-3 <= 10*x < i-1 or i+1 < 10*x <= i+3 for i in (20,30))
        counts["central" if center else "flank" if side else "outer"] += 1
        if side and example is None:
            example = (name, round(float(x), 5))
        s = scores[block]
        s[0] += 1
        s[1] += center
        s[2] += side/2
    print(dict(counts), "flank ID, ratio", example)
    report(scores)
