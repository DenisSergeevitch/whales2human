"""Separate recount for call_memory.py. Shares no code with it: plain loops,
standard library only. It rebuilds the calls, the targets and the held-out bits,
then compares repeats with and without another voice's call in between.

python3 -I experiments/call_memory_check.py DIALOGUES
"""
import csv
import hashlib
import math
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
for line in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    n = int(line["nClicks"])
    if n < 3:
        continue
    g = [float(line["ICI%d" % j]) for j in range(1, n)]
    if n > 10:
        kind = "long"
    elif max(g) / min(g) < 1.5:
        kind = (n, "even")
    else:
        kind = (n, tuple(x * x > max(g) * min(g) for x in g))
    calls.append({"rec": line["REC"], "day": line["REC"][2:5], "side": line["REC"][5], "who": line["Whale"],
                  "t": float(line["TsTo"]), "g": g, "kind": kind})

kept, twice = [], 0
for c in calls:                       # same gaps on the same day: another tag, or a second credit
    c["copy"] = False
    drop = False
    for o in kept:
        if o["day"] == c["day"] and len(o["g"]) == len(c["g"]) and all(abs(a - b) < .002 for a, b in zip(o["g"], c["g"])):
            if o["rec"] == c["rec"] and abs(o["t"] - c["t"]) < .5:
                drop = True
            elif o["side"] != c["side"]:
                c["copy"] = True
    twice += drop
    if not drop:
        kept.append(c)
many = Counter(c["kind"] for c in kept)
for c in kept:
    c["kind"] = c["kind"] if many[c["kind"]] >= 10 else "rare"
kinds = sorted({str(c["kind"]) for c in kept})
days = sorted({c["day"] for c in kept})

mix = {}
for d in days:
    n = Counter(str(c["kind"]) for c in kept if c["day"] == d)
    mix[d] = {k: (n[k] + .5) / (sum(n.values()) + .5 * len(kinds)) for k in kinds}
general = {d: {k: sum(mix[e][k] for e in days if e != d) / (len(days) - 1) for k in kinds} for d in days}

by_rec = defaultdict(list)
for c in kept:
    by_rec[c["rec"]].append(c)
targets = []                          # (day, chance in the general mix, own past, others' past, call)
for rec in by_rec.values():
    rec.sort(key=lambda c: c["t"])
    for i, c in enumerate(rec):
        if c["copy"] or not any(o["who"] == c["who"] for o in rec[:i]):
            continue
        own, oth = [], []
        for o in reversed(rec[:i]):
            row = (c["t"] - o["t"], len(own), len(oth), o["kind"] == c["kind"])
            (own if o["who"] == c["who"] else oth).append(row)
        targets.append((c["day"], general[c["day"]][str(c["kind"])], own, oth, c))
size = Counter(t[0] for t in targets)
print(len(kept), "calls,", twice, "second credits dropped,", len(targets), "targets,", len(size), "days")

never = math.inf
taus = [never, 5, 10, 20, 40, 80, 160, 320]
settings = {
    "last": [lambda a, k, m: float(k == 0)],
    "none": [lambda a, k, m: 1.],
    "T": [lambda a, k, m, t=t: math.exp(-a / t) for t in taus],
    "K": [lambda a, k, m, t=t: math.exp(-k / t) for t in (never, .5, 1, 2, 4, 8, 16)],
    "TM": [lambda a, k, m, t=t, u=u: math.exp(-a / t - m / u) for t in taus for u in (never, 1, 2, 4, 8, 16, 32)],
}


def bits(weigh, rho=0.):
    """Mean bits by day for each share that never fades and each weight of the general mix."""
    tot = defaultdict(lambda: dict.fromkeys(size, 0.))
    for day, base, own, oth, _ in targets:
        h = s = h1 = s1 = 0.
        for a, k, m, same in own:
            w = weigh(a, k, m)
            s, s1, h, h1 = s + w, s1 + 1, h + w * same, h1 + same
        if rho:
            for a, _, _, same in oth:
                w = rho * weigh(a, 0, 0)
                s, s1, h, h1 = s + w, s1 + rho, h + w * same, h1 + rho * same
        for f in (0, .03, .1, .3):
            hh, ss = f * h1 + (1 - f) * h, f * s1 + (1 - f) * s
            if weigh is settings["last"][0]:
                hh, ss = h, s
            for b in (.05, .1, .2, .4, .8, 1.6, 3.2):
                tot[f, b][day] -= math.log2((b * base + hh) / (b + ss)) / size[day]
    return list(tot.values())


score = {}
for name in ("last", "none", "T", "K", "TM", "TC"):
    if name == "TC":
        table = [r for w in settings["T"] for rho in (0, .03, .1, .3, 1) for r in bits(w, rho)]
    else:
        table = [r for w in settings[name] for r in bits(w)]
    score[name] = {}
    for d in size:                    # settings from the other days
        score[name][d] = min(table, key=lambda r: sum(r[e] for e in size if e != d))[d]
    print(f"  {name:5s}{sum(score[name].values()) / len(size):.3f}")
for label, a, b in (("P1", "none", "T"), ("P2", "last", "T"), ("P3", "T", "TM"), ("P4", "T", "TC")):
    g = [score[a][d] - score[b][d] for d in size]
    print(f"  {label} {sum(g) / len(g):+.4f}, {sum(x > 0 for x in g)}/{len(g)} days")
