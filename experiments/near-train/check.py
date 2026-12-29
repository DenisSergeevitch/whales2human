"""Cross-check from the verified mark stream with the original greedy list and separate joins."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def distance(x, y):
    return abs((round(x * 100) - round(y * 100) + 18000) % 36000 - 18000) / 100


def centers(z):
    import slow

    if len(z) < 40:
        return []
    return [int(b) for b, _ in slow.listeners(z[:, 0], z[:, 1], [])]


def recount(year, files, durations, expected):
    import slow

    totals = Counter()
    for (season, host), tests in expected.items():
        if season != year:
            continue
        assert len(tests) == 16 and {int(r["delta"]) for r in tests} == {-45, -21, -13, -8, 8, 13, 21, 45}
        z = files[host]
        b, start = int(tests[0]["b"]), float(tests[0]["start"])
        assert b in centers(z)
        donor = files[tests[0]["donor"]]
        donor = donor[donor[:, 0] < 120]
        c, = centers(donor)
        donor = donor[[distance(x, c) < 6 for x in donor[:, 1]]]
        assert len(donor) >= 60
        for test in tests:
            delta, db = int(test["delta"]), int(test["shift"])
            addition = [(t + (start - 30), ((round(x*10) + 10*(b+delta-c) + 1800) % 3600 - 1800)/10,
                         round(s+db, 1), low)
                        for t, x, s, low in donor
                        if round(s+db, 1) > 11.8 and t + (start - 30) < durations[host]]
            assert len(addition) == int(test["added"])
            m = np.array(sorted(z.tolist() + addition, key=lambda row: row[0]))
            listed = centers(m)
            near = [x for x in listed if distance(x, b) < 6]
            paired = any(x != y and distance(y, b+delta) < 6 for x in near for y in listed)
            hit = any(abs(row[0]-start) <= 1 and distance(row[5], x) < 6
                      for row in slow.bouts(*m.T) for x in near)
            assert (int(hit), int(paired)) == (int(test["credit"]), int(test["pair"])), test
            totals["placements"] += 1
            if db == 0 and abs(delta) >= 13:
                totals["middle" if abs(delta) == 45 else "near"] += hit
    return totals


def ordered(name, seconds, z, cases, counts):
    import slow

    for cut in range(120, seconds-119, 120):
        pre = z[(z[:, 0] >= cut-120) & (z[:, 0] < cut)]
        first = centers(pre[pre[:, 0] < cut-60])
        last = pre[pre[:, 0] >= cut-60]
        second = centers(last)
        active = [b for b in first if any(distance(c, b) < 6 for c in second)
                  and any(distance(x, b) < 6 for x in last[last[:, 0] >= cut-2.5, 1])]
        if not active:
            continue
        future = z[(z[:, 0] >= cut) & (z[:, 0] < cut+120)]
        rows = [v[5] for v in slow.bouts(*future.T) if v[0] >= cut+3]
        predictions = []
        for b in active:
            new = [a for a in second if distance(a, b) < 90 and min(distance(a, p) for p in first) >= 13]
            hit = int(any(distance(x, b) < 6 for x in rows))
            if not new:
                counts["no_A"] += 1
                counts["no_A_hits"] += hit
                continue
            a = min(new, key=lambda x: (distance(x, b), x))
            count = sum(distance(x, b) < 6 for x in last[:, 1])
            pred = b, a, len(second), count, int(distance(a, b) < 30)
            predictions.append(pred)
            cases.append((name, cut, *pred, hit))
        if predictions:
            counts["windows"] += 1
            counts["with_row"] += bool(rows)
            # Replace the future and compare the actual case generator's eligibility.
            for altered in (pre, np.vstack([pre, [cut, active[0], 24, .9]])):
                got = list(score.forecast(name, cut+120, altered, Counter()))
                assert sorted(r[2:-1] for r in got if r[1] == cut) == sorted(predictions)


def sensitivity(tests):
    import company

    bins = Counter()
    for year in score.YEARS:
        for record in company.rows("slow-audience", year + "-around"):
            bearings = list(map(float, record["bearings"].split()))
            for i, x in enumerate(bearings):
                for y in bearings[:i]:
                    d = distance(x, y)
                    bins[13 if d < 20 else 21 if d < 30 else 45 if d < 90 else 90] += 1
    print("Pairs", sorted(bins.items()))
    weight = bins[13] / (bins[13] + bins[21])
    for paired in (False, True):
        group = defaultdict(list)
        for group_rows in tests.values():
            for r in group_rows:
                if int(r["shift"]) == 0 and (not paired or int(r["pair"])):
                    group[abs(int(r["delta"]))].append(int(r["credit"]))
        a, b, c, control = (np.mean(group[d]) for d in (8, 13, 21, 45))
        mix = weight*b + (1-weight)*c
        required = (mix - .55/.87 * control) / (weight * (b-a))
        print("Separated only" if paired else "All", "mix", mix/control, "required", required)


if __name__ == "__main__":
    data, out = map(Path, sys.argv[1:])
    score.verify(data)
    tests, counts, cases = defaultdict(list), Counter(), []
    with (out / "placements.csv").open() as f:
        for entry in csv.DictReader(f):
            tests[entry["year"], entry["host"]].append(entry)
    for year in score.YEARS:
        files, durations = {}, {}
        wanted = {r[k] for (y, _), v in tests.items() if y == year for r in v for k in ("host", "donor")}
        for name, seconds, starts, z in score.inputs(data, year):
            if name in wanted:
                files[name], durations[name] = z, seconds
            ordered(name, seconds, z, cases, counts)
        print(year, recount(year, files, durations, tests), flush=True)
    with (out / "cases.csv").open() as f:
        table = csv.reader(f)
        next(table)
        assert sorted(cases) == sorted((r[0], *map(int, r[1:])) for r in table)
    cells = defaultdict(Counter)
    for n, cut, b, a, size, own, near, hit in cases:
        cells[n[:8], size, own >= 60][near] += 1
    matched = sum((v for v in cells.values() if len(v) == 2), Counter())
    print("Agreement", len(cases), "cases", sum(r[-1] for r in cases), "hits, matched", matched)
    print("Window checks", counts)
    sensitivity(tests)
