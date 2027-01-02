"""Separate recount for w04_tail_repeat.py, written from the plan. Shares no code.

Works in exact decimals and compares ratios instead of logarithms. The section
marked POST HOC was added after the frozen result was known.
"""
import csv
import hashlib
import random
import statistics
import sys
from decimal import Decimal as D
from fractions import Fraction

WANT = ["1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"]         # dialogues
if len(sys.argv) != len(WANT) + 1:
    sys.exit("expected files: DIALOGUES")
for name, want in zip(sys.argv[1:], WANT):
    with open(name, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            sys.exit(f"refused: {name} is not the pinned input")

DAY = dict(sw106="0416", sw114="0424", sw119="0429", sw061="0302",
           sw078="0319", sw085="0326", sw090="0331")
calls = []
with open(sys.argv[1], encoding="utf-8", newline="") as f:
    for number, rec in enumerate(csv.reader(f)):
        if number == 0:
            col = {c: i for i, c in enumerate(rec)}
            continue
        name = rec[col["REC"]]
        if name[:5] not in DAY:
            continue
        n = int(rec[col["nClicks"]])
        first = col["ICI1"]
        gaps = [D(x) * 1000 for x in rec[first:first + n - 1]]
        if gaps and min(gaps) > 0:
            calls.append(dict(id=number + 1, day=DAY[name[:5]], tag=name[:6], rec=name,
                              who=rec[col["Whale"]], at=D(rec[col["TsTo"]]) * 1000, g=gaps))


def gate(g):
    return len(g) > 2 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160


def fast(g):
    return gate(g) and g[2] / ((g[0] + g[1]) / 2) < D(1) / 3


kept = []
for c in calls:
    if len(c["g"]) >= 3 and not any(
            k["day"] == c["day"] and k["tag"] != c["tag"] and len(k["g"]) == len(c["g"])
            and max(abs(x - y) for x, y in zip(k["g"], c["g"])) < 2 for k in kept):
        kept.append(c)
pool = [c for c in kept if gate(c["g"])]
seven = [c for c in pool if len(c["g"]) >= 6]
A = [c for c in seven if fast(c["g"])]
print("sharp", len(A), "/", sum(fast(c["g"]) for c in pool), "mild", len(seven) - len(A), "/",
      sum(not fast(c["g"]) for c in pool))


def allowed(x, y):
    if x is y:
        return False
    return x["day"] != y["day"] or (x["tag"] == y["tag"] and abs(x["at"] - y["at"]) >= 300000)


def gap_ratio(p, q):
    return max(max(a / b, b / a) for a, b in zip(p[3:6], q[3:6]))


def closest(group, tails=None):
    tails = tails or [c["g"] for c in group]
    out = []
    for i, c in enumerate(group):
        near = [gap_ratio(tails[i], tails[j]) for j, d in enumerate(group) if allowed(c, d)]
        out.append(min(near) if near else None)
    return out


def middle(group, tails=None):
    # median of logs, so an even count averages logs and not ratios
    return statistics.median(float(r.ln()) for r in closest(group, tails) if r is not None)


late = [c for c in A if c["day"] != "0302"]
S, S2 = middle(A), middle(late)
print(f"S {S:.4f} without 0302 {S2:.4f}")


def compare(good):
    o = n = 0
    e = Fraction(0)
    for s in pool:
        if not fast(s["g"]):
            continue
        near = []
        for m in pool:
            if fast(m["g"]) or m["day"] != s["day"]:
                continue
            u, v = (float((s["g"][i] / m["g"][i]).ln()) for i in (0, 1))
            if all(max(s["g"][i], m["g"][i]) <= D("1.15") * min(s["g"][i], m["g"][i]) for i in (0, 1)):
                near.append((u * u + v * v, m["id"]))
        near = sorted(near)[:3]
        if near:
            n += 1
            o += s["id"] in good
            e += Fraction(sum(i in good for _, i in near), len(near))
    return f"{o}/{n} vs {float(e):.4f}"


print("annotated", compare({c["id"] for c in seven}))
good = {c["id"] for c, r in zip(seven, closest(seven)) if r is not None and r <= D("1.05")}
print("supported", sum(c["id"] in good for c in A), len(good) - sum(c["id"] in good for c in A),
      "rescored", compare(good))

natural = []
source = [c for c in calls if not (gate(c["g"]) and len(c["g"]) >= 6)]
for i, a in enumerate(source):
    for b in source[i + 1:] + source[:i]:
        if a["rec"] != b["rec"] or a["who"] == b["who"]:
            continue
        lead = b["at"] - a["at"]
        if lead < 0 or (lead == 0 and b["id"] < a["id"]) or lead - sum(a["g"]) >= 300:
            continue
        t = [D(0)]
        for x in a["g"]:
            t.append(t[-1] + x)
        u = [lead]
        for x in b["g"]:
            u.append(u[-1] + x)
        t = sorted(t + u)
        g = [y - x for x, y in zip(t, t[1:])]
        if len(g) >= 6 and min(g[:6]) >= 15 and fast(g) and not any(
                d == a["day"] and all(abs(x - y) < 2 for x, y in zip(g, h)) for d, h in natural):
            natural.append((a["day"], g))
natural = [g for _, g in natural]
print("natural merges", len(natural))
rng = random.Random(7)


def reference(label, material, group, value, reps=300):
    if len(material) < len(group):
        print(label, "only", len(material), "merges for", len(group), "places, not scored")
        return
    v = sorted(middle(group, rng.sample(material, len(group))) for _ in range(reps))
    print(label, f"1% {v[reps // 100]:.3f} 5% {v[reps // 20]:.3f} median {v[reps // 2]:.3f};",
          "sets at or below S:", sum(x <= value for x in v), "of", reps)


reference("natural, all dates", natural, A, S)
reference("natural, without 0302", natural, late, S2)

print("POST HOC")


def even(g):
    return max(g[3:6]) <= 2 * min(g[3:6])


def slowing(g):
    return g[3] <= g[4] <= g[5]


print("even tails: sharp sevens", sum(even(c["g"]) for c in A), "/", len(A),
      "natural merges", sum(map(even, natural)), "/", len(natural))
print("slowing tails: sharp sevens", sum(slowing(c["g"]) for c in A), "/", len(A),
      "natural merges", sum(slowing(g) for g in natural), "/", len(natural))
smooth = [g for g in natural if even(g)]
if len(smooth) >= 13:
    reference("even merges, without 0302", smooth, late, S2)
reference("even merges, all dates", smooth, A, S)
# Enlarge the even set: real calls and real offsets, combined at random.
offs = []
for i, a in enumerate(source):
    for b in source[i + 1:]:
        if a["rec"] == b["rec"] and a["who"] != b["who"] and 0 <= b["at"] - a["at"] < sum(a["g"]) + 300:
            offs.append(b["at"] - a["at"])
F = [([float(x) for x in c["g"]]) for c in source]
fo = [float(x) for x in offs]
made, slow = [], []
for _ in range(1500000):
    if len(made) >= 400 and len(slow) >= 200:
        break
    a, b, o = rng.choice(F), rng.choice(F), rng.choice(fo)
    t, u = [0.0], [o]
    for x in a:
        t.append(t[-1] + x)
    for x in b:
        u.append(u[-1] + x)
    t = sorted(t + u)
    g = [y - x for x, y in zip(t, t[1:])]
    if len(g) >= 6 and min(g[:6]) >= 15 and min(g[:2]) >= 220 and g[2] < 160 \
            and 6 * g[2] < g[0] + g[1] and even(g):
        g = [D(str(round(x, 4))) for x in g]
        made.append(g)
        if slowing(g):
            slow.append(g)
print("shuffled even merges", len(made))
reference("shuffled even, all dates", made, A, S)
reference("shuffled even, without 0302", made, late, S2)
some = [c for c in A if slowing(c["g"])]
print("shuffled even and slowing merges", len(slow), "against slowing sharp sevens", len(some))
reference("slowing only, all dates", slow, some, middle(some))
some = [c for c in some if c["day"] != "0302"]
reference("slowing only, without 0302", slow, some, middle(some))
print("S for slowing sevens without 0302", round(middle(some), 4), "on", len(some))
far = {c["id"] for c, r in zip(A, closest(A)) if r > D("1.2")}
print("sharp sevens with no match within 1.2:", sorted(far),
      "counted as not seven:", compare({c["id"] for c in seven} - far))
