"""Reconstruct prior comparisons on T-4386's complete piece lists."""
import csv
import hashlib
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

ROOT = Path("../group-turns")
GRID = range(-2160, -959, 5)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def grouped(name, stem):
    out = defaultdict(list)
    for r in read(ROOT / name / (stem + ".csv")):
        out[r["encounter"]].append(r)
    return out


def reconstruct(name, limited=False):
    curves = grouped(name, "leaving")
    parts = grouped(name, "pieces")
    source = grouped(name, "moments")
    out = {}
    raw = read(ROOT / name / "encounters.csv")
    for record in raw:
        i = record["encounter"]
        holes = {int(h)*5 - 4080 for h in record["holes"].split()}
        starts = [int(r["at"]) for r in curves[i]]
        up = sorted(int(r["at"]) for r in parts[i] if float(r["way"]) <= -0.3
                    and (not limited or float(r["ms"]) <= 120))
        parent = {int(r["moment"]): int(r["leave"]) for r in source[i]}
        data, complete = {}, set()
        for m in [0, *GRID]:
            pos = bisect_right(up, m-30)
            age = m-up[pos-1] if pos else None
            value = sum(m+360 < t <= m+720 for t in starts)
            if m in parent:
                assert value == parent[m]
            data[m] = score.Moment(age, 0, value)
            if not any(m-1830 <= h < m+1140 for h in holes):
                complete.add(m)
        if 0 not in complete:
            continue
        key = record["call"]
        assert key not in out
        out[key] = (record, data, complete, up)
    print(f"\n{name} limited={limited}, retained {len(out)}/{len(raw)}")
    return out


def compare(name, panel):
    if name == "new":
        return
    base = Path("../gulf-mended/after-a-call" if name == "known" else "../deep-callers/mended")
    target = {r["call"] for r in read(base/"after.csv")
              if not r["turned"] and r["moment"] == "0" and r["whole"] == "1"}
    starts = defaultdict(int)
    for r in read(base/"departures.csv"):
        starts[r["call"]] += 360 < float(r["s_after_call"]) <= 720
    ages = {c: None for c in target}
    if name == "known":
        for r in read(base/"arrivals.csv"):
            c = r["call"]
            age = -int(r["s_after_call"])
            if c in ages and age >= 30 and (ages[c] is None or ages[c] > age):
                ages[c] = age
    else:
        for r in read(base/"since.csv"):
            if r["moment"] == "0" and r["s_since_up"]:
                ages[r["call"]] = int(r["s_since_up"])
    common = target.intersection(panel)
    print("compare targets: first only, here only, shared, count changed, age changed:",
          len(target-panel.keys()), len(panel.keys()-target), len(common),
          sum(panel[c][1][0].count != starts[c] for c in common),
          sum(panel[c][1][0].age != ages[c] for c in common))


def days(r):
    t = float(r["clock"])
    return {int((t-4080)//86400), int((t+4320-0.001)//86400)}


def describe(panel, step, tol, binary=False, daily=False):
    groups, excess = [], defaultdict(Fraction)
    for record, data, complete, up in panel.values():
        zero = data[0]
        if zero.age is None:
            continue
        choices = [data[m].count for m in GRID if m % step == 0 and m in complete
                   and score.match(data[m].age, zero.age, tol)]
        if not choices:
            continue
        g = [zero.count, *choices]
        if binary:
            g = [int(x > 0) for x in g]
        groups.append(g)
        key = int(float(record["clock"])//86400) if daily else record["deployment"]
        excess[key] += g[0] - Fraction(sum(g[1:]), len(g)-1)
    if not groups:
        print(step, tol, "abstain")
        return
    obs, _, p = score.exact(groups)
    total = sum(excess.values())
    left = [float(total-x) for x in excess.values()]
    bounds = f"{min(left):+.3f} {max(left):+.3f}" if len(left) > 1 else "unavailable"
    print(f"{step:3} {tol:3} {len(groups):3} {obs:3} {float(obs-total):7.3f} {float(p):10.7f}"
          f" {len(excess):3} {bounds}", "day" if daily else "deployment", "binary" if binary else "count")


def flow(panel):
    stages = ("no age", "no earlier center", "no timing match", "holes", "eligible")
    stats = {k: [] for k in stages}
    for record, data, complete, up in panel.values():
        age = data[0].age
        if age is None:
            k = stages[0]
        elif up[0] > -age-780:
            k = stages[1]
        else:
            same = {m for m in GRID if score.match(data[m].age, age, 180)}
            k = stages[2] if not same else stages[4] if same.intersection(complete) else stages[3]
        stats[k].append((record["encounter"], data[0].count))
    print("stage, encounters, starts, measured but lost positive IDs")
    for k, entries in stats.items():
        lost = [i for i, n in entries if n and k in stages[1:4]]
        print(k, len(entries), sum(n for i, n in entries), ",".join(lost) or "-")


def audit(panel, daily=False):
    flow(panel)
    print("sec tol   N obs altMean       tail   K deletion range")
    describe(panel, 180, 180)
    describe(panel, 5, 180)
    describe(panel, 5, 30)
    describe(panel, 5, 180, binary=True)
    if daily:
        describe(panel, 5, 180, daily=True)


if __name__ == "__main__":
    for pin in ("input.sha256", "group.sha256"):
        for line in Path(pin).read_text().splitlines():
            digest, file = line.split()
            assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == digest, file
    for name, limited in (("known", True), ("known", False), ("pacific", False), ("new", False)):
        panel = reconstruct(name, limited)
        compare(name, panel)
        audit(panel, name == "new")
    prior = set().union(*(days(r) for r in read(ROOT/"known/encounters.csv")))
    opened = {r["call"] for r in read(ROOT/"opened.csv")}
    for label, forbidden in [("date exclusion", set()), ("date and opened exclusions", opened)]:
        subset = {c: record for c, record in panel.items()
                  if c not in forbidden and not (prior & days(record[0]))}
        print(f"\nnew {label}, retained {len(subset)}/{len(panel)}")
        audit(subset, True)
