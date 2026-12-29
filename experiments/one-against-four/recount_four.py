#!/usr/bin/env python3
"""A second program for the count of plan.md, written from the plan and not from count_four.py. No numpy, plain loops, exact sums. It gives the numbers without their ranges, and the ranges by a jackknife over days as a rough check.

    python3 recount_four.py FOLDER
"""
import csv, math, os, random, statistics, sys

folder = sys.argv[1]
def read(name):
    with open(os.path.join(folder, name + ".csv")) as f: return list(csv.DictReader(f))
key = lambda r: r["recorder"] + "_" + r["stamp"]
date = lambda r: r["recorder"] + "_" + r["stamp"][:8]
DEEP = ("BLE", "SAV", "WIL")
recordings = {key(r): r for r in read("recordings") if r["error"] == ""}
clean = [k for k, r in recordings.items() if int(r["lines_twice"]) >= 5 and 5 * int(r["turned_twice"]) <= int(r["lines_twice"])]


def report(name, parts):
    """parts: day -> [hits, cases]"""
    hits, cases = sum(v[0] for v in parts.values()), sum(v[1] for v in parts.values())
    if not cases: print(name, "nothing"); return
    p = hits / cases; n = len(parts); left = [(hits - a) / (cases - b) for a, b in parts.values() if cases > b]; m = sum(left) / len(left); e = math.sqrt((n - 1) / n * sum((q - m) ** 2 for q in left)) if n > 1 else float("nan")
    print(f"{name}: {hits:.0f} of {cases:.0f} = {100 * p:.1f} of 100, plus or minus {196 * e:.1f}")


def add(parts, day, hit, case): v = parts.setdefault(day, [0, 0]); v[0] += hit; v[1] += case


print(len(recordings), "recordings,", len(clean), "clean")
# 1: false lines, each half vouched for by the other
count = {k: {0: [0, 0], 1: [0, 0]} for k in recordings}
for i, name in enumerate(("lines", "back")):
    for r in read(name):
        if r["look"] == "2": count[key(r)][0 if float(r["mid"]) < float(recordings[key(r)]["seconds"]) / 2 else 1][i] += 1
P = {}
for k, h in count.items():
    for i in (0, 1):
        other = h[1 - i]
        if other[0] >= 3 and other[1] * 5 <= other[0]: add(P, date(recordings[k]), h[i][1], h[i][0])
report("1 false lines", P)
for column, name in (("answer", "1 lines straight above their click"), ("answer_late", "1 the same 100 ms later")):
    P = {}
    for r in read("lines"):
        if r["look"] == "2" and key(r) in clean and r["recorder"].startswith(DEEP) and r[column] != "-1": add(P, date(r), int(r[column]), 1)
    report(name, P)
P = {}
for r in read("minutes"):
    if float(r["ms"]) >= 26: add(P, date(r), int(r["found_twice"]), 1)
report("1 whale-minutes found", P)
# 2
for new, all_, name in (("lines_new", "lines", "lines gone"), ("lines_late", "lines", "lines gone, 40 ms late"), ("echoes_new", "echoes", "echoes off the list"), ("echoes_faint", "echoes", "echoes off the list, version 2"), ("straight_new", "straight", "straight clicks lost"), ("loud_in_stay", "loud_in", "loud strangers in the echoes stay"), ("faint_in_stay", "faint_in", "faint strangers in the echoes stay")):
    P = {}
    for r in read("cleaned"): add(P, date(r), int(r[new]), int(r[all_]))
    report("2 " + name, P)
# 3
whales = {}
for r in read("minutes"):
    if key(r) in clean and r["recorder"].startswith(DEEP) and r["alone"] and float(r["alone"]) > 0: whales.setdefault((r["recorder"], r["stamp"], r["whale"]), []).append((float(r["alone"]), float(r["range"])))
whales = {k: (statistics.median(a for a, _ in v), statistics.median(b for _, b in v)) for k, v in whales.items()}
def ranks(v): s = sorted(v); return [(s.index(x) + 1 + len(s) - s[::-1].index(x)) / 2 for x in v]
def tie(groups):
    a, b, ab = 0., 0., 0.
    for v in groups:
        n = len(v); x, y = ([q / (n + 1) - .5 for q in ranks([p[i] for p in v])] for i in (0, 1)); a += sum(q * q for q in x); b += sum(q * q for q in y); ab += sum(p * q for p, q in zip(x, y))
    return ab / math.sqrt(a * b), ab
groups = {}
for (r, _, _), v in whales.items(): groups.setdefault(r, []).append(v)
print(f"3 distance: {len(whales)} whales, rank tie {tie(groups.values())[0]:+.3f}, middle of one over four {statistics.median(a / b for a, b in whales.values()):.3f}")
# 4
if os.path.exists(os.path.join(folder, "weather.csv")):
    weather = {r["call"]: float(r["height"]) for r in read("weather")}; tails = {}; days = {}
    for r in read("tails"):
        if key(r) in clean and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25 and float(r["ms"]) >= 80: tails.setdefault(key(r), []).append(math.log(float(r["tail_ms"])) - .51 * math.log(float(r["ms"]) / 200))
    for k, v in tails.items():
        if len(v) >= 5 and k in weather: v = sorted(v); cut = len(v) // 5; v = v[cut:len(v) - cut]; days.setdefault((recordings[k]["recorder"], recordings[k]["stamp"][:8]), []).append((sum(v) / len(v), weather[k]))
    groups = {}
    for (r, _), v in sorted(days.items()): groups.setdefault(r, []).append((sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v)))
    groups = [v for v in groups.values() if len(v) > 1]; R, true = tie(groups); lot = random.Random(7); ranked = [(ranks([a for a, _ in v]), ranks([b for _, b in v])) for v in groups]; hits, runs = 0, 20000
    for _ in range(runs):
        s = 0.
        for x, y in ranked: n = len(x); y = lot.sample(y, n); s += sum((a / (n + 1) - .5) * (b / (n + 1) - .5) for a, b in zip(x, y))
        hits += s >= true - 1e-12
    print(f"4 waves: {sum(map(len, groups))} days, rank tie {R:+.3f}, chance {(hits + 1) / (runs + 1):.4f}")
# all four
for new, all_, name in (("within_1", "straight_after", "same direction within 1 degree"), ("straight_after", "straight", "straight clicks still heard")):
    P = {}
    for r in read("all_four"): add(P, date(r), int(r[new]), int(r[all_]))
    report("all four cleaned: " + name, P)
