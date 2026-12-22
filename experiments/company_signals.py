"""T-1115. Ten linked social-context studies. See company-signals-plan.md."""
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean, median

import openpyxl

FILES = {
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "Unit_presence_absence.csv": "e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664",
    "rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}
EC1 = set("ADFJNRSTUV")
DAY = timedelta(days=1)
MARKER = "1+1+3"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def shape(gaps):
    if all(x and math.isfinite(x) and x > 0 for x in gaps):
        return tuple(x / sum(gaps) for x in gaps)


def dispersion(points, minimum):
    if len(points) >= minimum:
        return mean(math.dist(a, b) for a, b in itertools.combinations(points, 2))


def diversity(labels):
    n = len(labels)
    if n >= 5:
        return 1 - sum(k*(k-1) for k in Counter(labels).values()) / (n*(n-1))


def centre(points):
    return tuple(map(mean, zip(*points)))


def describe(calls):
    five, duration, fixed, shapes, types, ids = [], [], [], [], [], []
    personal = defaultdict(list)
    for r in calls:
        label, code = r["CodaType"].strip(), r["IDN"].strip()
        named = code.isdecimal() and int(code) > 0
        if named:
            ids.append(code)
        if label and "NOISE" not in label.upper():
            types.append(label)
        if int(r["nClicks"]) == 5:
            point = shape([float(r[f"ICI{i}"]) for i in range(1, 5)])
            five.append(label == MARKER)
            if named:
                personal[code].append(label == MARKER)
            if point:
                shapes.append(point)
            if label == MARKER:
                if float(r["Duration"]) > 0:
                    duration.append(float(r["Duration"]))
                if point:
                    fixed.append(point)
    return {
        1: mean(five) if len(five) >= 5 else None,
        2: mean(int(r["nClicks"]) >= 6 for r in calls),
        3: -median(duration) if len(duration) >= 3 else None,
        4: -dispersion(fixed, 3) if len(fixed) >= 3 else None,
        5: diversity(types), 6: diversity(ids),
        7: {i: mean(x) for i, x in personal.items() if len(x) >= 2},
        8: centre(shapes) if len(shapes) >= 5 else None,
        9: mean(r["CodaType"] == MARKER for r in calls),
        "n": len(calls),
    }


def load(root):
    for name, digest in FILES.items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input version: {name}")
    log, calls = {}, defaultdict(list)
    for r in rows(root/"Unit_presence_absence.csv"):
        d = date.fromisoformat(r["Date"])
        assert d not in log
        flags = {u for u, x in r.items() if u not in ("", "Date") and x == "1"}
        if flags and not flags & {"Male", "UNK"}:
            log[d] = set() if flags == {"NoUnit"} else flags
    for r in rows(root/"DominicaCodas.csv"):
        d = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        calls[d, r["Unit"]].append(r)
    data, tally = {}, Counter()
    for (d, u), group in sorted(calls.items()):
        if u not in EC1:
            reason = "outside EC1"
        elif len(group) < 5:
            reason = "under five rows"
        elif u not in log.get(d, ()) or "NoUnit" in log[d]:
            reason = "missing or ambiguous"
        else:
            reason = "eligible"
            data[d, u] = describe(group)
        tally[reason] += len(group)
    print("S01 rows", dict(tally), "dates", len({d for d, _ in data}), "unit-days", len(data))
    return data, log


def survey(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    by_date, labels = defaultdict(list), defaultdict(set)
    for r in book["FULL"].iter_rows(min_row=2, max_col=18, values_only=True):
        if r[6] not in (2018, 2019, 2020):
            continue
        d = date(*r[6:9])
        labels[d].add(str(r[5]))
        if r[12] == 5 and (v := shape(r[14:18])):
            by_date[d].append(v)
    book.close()
    data, groups = {}, {}
    for d, names in labels.items():
        if len(names) != 1 or names & {"UNK", "F-U"} or len(by_date[d]) < 5:
            continue
        groups[d] = set(next(iter(names)).split("-"))
        value = dispersion(by_date[d], 5)
        for u in groups[d]:
            data[d, u] = {10: value, "n": len(by_date[d])}
    print("S28V dates", len(labels), "eligible", len(groups))
    return data, groups


def matched(test, data, log, same_year=False):
    refs = defaultdict(list)
    for (d, u), x in data.items():
        if test == 8 and len(log[d]) == 1 and x[8] is not None:
            refs[u].append(x[8])
    norms = {u: centre(v) for u, v in refs.items()}
    candidates = []
    for (d, u), x in data.items():
        if len(log[d]) < 2 or x[test] is None:
            continue
        for (s, v), y in data.items():
            if u != v or len(log[s]) != 1 or y[test] is None:
                continue
            if same_year and s.year != d.year:
                continue
            if test == 7:
                shared = sorted(x[7].keys() & y[7].keys())
                if not shared:
                    continue
                left = mean(x[7][k] for k in shared)
                right = mean(y[7][k] for k in shared)
                effect = mean(x[7][k] - y[7][k] for k in shared)
            elif test == 8:
                if len(log[d]) != 2:
                    continue
                partner = next(iter(log[d] - {u}))
                rivals = sorted(norms.keys() - {u, partner})
                if partner not in norms or len(rivals) < 2:
                    continue

                def closer(k):
                    return math.dist(y[8], norms[k]) - math.dist(x[8], norms[k])
                left, right = closer(partner), mean(map(closer, rivals))
                effect = left - right
            else:
                left, right = x[test], y[test]
                effect = left - right
                if test in (3, 4):  # present duration and spread in their natural units
                    left, right = -left, -right
            candidates.append((abs((d-s).days), d, s, u, effect, x["n"] + y["n"], left, right))
    used, pairs = set(), []
    for _, d, s, u, effect, n, left, right in sorted(candidates):
        if d in used or s in used:
            continue
        used.update((d, s))
        pairs.append((u, d, s, effect, n, left, right))
    return pairs


def forecast(d, u, data, log):
    b = next(iter(log[d] - {u}))
    history = [b in log[t+DAY] for t in log if t < d and b in log[t] and t+DAY in log]
    baseline = (sum(history) + 1) / (len(history) + 2)
    previous = [x[9] for (t, v), x in data.items() if v == u and t < d]
    lift = data[d, u][9] - mean(previous)
    adjusted = 1 / (1 + (1-baseline)/baseline * math.exp(-lift))
    return b, baseline, adjusted


def retention(data, log):
    scores, used, skips = [], set(), Counter()
    for (d, u), x in sorted(data.items()):
        if len(log[d]) != 2 or not log[d] <= EC1:
            skips["not two EC1"] += 1
            continue
        if not any(t < d and v == u for t, v in data):
            skips["no earlier focal date"] += 1
            continue
        if d in used:
            skips["another focal selected"] += 1
            continue
        used.add(d)
        decision = forecast(d, u, data, log)
        assert decision == forecast(d, u, {k: v for k, v in data.items() if k[0] <= d},
                                    {k: v for k, v in log.items() if k <= d})
        b, p, q = decision
        if d+DAY not in log:
            skips["no clear tomorrow"] += 1
            print("abstain", d, u, b)
            continue
        outcome = int(b in log[d+DAY])
        print("forecast", d, u, b, f"{p:.6f}", f"{q:.6f}", outcome)
        old, new = (p-outcome)**2, (q-outcome)**2
        scores.append((u, d, d+DAY, old - new, x["n"], old, new))
    print("forecast exclusions", dict(skips))
    return scores


def effects(cases, col=3):
    by_unit = defaultdict(list)
    for case in cases:
        by_unit[case[0]].append(case[col])
    return [mean(x) for x in by_unit.values()]


def average(cases):
    return mean(effects(cases)) if cases else math.nan


def report(test, cases, annual):
    for u, d, s, diff, n, left, right in cases:
        print(f"case {test} {u} {d} {s} {diff:.9f} {n}")
        print(f"components {test} {u} {d} {left:.8f} {right:.8f}")
    if not cases:
        print("study", test, "no eligible cases")
        return
    xs = effects(cases)
    print(f"means {test} {mean(effects(cases, 5)):.7f} {mean(effects(cases, 6)):.7f}")
    flips = itertools.product((-1, 1), repeat=len(xs))
    tail = sum(sum(a*b for a, b in zip(xs, sign)) >= sum(xs)-1e-12 for sign in flips)
    p = tail / 2**len(xs)
    drops = [mean(xs[:i]+xs[i+1:]) for i in range(len(xs))] if len(xs) > 1 else [math.nan]
    biggest = max(cases, key=lambda x: x[4])
    trimmed = average([r for r in cases if r != biggest])
    lead = (len(xs) >= 5 and min(drops) > 0 and trimmed > 0 and p <= .005
            and (test == 9 or average(annual) > 0))
    verdict = "lead" if lead else ("opposite" if mean(xs) < 0 else "inconclusive")
    print(f"study {test} n={len(cases)} units={len(xs)} positive={sum(x > 0 for x in xs)} "
          f"effect={mean(xs):.7f} tail={tail}/{2**len(xs)} "
          f"drop={min(drops):.6f},{max(drops):.6f} trimmed={trimmed:.6f} "
          f"year={len(annual)},{average(annual):.6f} {verdict}")


def main(root):
    data, log = load(root)
    for k in range(1, 9):
        report(k, matched(k, data, log), matched(k, data, log, True))
    report(9, retention(data, log), [])
    later, groups = survey(root/"rsos211737_si_002.xlsx")
    assert not {d for d, _ in data} & groups.keys()
    report(10, matched(10, later, groups), matched(10, later, groups, True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
