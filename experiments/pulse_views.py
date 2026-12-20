"""Do the same two calls give the same pulse change at different recorders?"""
import argparse
import csv
import hashlib
from collections import Counter
from itertools import combinations, dropwhile, pairwise, product
from pathlib import Path
from statistics import median

# Development dates with more than one deployment in the table.
DATES = (("106a", "106b"), ("114a", "114b"), ("119a", "119b"),
         ("078a", "078b", "078c"), ("090a", "090b"))


def load(root):
    path = root / "retagged/codas.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Check the retagged table version")
    tags = {name: [] for group in DATES for name in group}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"][2:]
            if tag not in tags:
                continue
            gaps = [float(row[f"ICI{k}"] or 0) for k in range(1, 5)]
            if min(gaps) > 0:
                tags[tag].append((float(row["TsTo"]), i, gaps, row))
    return tags


def links(left, right, tol, decoy):
    hits = []
    for a in left:
        for b in right:
            gaps = b[2][::-1] if decoy else b[2]
            if all(abs(x - y) <= tol + 1e-9 for x, y in zip(a[2], gaps)):
                hits.append((a, b))
    la, lb = (Counter(h[k][1] for h in hits) for k in (0, 1))
    return sorted((a, b) for a, b in hits if la[a[1]] == lb[b[1]] == 1)


def pulse(call):
    values = [float(call[3][f"IPI{k}"] or 0) for k in range(1, 4)]
    if all(1 <= p <= 7 for p in values) and max(values) - min(values) <= .30 + 1e-9:
        return median(values)


def compare(tags, tol=.002, decoy=False, details=False, forecasts=None):
    counts = Counter()
    results = []
    for date in DATES:
        for a, b in combinations(date, 2):
            matches = links(tags[a], tags[b], tol, decoy)
            counts["links"] += len(matches)
            for (u, v), (w, z) in pairwise(matches):
                dt, ds = w[0] - u[0], z[0] - v[0]
                if not (0 < dt <= 15 and 0 < ds <= 15 and abs(dt - ds) <= .020 + 1e-9):
                    continue
                if u[3]["REC"] != w[3]["REC"] or v[3]["REC"] != z[3]["REC"]:
                    continue
                counts["pairs"] += 1
                if not any(x[1] not in (u[1], w[1]) and abs(x[0] - u[0]) <= 120
                           and abs((y[0] - x[0]) - (v[0] - u[0])) <= .1 + 1e-9
                           for x, y in matches):
                    continue
                counts["anchored"] += 1
                p, q, r, s = map(pulse, [u, w, v, z])
                if None in (p, q, r, s):
                    continue
                counts["valid"] += 1
                x, y = round(q - p, 7), round(s - r, 7)
                lo, hi = sorted([abs(x), abs(y)])
                counts["agree"] += (lo >= .20) == (hi >= .20)
                counts["buffered_disagreement"] += lo <= .15 and hi >= .25
                counts["same_sign"] += x * y > 0
                counts["zero"] += x * y == 0
                counts["identical_medians"] += p == r and q == s
                counts["dual_focal"] += any(l[3]["Whale"] == m[3]["Whale"] == "1"
                                             for l, m in ((u, v), (w, z)))
                roles = "/".join(c[3]["Whale"] for c in (u, w, v, z))
                results.append((a, b, u[1], w[1], v[1], z[1], roles, x, y, round(hi - lo, 7)))
    print(f"{tol*1000:g} ms, reversed={decoy}", dict(counts))
    if results:
        report("All", results)
        report("Four non-focal marks", [r for r in results if "1" not in r[6].split("/")])
        if forecasts:
            with forecasts.open() as stream:
                start = dropwhile(lambda line: not line.startswith("tag,prev,row,"), stream)
                pairs = {(int(v["prev"]), int(v["row"])) for v in csv.DictReader(start)
                         if v["row"] and v["row"].isdigit()}
                if not pairs:
                    raise ValueError("Expected the development --details output")
            report("Scored on first tag", [r for r in results if r[2:4] in pairs])
        for tag in sorted(set(r[0][:3] for r in results)):
            report(tag, [r for r in results if r[0].startswith(tag)])
    if details:
        print("tag1,tag2,prev1,row1,prev2,row2,roles,delta1_ms,delta2_ms,absolute_discrepancy_ms")
        for row in sorted(results, key=lambda r: -r[-1]):
            print(*row, sep=",")


def report(label, rows):
    flags = Counter((abs(r[-3]) >= .20, abs(r[-2]) >= .20) for r in rows)
    counts = [flags[i, j] for i, j in product([False, True], repeat=2)]
    wide = sum(min(abs(r[-3]), abs(r[-2])) <= .15 and
               max(abs(r[-3]), abs(r[-2])) >= .25 for r in rows)
    print(label, "n", len(rows), "neither, second only, first only, both:", *counts, "buffered:", wide)


def example(tags):
    # Selected after matching. Check a scored pair even using all five clicks.
    rows = {c[1]: c for tag in ("119a", "119b") for c in tags[tag]}
    u, w, v, z = (rows[i] for i in (3554, 3555, 3648, 3649))
    print(f"Start separations (s): {w[0]-u[0]:.4f} {z[0]-v[0]:.4f}")
    for a, b in ((u, v), (w, z)):
        gaps = list(zip(a[2], b[2]))
        ratios = [j/i for i, j in gaps]
        print(a[1], b[1], f"max gap difference (ms)={1000*max(abs(i-j) for i,j in gaps):.4f}",
              f"gap ratios={min(ratios):.6f} to {max(ratios):.6f}",
              f"pulse ratio={pulse(b)/pulse(a):.6f}")
    for a, b in ((u, w), (v, z)):
        def five(c):
            return median(float(c[3][f"IPI{k}"]) for k in range(1, 6))
        print(a[1], b[1], f"change in ms, three={pulse(b)-pulse(a):.7f} five={five(b)-five(a):.7f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--forecasts", type=Path, help="development --details output")
    args = parser.parse_args()
    data = load(args.root)
    compare(data, details=True, forecasts=args.forecasts)
    compare(data, tol=.001, forecasts=args.forecasts)
    compare(data, decoy=True)
    example(data)
