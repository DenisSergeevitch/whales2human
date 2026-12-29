"""Independent offline count by editing candidate cells and rescoring windows."""
import csv
import gzip
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def blocks(rows, extra):
    return extra.union(*(set(i for i, x in enumerate(row) if x != "0") for row in rows))


def verify():
    rows = ["2"*24, "1"*24]
    edit = lambda row: row[:9]+"0"+row[10:]
    assert blocks(rows, set()) == blocks([edit(rows[0]), rows[1]], set()) == set(range(24))
    assert blocks(list(map(edit, rows)), set()) == set(range(24)) - {9}


def load(year, kind):
    with (ROOT / "slow-listeners" / f"{year}-{kind}.csv").open() as f:
        return list(csv.DictReader(f))


def times(s):
    return list(map(Decimal, s.split()))


def witnesses(year):
    backed, hunts, spans = defaultdict(set), defaultdict(set), {}
    with gzip.open(ROOT / f"slow-click-beat/trains-{year}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            k = r["recording"]
            s = times(r["slow_clicks"])
            h = times(r["hunting_clicks"])
            good = [i in (0, len(s)-1) or
                    abs((x-s[i-1]) - (s[i+1]-x)) > Decimal(".0002")
                    for i, x in enumerate(s)]
            backed[k].update(int(x//5) for i, x in enumerate(s) if good[i] and x % 5)
            hunts[k].update(int(x//5) for x in h if x % 5)
            for i, x in enumerate(s[1:]):
                if good[i] and good[i+1] and 3 <= x-s[i] <= 30:
                    key = (k, r["caller"], r["slow_clicks"], i)
                    spans[key] = spans.get(key, False) or any(s[i] < t < x for t in h)
    print(year, "gaps, crossed", len(spans), sum(spans.values()))
    return backed, hunts


def count(rows, centers):
    return tuple(sum(c not in "01" for row in rows for i in centers
                     for c in row[i+d:i+d+12]) for d in (-12, 0))


def recount(year):
    backed, hunts = witnesses(year)
    lengths = {r["recording"]: int(r["seconds"]) for r in load(year, "recordings")}
    all_rows, b_rows, starts, anchors = (defaultdict(list) for _ in range(4))
    for r in load(year, "listeners"):
        key = r["recording"]
        all_rows[key].append(r["clicks_in_5s"])
        if r["who"] == "listener":
            b_rows[key].append(r["clicks_in_5s"])
    for r in load(year, "bouts"):
        key = r["recording"]
        starts[key].append(float(r["begin"]))
        anchors[key].extend(int(t//5) for t in map(Decimal, (r["begin"], r["end"])) if t % 5)

    n = prior = later = full = a = b = covered = other = 0
    kept = pre = post = 0
    low, high = [], []
    for key, rows in b_rows.items():
        ordered = sorted(starts[key])
        selected = [x for p, x in zip([-1000]+ordered, ordered)
                    if 60 <= x <= lengths[key]-60 and x-p > 90]
        centers = [round(x/5) for x in selected]
        n += len(rows)*len(centers)
        x, y = count(rows, centers)
        prior += x
        later += y
        selected = [t for t in selected if (round(t/5)+12)*5 < lengths[key]]
        centers = [round(x/5) for x in selected]
        full += len(rows)*len(centers)
        x, y = count(rows, centers)
        a += x
        b += y
        common = set(anchors[key]) | backed[key]
        live = blocks(all_rows[key], common | hunts[key])
        windows = [set(range(i-12, i+12)) for i in centers]
        covered += len(rows)*sum(w <= live for w in windows)
        for row in rows:
            rest = all_rows[key].copy()
            rest.remove(row)
            others = blocks(rest, common)
            other += sum(w <= others for w in windows)
            for t in selected:
                before = [j for j in range(len(row)) if 5*(j+1) <= t][-12:]
                if len(before) == 12 and all(any(r[j] != "0" for r in rest) for j in before):
                    after = [j for j in range(len(row)) if 5*j >= t][:11]
                    kept += 1
                    pre += sum(int(row[j], 36) >= 2 for j in before[-11:])
                    post += sum(int(row[j], 36) >= 2 for j in after)

        # Write two detections in each direction and rescore even overlapping windows.
        possible = [0]
        for j in set().union(*windows) - live:
            edits = [row[:j]+"2"+row[j+1:] for row in rows]
            left, right = count(edits, centers)
            possible.append((right-left) - (y-x))
        low.append(min(possible))
        high.append(max(possible))

    print(year, "original", n, prior, later, "interior", full, a, b,
          "witnessed", covered, other, "changes", sum(low), sum(high))
    print(year, "prior only (post hoc)", kept, pre, post)
    return full, a, b, covered, other, low, high


if __name__ == "__main__":
    verify()
    totals = list(zip(recount(2022), recount(2024)))
    n, a, b, witnessed, other, low, high = (x+y for x, y in totals)
    print("pooled", n, a, b, witnessed, other, "numerators", b-a+sum(low), b-a+sum(high))
    # Regression checks added after comparing the two independent calculations.
    assert (n, a, b, witnessed, other) == (1047, 3399, 3274, 197, 106)
    assert (sum(low), sum(high)) == (-744, 631)
    for direction, changes in ((-1, sorted(low)), (1, sorted(high, reverse=True))):
        for margin in (0, 4):
            if margin == 0 and direction*(b-a) >= 0:
                continue
            score = b-a
            for k, change in enumerate([0]+changes):
                score += change
                if direction*100*score >= margin*n*12:
                    print("direction, margin, files", direction, margin, k)
                    assert k == {(-1, 4): 108, (1, 0): 28, (1, 4): 305}[direction, margin]
                    break
            else:
                raise AssertionError((direction, margin))
