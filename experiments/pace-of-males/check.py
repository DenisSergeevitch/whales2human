"""Counts the two tables of ../../theories/current/pace-of-males.md again, without the internet: python3 check.py

From windows.csv, the pace of 114 tags in steps of five minutes, and visits.csv, whales on the sea floor whose length was read from the pulses of their clicks"""

import collections
import csv
import datetime as dt
import itertools
import pathlib
import random
import statistics

HERE = pathlib.Path(__file__).resolve().parent
LIMITS = {  # the column, up to where it is a social group, from where an adult male
    "Posdaljian 2024 and Westell 2024: up to 0.6 s, from 0.8 s": ("pace_s", .6, .8),
    "Solsona-Berga 2022: below 0.6 s, from 0.8 s": ("pace_s", .5, .8),
    "As our plan had them: bands of 0.3 to 0.4 s and so on, up to 0.6 s, from 0.8 s": ("pace_s_planned_bands", .55, .85),
}
GROUPS = "male, Kaikoura", "male, Norway", "male, Georges Bank", "male, Norway, more", "female", "small", "unknown, Mediterranean"
rng = random.Random(1)


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def longest(paces, inside):
    """The longest row of windows of one class. A window with too few clicks breaks it"""
    best = now = 0
    for p in paces:
        now = now + 1 if p != "-" and inside(float(p)) else 0
        best = max(best, now)
    return best


tags = table("windows.csv")
print(f"{len(tags)} tags")
for name, (column, fast, slow) in LIMITS.items():
    print(name)
    rows = {r["tag"]: (longest(r[column].split(), lambda p: p < fast + .01), longest(r[column].split(), lambda p: p > slow - .01)) for r in tags}
    for group in (*GROUPS, "the 17 males"):
        k = [rows[r["tag"]] for r in tags if r["group"] == group or group == "the 17 males" and r["group"] in GROUPS[:3]]
        print(f"   {group}, {len(k)} tags. " + ". ".join(f"{n} windows in a row: {sum(a >= n for a, _ in k)} have such a fast run, {sum(b >= n for _, b in k)} a slow one, {sum(a >= n and b >= n for a, b in k)} both" for n in (5, 2)))
print("Windows of the first limits, mean of the tags: share at 0.6 s or less, at 0.8 s or more")
for group in GROUPS:
    v = [[float(p) for p in r["pace_s"].split() if p != "-"] for r in tags if r["group"] == group]
    print(f"   {group}: {statistics.mean(sum(p < .61 for p in q) / len(q) for q in v):.0%}, {statistics.mean(sum(p > .79 for p in q) / len(q) for q in v):.0%}")
column, fast, slow = LIMITS["As our plan had them: bands of 0.3 to 0.4 s and so on, up to 0.6 s, from 0.8 s"]
print("The planned vote: of the windows of a tag that lie in runs of five or more of one class, the share in fast and in slow runs, mean of the tags")
for name, k in (("the 17 males", GROUPS[:3]), ("females", ("female",))):
    shares, heap = [], collections.Counter()
    for r in tags:
        if r["group"] in k:
            kinds, runs = ["-" if p == "-" else "fast" if float(p) < fast + .01 else "slow" if float(p) > slow - .01 else "middle" for p in r[column].split()], collections.Counter()
            for kind, run in itertools.groupby(kinds):
                n = len(list(run))
                runs[kind] += n if n >= 5 and kind != "-" else 0
            heap += runs
            if total := sum(runs.values()):
                shares.append((runs["fast"] / total, runs["slow"] / total))
    print(f"   {name}, {len(shares)} with such windows: {statistics.mean(a for a, _ in shares):.0%} fast, {statistics.mean(b for _, b in shares):.0%} slow. All windows in one heap: {heap['fast'] / sum(heap.values()):.0%}, {heap['slow'] / sum(heap.values()):.0%}")

visits = table("visits.csv")
print(f"\nOn the sea floor, {len(visits)} visits of whales. Length by the pulses in m, middle and 95% from draws of whole weeks. Shares under 11 m, of 12.5 m or longer, with a click every 0.6 s or faster. The pace of those of 12.5 m or longer")
places = collections.defaultdict(list)
for r in visits:
    places[float(r["latitude"]), r["place"], r["depth_m"]].append((float(r["length_m"]), float(r["pace_s"]), dt.datetime.fromisoformat(r["begins"].replace("Z", "+00:00")), r["class_by_pace"] == "social group"))
together = collections.defaultdict(list)
for (lat, place, depth), v in places.items():
    together[place] += [(*x, lat, depth) for x in v]  # length, pace, when, fast or not (told before rounding), latitude, depth


def middle(v, value):
    """The median, and 95% from draws of whole weeks if there are eight or more"""
    weeks = collections.defaultdict(list)
    for x in v:
        weeks[int(x[2].timestamp() // 604800)].append(value(x))
    weeks = list(weeks.values())
    said = f"{statistics.median(map(value, v)):.{1 if value(v[0]) > 3 else 2}f}"
    if len(weeks) < 8:
        return said
    drawn = sorted(statistics.median([x for w in rng.choices(weeks, k=len(weeks)) for x in w]) for _ in range(2000))
    return f"{said} ({drawn[49]:.{1 if value(v[0]) > 3 else 2}f} to {drawn[1949]:.{1 if value(v[0]) > 3 else 2}f})"


for place, v in sorted(together.items(), key=lambda x: min(q[4] for q in x[1] if q[4] == q[4])):  # from south to north, one recorder has no latitude in the table
    big = [x for x in v if x[0] >= 12.5]
    deep = sorted({int(x[5]) for x in v})
    print(f"   {place}, {deep[0]}{f' to {deep[-1]}' if len(deep) > 1 else ''} m deep: {len(v)} visits, {len({x[2].date() for x in v})} days. {middle(v, lambda x: x[0])} m. {sum(x[0] < 11 for x in v) / len(v):.0%}, {len(big) / len(v):.0%}, {sum(x[3] for x in v) / len(v):.0%}. "
          + (f"{middle(big, lambda x: x[1])} s, {len(big)} visits" if len(big) > 4 else "too few large ones"))
for name, inside in (("at the entrance of the Gulf of Maine", lambda p: p.startswith("Entrance")), ("at Virginia Canyons", lambda p: p.startswith("Virginia")), ("at the five places south of it", lambda p: not any(q in p for q in ("Gulf", "Virginia", "Jordan", "Wilkinson", "Charleston")))):
    k = [x for p, v in together.items() if inside(p) for x in v if x[3]]
    print(f"   Of {len(k)} visits with a click every 0.6 s or faster {name}: {sum(x[0] >= 12 for x in k)} of whales of 12 m or longer, {sum(x[0] >= 13 for x in k)} of 13 m or longer")