dev = {"106", "114", "119", "061", "078", "085", "090"}
for label, part in (("seven development days", dev), ("six later days", set(size) - dev)):
    print(f"  {label}: " + ", ".join(f"{p} {sum(score[a][d] - score[b][d] for d in part) / len(part):+.4f}" for p, a, b in
                                      (("P1", "none", "T"), ("P2", "last", "T"), ("P3", "T", "TM"), ("P4", "T", "TC"))))

print("DIRECT: does the caller repeat its last kind?")
cells = defaultdict(lambda: [0, 0, 0, 0])   # repeats and calls without, then with, another call in between
for day, _, own, oth, c in targets:
    a, _, m, same = own[0]
    x = cells[day, c["rec"], c["who"], int(math.log(max(a, .1)) / math.log(1.25))]
    x[2 * (m > 0)] += same
    x[2 * (m > 0) + 1] += 1
raw = [sum(x[i] for x in cells.values()) for i in range(4)]
print(f"  raw: {raw[0]}/{raw[1]} without, {raw[2]}/{raw[3]} with")


def contrast(keys):
    up = down = 0.
    for k in keys:
        a, n, b, m = cells[k]
        if n and m:
            up += (b / m - a / n) * n * m / (n + m)
            down += n * m / (n + m)
    return up / down if down else 0.


day_cells = defaultdict(list)
for k in cells:
    day_cells[k[0]].append(k)
used = [x for x in cells.values() if x[1] and x[3]]
rng = random.Random(1)
boot = sorted(contrast([k for d in rng.choices(sorted(day_cells), k=len(day_cells)) for k in day_cells[d]]) for _ in range(2000))
print(f"  same recording, caller and wait (steps of 25%): with minus without {contrast(cells):+.3f} [{boot[50]:+.3f}, {boot[1949]:+.3f}], "
      f"{sum(x[1] for x in used)} calls without and {sum(x[3] for x in used)} with, {len(used)} cells")
one = {d: contrast([k for k in cells if k[0] != d]) for d in day_cells}
print(f"  leaving out one day: {min(one.values()):+.3f} to {max(one.values()):+.3f}")

print("POST HOC, after the result was known")
pairs = []                            # consecutive own calls, with the other voices' calls of the recording
for rec in by_rec.values():
    for who in sorted({c["who"] for c in rec}):
        mine = [c for c in rec if c["who"] == who]
        others = [c for c in rec if c["who"] != who]
        for i in range(1, len(mine)):
            if not mine[i]["copy"]:
                before = mine[i - 1]["kind"] == mine[i - 2]["kind"] if i > 1 else None
                pairs.append((mine[i - 1], mine[i], before, others, rec[0]["t"], rec[-1]["t"] - rec[0]["t"] + 1))


def repeat_gap(shift=None, outcome="next", same_as=None, need_before=False, ended=False, days_out=()):
    """With minus without another call in between, in the same cells as above."""
    global cells
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for x, y, before, others, t0, span in pairs:
        if y["day"] in days_out or ((outcome == "before" or need_before) and before is None):
            continue
        move = shift[y["rec"], y["who"]] * span if shift else 0
        mid = [o for o in others if x["t"] < (t0 + (o["t"] - t0 + move) % span if shift else o["t"]) < y["t"]]
        if ended:
            mid = [o for o in mid if o["t"] >= x["t"] + sum(x["g"]) and o["t"] + sum(o["g"]) <= y["t"]]
            if not mid and any(x["t"] < o["t"] < y["t"] for o in others):
                continue
        if same_as is not None:
            mid_same = bool(mid) and mid[-1]["kind"] == x["kind"]
            if mid and mid_same != same_as:
                continue
        key = [y["day"], y["rec"], y["who"], int(math.log(max(y["t"] - x["t"], .1)) / math.log(1.25))]
        if need_before:
            key.append(before)
        c = cells[tuple(key)]
        c[2 * bool(mid)] += (y["kind"] == x["kind"]) if outcome == "next" else before
        c[2 * bool(mid) + 1] += 1
    return contrast(cells)


def turn():
    return {(r, w): rng.random() for r in sorted(by_rec) for w in sorted({c["who"] for c in by_rec[r]})}


def against(name, real, turned):
    turned = sorted(turned)
    n = len(turned)
    print(f"  {name} {real:+.3f}; other voices rotated in time: mean {sum(turned) / n:+.3f}, middle 95% "
          f"{turned[n // 40]:+.3f} to {turned[-1 - n // 40]:+.3f}, share as high {sum(x >= real for x in turned) / n:.3f}")


rng = random.Random(2)
turns = [turn() for _ in range(400)]
real = repeat_gap()
against("again", real, [repeat_gap(x) for x in turns])
against("in-between call of the caller's last kind, minus of another kind", repeat_gap(same_as=True) - repeat_gap(same_as=False),
        [repeat_gap(x, same_as=True) - repeat_gap(x, same_as=False) for x in turns])
print(f"  did the caller already repeat before the other call? {repeat_gap(outcome='before'):+.3f}; next repeat among the same calls "
      f"{repeat_gap(need_before=True):+.3f} with that earlier repeat held equal")
print(f"  the call in between was of the caller's last kind {repeat_gap(same_as=True):+.3f}, of another kind {repeat_gap(same_as=False):+.3f}")
print(f"  only calls that fit entirely in the pause {repeat_gap(ended=True):+.3f}")
late = set(days) - dev
print(f"  development days {repeat_gap(days_out=late):+.3f}, later days {repeat_gap(days_out=dev):+.3f}")
