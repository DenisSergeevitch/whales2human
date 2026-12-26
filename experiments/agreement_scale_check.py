"""Separate recount for agreement_scale.py. Shares no code with it: plain loops,
standard library only.

python3 -I experiments/agreement_scale_check.py DIALOGUES
"""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict

WANT = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"]         # dialogues
if len(sys.argv) != len(WANT) + 1:
    sys.exit("expected files: DIALOGUES")
for name, want in zip(sys.argv[1:], WANT):
    with open(name, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            sys.exit(f"refused: {name} is not the pinned input")

calls = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    n = int(r["nClicks"])
    if n < 3:
        continue
    g = [float(r["ICI%d" % j]) for j in range(1, n)]
    top, low = max(g), min(g)
    form = "long" if n > 10 else (n,) if top / low < 1.5 else (n, *[x * x > top * low for x in g])
    c = {"ep": r["REC"], "day": r["REC"][2:5], "tag": r["REC"][5], "tape": r["REC"].split("_")[0],
         "who": r["Whale"], "t": float(r["TsTo"]), "g": g, "form": form}
    twin = False
    for o in calls:
        if o["day"] == c["day"] and len(o["g"]) == len(g) and all(abs(a - b) < .002 for a, b in zip(o["g"], g)):
            twin |= o["tag"] != c["tag"] or (o["ep"] == c["ep"] and abs(o["t"] - c["t"]) < .5)
    if not twin:
        calls.append(c)

episode, day = defaultdict(list), defaultdict(lambda: defaultdict(list))
for c in calls:
    episode[c["ep"]].append(c)
    day[c["day"]][c["ep"]].append(c)
mix = {d: Counter(c["form"] for e in day[d].values() for c in e) for d in day}
total = {d: sum(mix[d].values()) for d in day}
mean = lambda v: sum(v) / len(v)

found, switch, curve = defaultdict(list), defaultdict(list), defaultdict(lambda: defaultdict(list))
one_clock = defaultdict(list)            # post hoc: the day comparison only inside one file
for c in calls:
    others = [o for o in episode[c["ep"]] if o["who"] != c["who"]]
    just = [o for o in others if 0 < c["t"] - o["t"] <= 5]
    away = [o for o in others if abs(c["t"] - o["t"]) > 15]
    rest = []
    for name, e in day[c["day"]].items():
        if name != c["ep"]:
            e = [o for o in e if o["tape"] != c["tape"] or abs(o["t"] - c["t"]) > 300]
            if e:
                rest.append(e)
    for o in others:
        gap = c["t"] - o["t"]
        if gap > 0:
            curve[next(k for k in (5, 15, 30, 60, 120, 1e9) if gap <= k)][c["day"]].append(o["form"] == c["form"])
    if not (just and away and rest):
        continue
    agree = lambda v: mean([o["form"] == c["form"] for o in v])
    # episodes of the day weigh the same per full episode, as their kept calls allow
    w = [(len(e) / len(day[c["day"]][e[0]["ep"]]), agree(e)) for e in rest]
    found[c["day"]].append((agree(just), agree(away), sum(a * b for a, b in w) / sum(a for a, _ in w),
                            mean([mix[d][c["form"]] / total[d] for d in day if d != c["day"]])))
    near_rest = [e for e in rest if e[0]["tape"] == c["tape"]]
    if near_rest:
        w = [(len(e) / len(day[c["day"]][e[0]["ep"]]), agree(e)) for e in near_rest]
        one_clock[c["day"]].append((agree(just), agree(away), sum(a * b for a, b in w) / sum(a for a, _ in w)))
    mine = [o for o in episode[c["ep"]] if o["who"] == c["who"] and o["t"] < c["t"]]
    if mine:
        last, heard = max(mine, key=lambda o: o["t"])["form"], max(just, key=lambda o: o["t"])["form"]
        choice = [o["form"] for o in away if o["form"] != last]
        if heard != last and choice:
            switch[c["day"]].append((heard == c["form"], mean([f == c["form"] for f in choice])))

keep = {d: v for d, v in found.items() if len(v) >= 15}
print(len(calls), "calls,", sum(map(len, found.values())), "with four comparisons,", len(keep), "dates")
table = {d: [mean([x[i] for x in v]) for i in range(4)] for d, v in keep.items()}
names = ("moment", "episode", "day", "other days")
print("dates equal:", ", ".join(f"{n} {mean([v[i] for v in table.values()]):.3f}" for i, n in enumerate(names)))
dev = {"106", "114", "119", "061", "078", "085", "090"}
for label, part in (("seven development dates", [d for d in keep if d in dev]), ("later dates", [d for d in keep if d not in dev])):
    print(f"  {label} ({len(part)} kept):", ", ".join(f"{n} {mean([table[d][i] for d in part]):.3f}" for i, n in enumerate(names)))
step = {d: v[0] - v[1] for d, v in table.items()}
print("  moment over episode without one date:", " to ".join(f"{f(mean([x for e, x in step.items() if e != d]) for d in step):+.3f}" for f in (min, max)))
use = {d: v for d, v in switch.items() if len(v) >= 5}
print("switch, dates equal: heard {:.3f}, elsewhere {:.3f}, {} calls on {} dates".format(
    mean([mean([x[0] for x in v]) for v in use.values()]), mean([mean([x[1] for x in v]) for v in use.values()]), sum(map(len, use.values())), len(use)))

print("POST HOC, calls equal in place of dates")
rng = random.Random(1)


def pooled(data, a, b):
    f = lambda ds: sum(x[a] - x[b] for d in ds for x in data[d]) / sum(len(data[d]) for d in ds)
    ds = sorted(data)
    boot = sorted(f(rng.choices(ds, k=len(ds))) for _ in range(4000))
    drop = [f([e for e in ds if e != d]) for d in ds]
    return f"{f(ds):+.3f} [{boot[100]:+.3f}, {boot[3899]:+.3f}], without one date {min(drop):+.3f} to {max(drop):+.3f}"


print("  moment over episode:", pooled(keep, 0, 1))
print("  episode over day:   ", pooled(keep, 1, 2))
print("  switch to heard:    ", pooled(use, 0, 1))
print("POST HOC, agreement with another caller's earlier call by the time between them, dates with 15 pairs or more equal")
low = 0
for k in sorted(curve):
    v = [mean(x) for x in curve[k].values() if len(x) >= 15]
    print(f"  {low} to {k:.0f} s: {mean(v):.3f}, {len(v)} dates, {sum(map(len, curve[k].values()))} pairs")
    low = int(k) if k < 1e9 else 0
both = [d for d in curve[5] if all(len(curve[k][d]) >= 15 for k in (5, 15, 30, 60))]
print(f"  the same {len(both)} dates up to 60 s:", ", ".join(f"{k:.0f} s {mean([mean(curve[k][d]) for d in both]):.3f}" for k in (5, 15, 30, 60)))
kept = {d: v for d, v in one_clock.items() if len(v) >= 15}
print("POST HOC, day comparison only inside one file:", ", ".join(
    f"{n} {mean([mean([x[i] for x in v]) for v in kept.values()]):.3f}" for i, n in enumerate(names[:3])),
    f"on {len(kept)} dates, {sum(map(len, kept.values()))} calls")
