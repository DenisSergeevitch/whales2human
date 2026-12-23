"""Compare date-matched donor pairs while withholding each target ID."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

TYPES = ("1+1+3", "5R1")


class Call(NamedTuple):
    line: int
    day: object
    clan: str
    unit: str
    who: str
    label: str
    gaps: tuple


def load(folder):
    file = folder / "S01" / "DominicaCodas.csv"
    if hashlib.sha256(file.read_bytes()).hexdigest() != (
            "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
        raise ValueError("Check S01 version")
    counts, units, first, calls = Counter(), defaultdict(set), {}, []
    with file.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            day = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
            counts["raw"] += 1
            if not 2005 <= day.year <= 2012:
                counts["other years"] += 1
                continue
            who = r["IDN"]
            if len(who) != 4 or not who.isdigit() or not int(who):
                counts["anonymous" if who == "0" else "ambiguous"] += 1
                continue
            units[who].add((r["Unit"], r["Clan"]))
            first[who] = min(day, first.get(who, day))
            if int(r["nClicks"]) != 5:
                counts["other length"] += 1
                continue
            gaps = tuple(F(r[f"ICI{j}"])*1000 for j in range(1, 5))
            if min(gaps) <= 0:
                counts["invalid"] += 1
                continue
            calls.append(Call(line, day, r["Clan"], r["Unit"], who, r["CodaType"], gaps))
    disputed, seen, keep = set(), set(), []
    for x, y in combinations(calls, 2):
        if x.day == y.day and x.who != y.who and all(
                abs(a-b) <= 2 for a, b in zip(x.gaps, y.gaps)):
            disputed.update((x.line, y.line))
    for x in calls:
        key = x.day, x.who, x.gaps
        if len(units[x.who]) != 1:
            counts["unclear unit"] += 1
        elif x.line in disputed:
            counts["disputed"] += 1
        elif key in seen:
            counts["copy"] += 1
        else:
            keep.append(x)
            seen.add(key)
    print("filters", dict(counts), "disputed lines", sorted(disputed))
    print("pool", len(keep), "IDs", len({x.who for x in keep}),
          "dates", len({x.day for x in keep}), "types", dict(Counter(x.label for x in keep)))
    return keep, first, calls


def donors(history, day, who, unit, clan, label):
    same, other = [], []
    for d, i, u, c, t in history:
        if d < day and i != who and c == clan and t == label:
            (same if unit == u else other).append((d, i, u, c, t))

    def rank(pair):
        (a, i, *_), (b, j, *_) = pair
        return max(day-a, day-b), abs(a-b), i, j, a, b

    choices = [(x, y) for x, y in product(same, other) if abs((x[0]-y[0]).days) <= 30]
    if not choices:
        return None
    x, y = min(choices, key=rank)
    k = min(len(history[x]), len(history[y]))
    return history[x][:k], history[y][:k]


def panels(calls, queries):
    history, results = defaultdict(list), defaultdict(list)
    for x in calls:
        history[x.day, x.who, x.unit, x.clan, x.label].append(x)
    for q in queries:
        a, b, c = q.gaps[:3]
        forecasts = {}
        for t in TYPES:
            pair = donors(history, q.day, q.who, q.unit, q.clan, t)
            if pair:
                predictions = [c*median(x.gaps[3]/x.gaps[2] for x in group) for group in pair]
                forecasts[t] = pair, [*predictions, c]
        route = TYPES[0] if 2*min(a, b) >= 3*c else TYPES[1]
        for name, label in (("blind", route), (q.label, q.label)):
            if label in forecasts:
                refs, values = forecasts[label]
                results[name].append((q, refs, tuple(abs(v-q.gaps[3]) for v in values)))
    return results


def avg(data):
    return tuple(map(mean, zip(*data)))


def days(rows):
    ids, by_date = defaultdict(list), defaultdict(list)
    for q, _, errors in rows:
        ids[q.day, q.who].append(errors)
    for (d, _), group in ids.items():
        by_date[d].append(avg(group))
    return {d: avg(by_date[d]) for d in sorted(by_date)}


def fmt(v):
    return " ".join(f"{float(x):.6f}" for x in v)


def report(name, rows, first, details):
    dates = days(rows)
    units = Counter(q.unit for q, _, _ in rows)
    print(name, "calls/dates/IDs/ID-days", len(rows), len(dates), len({q.who for q, _, _ in rows}),
          len({(q.day, q.who) for q, _, _ in rows}), "units", dict(units))
    print("same other repeat", fmt(avg(dates.values())))
    print("same wins/ties/losses", *[sum((e[0] > e[1])-(e[0] < e[1]) == j
                                        for _, _, e in rows) for j in (-1, 0, 1)])
    ages = [(q.day-g[0].day).days for q, pair, _ in rows for g in pair]
    print("donor age days", min(ages), max(ages))
    print("donor calls per side", sum(len(p[0]) for _, p, _ in rows),
          "distinct donor rows", len({x.line for _, pair, _ in rows for g in pair for x in g}))
    rng = random.Random(114)
    delta = [float(b-a) for a, b, c in dates.values()]
    n = len(delta)
    draws = sorted(sum(rng.choices(delta, k=n))/n for _ in range(10000))
    print("gain and date limits", fmt((mean(delta), draws[249], draws[9749])))
    largest = max(dates, key=Counter(q.day for q, _, _ in rows).get)
    print("omit date", largest, fmt(avg(v for d, v in dates.items() if d != largest)))
    for u in sorted(units):
        print("omit target unit", u, fmt(avg(days(r for r in rows if r[0].unit != u).values())))
    debut = [r for r in rows if r[0].day == first[r[0].who]]
    print("first date", len(debut), len(days(debut)), fmt(avg(days(debut).values())))
    if name == "blind":
        # Post hoc diagnostics of the prefix route and nonstandard calls.
        print("target vs chosen type", dict(Counter((q.label, p[0][0].label)
                                                   for q, p, _ in rows)))
        standard = [r for r in rows if r[0].label != "5-NOISE"]
        print("without noise label", len(standard), fmt(avg(days(standard).values())))
    if details:
        for d, values in dates.items():
            print("date", name, d, fmt(values))
        for q, pair, errors in rows:
            refs = [",".join(str(x.line) for x in g) for g in pair]
            print("row", name, q.line, q.day, q.unit, q.who, *refs, fmt(errors))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--rows", action="store_true")
    args = p.parse_args()
    calls, first, raw = load(args.folder)
    trials = panels(calls, calls)
    # Post hoc: remove full-row duplicate checks on targets only.
    unfiltered = panels(calls, raw)
    for name in (*TYPES, "blind"):
        report(name, trials[name], first, args.rows)
        rows = unfiltered[name]
        print("unfiltered targets", name, len(rows), fmt(avg(days(rows).values())))


if __name__ == "__main__":
    main()
