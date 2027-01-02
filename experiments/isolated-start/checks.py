"""Small independent checks on counting, bounds and the two saved analyses."""
import csv
from datetime import date
from itertools import combinations
from pathlib import Path
import runpy
from statistics import mean

import numpy as np

HERE = Path(__file__).parent
TEST = runpy.run_path(str(HERE/"audit.py"))


def simple_cases():
    gaps = [0.25, 0.5, 1.0, 1.625]
    rng = np.random.default_rng(13101)
    for _ in range(1000):
        t = np.cumsum(rng.choice(gaps, 40))
        expected = []
        start = 0
        for i in range(1, len(t)+1):
            if i == len(t) or not .25 < t[i]-t[i-1] < 1.6:
                if i-start >= 5:
                    expected.append((start, i-1))
                start = i
        assert TEST["runs"](t) == expected
    for mark, low, angle, prior, correct in [
        (30, .56, 3, [], True),
        (29.9, .56, 3, [], False),
        (37.5, .56, 3, [], False),
        (30, .55, 3, [], False),
        (30, .56, 4, [], False),
        (30, .56, 3, [20], False),
        (30, .56, 3, [19], True),
        (30, .56, 3, [10, 11, 12, 13, 14], False),
    ]:
        t = np.array([*prior, mark, 40, 41, 42, 43, 44])
        series = TEST["runs"](t)
        assert TEST["isolated"](-1+len(series), series, t, np.full_like(t,low,dtype=float),
                                np.full_like(t,angle), [], 100) == correct
    print("1000 independent run checks, 8 boundary cases")


def independent():
    directory = Path("experiments")
    days = {}
    for year in (2022, 2023, 2024):
        def rows(sub, which):
            with (directory/sub/f"{year}-{which}.csv").open() as src:
                return list(csv.DictReader(src))
        length = {x["recording"]:int(x["seconds"]) for x in rows("slow-listeners", "recordings")}
        bouts = {}
        for row in rows("slow-listeners", "bouts"):
            name = row["recording"]
            if 30 <= float(row["begin"]) < length[name]-10:
                bouts.setdefault(name, []).append(float(row["bearing"]))

        def dist(a, b):
            d = abs(a-b)%360
            return min(d,360-d)

        for row in rows("slow-audience","around"):
            name = row["recording"]
            angles = list(map(float,row["bearings"].split()))
            assert all(dist(a,b) >= 13 for a,b in combinations(angles,2))
            if not angles or length[name] <= 90:
                continue
            d = date.fromisoformat(name.split(".")[1][:8])
            day = days.setdefault((year,d), {})
            strata = day.setdefault(length[name]>400, {False:[0,0], True:[0,0]})
            for angle in angles:
                nearby = sum(dist(angle,b)<30 for b in angles)>1
                strata[nearby][0] += length[name]-40
                strata[nearby][1] += sum(dist(angle,b)<6 for b in bouts.get(name, []))

    supports = []
    for (year,d), by_duration in days.items():
        values = []
        for cells in by_duration.values():
            (x,a),(y,b) = cells.values()
            if x and y:
                values.append(6000*(b/y-a/x))
        if values:
            supports.append((year,mean(values)))
    for path in ("result.txt","verify.txt"):
        rows = [line.split() for line in (HERE/path).read_text().splitlines()]
        for label, seasons in TEST["SUBSETS"].items():
            name = "original/"+label
            sample = [v for y,v in supports if y in seasons]
            assert any(r[:3]==[name,"series",f"{mean(sample):+.6f}"] for r in rows)
            assert any(r[:3]==[name,"strata","dates"] and int(r[-1])==len(sample) for r in rows)
        for prefix in {r[0] for r in rows if "/" in r[0]}:
            a = {r[1]:float(r[2]) for r in rows if r[0]==prefix and
                 r[1] in ("lower","series","combined","upper","change")}
            for v in ("series", "combined"):
                assert a["lower"] <= a[v] <= a["upper"]
            assert abs(a["combined"]-a["series"]-a["change"]) < 1.6e-6
    print("sector separation, series contrasts and assignment bounds verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    simple_cases()
    independent()
