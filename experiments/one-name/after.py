"""Checks chosen after the score of one_name.py.   python3 -I after.py S01 S19A"""
import pathlib, sys
from collections import Counter, defaultdict
import statistics as st
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from one_name import BOOT, Test, by_file, by_talk, false_cuts, read, table
from joint_switch import Steps

rows, marks, _ = read(*sys.argv[1:3])
kinds = [r["kind"] for r in rows]
code = np.unique(kinds, return_inverse=True)[1]


def show(name, R, runs=2000, seed=1):
    r = Test(R, runs)(kinds, np.random.default_rng(seed))
    print(f"{name:58s}" + "; ".join(f'{k} {r[k]["pairs"]} pairs {r[k]["x"]:+.3f} p {r[k]["p"]:.4f}' for k in ("all", "day", "rest")), flush=True)
    return r


print("1. How firm is p = .0425 over all dates? 20,000 rotations")
show("  by conversation", by_talk(rows), 20000, 5)

print("2. As many cuts at other moments, all dates, 100 draws of 200 rotations")
q = []
for k in range(100):
    g = np.random.default_rng([11, k])
    r = Test(false_cuts(rows, g), 200)(kinds, g)
    q.append((r["all"]["x"], r["all"]["p"], r["day"]["x"]))
q = np.array(q)
print(f"  correlation {q[:, 0].mean():+.3f}, p < .05 in {(q[:, 1] < .05).sum()} of 100, at or above +.049 in {(q[:, 0] >= .0485).sum()}")

print("3. What makes the difference: the long steps, or the numbers?")
F, T = by_file(rows), by_talk(rows)
s = Steps(F)
cross = np.array([rows[a]["talk"] != rows[b]["talk"] for a, b in zip(s.a, s.b)])
i, j = s.pairs
bad = cross[i] | cross[j]
day = s.date == "sw061"
def rot(mask, runs=2000):
    g = np.random.default_rng(1)
    x = s.score(code, True)[mask].mean()
    n = np.array([s.score(s.rotated(code, g), True)[mask].mean() for _ in range(runs)])
    return f"{mask.sum()} pairs {x:+.3f}, after rotation {n.mean():+.3f}, p {(1 + (n >= x - 1e-12).sum()) / (runs + 1):.4f}"
print("  by file name, only pairs with a step across conversations, 2 March:", rot(bad & day))
print("  by file name, pairs without such a step, 2 March:", rot(~bad & day))
print("  by file name, pairs without such a step, all dates:", rot(~bad))

print("4. Conversations cut at pauses in the file instead of the column Bout")
for gap in (10, 20, 30, 60, 120):
    R = by_file(rows); L = defaultdict(list)
    for r in R: L[r["file_name"]].append(r)
    for f, v in L.items():
        v.sort(key=lambda r: r["t"]); k = 0
        for a, b in zip([v[0]] + v, v):
            k += b["t"] - a["t"] > gap
            b["rec"] = f"{f}:{k}"
    show(f"  every pause over {gap} s, all files", R)

print("5. Leaving out one date, by conversation")
z = Test(T, 1); y = z.s.score(code, True)
for d in sorted(set(z.s.date)):
    print(f"  without {d}: {y[z.s.date != d].mean():+.3f}", end="")
print()

print("6. T-1560 and the S01 part of T-1866, read by conversation")
import importlib.util
from agreement_scale import Layout, summary, verdict as v1560
for name, R in (("by file name", F), ("by conversation", T)):
    lay = Layout(R)
    m, o = summary(lay.score(kinds))
    print(f"  T-1560 {name}: {len(lay.idx)} calls, {len(lay.dates)} dates; same kind within 5 s {m[0]:.3f}, elsewhere in the episode {m[1]:.3f}, rest of the day {m[2]:.3f}, other days {m[3]:.3f}; "
          f"episode over day {o['episode over day'][0]:+.3f} [{o['episode over day'][1]:+.3f}, {o['episode over day'][2]:+.3f}]; {v1560(o)}")
here = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("taw", here / "tempo-agreement-windows" / "score.py")
taw = importlib.util.module_from_spec(spec); spec.loader.exec_module(taw)
R66, c66 = taw.load_s01_keep_one(pathlib.Path(sys.argv[1]))
talk = {(r["file_name"], round(r["t"], 4)): r["talk"] for r in rows}
span = defaultdict(list)
for r in rows: span[r["tag"]].append((r["t"], r["talk"]))
def conv(r):
    return talk.get((r["ep"], round(r["t"], 4))) or min(span[r["tag"]], key=lambda x: abs(x[0] - r["t"]))[1]
for name, R in (("by file name", R66), ("by conversation", [dict(r, ep=f'{r["ep"]}:{conv(r)}') for r in R66])):
    q = taw.analyze_corpus(name, R, c66)["contrasts"]["W_0_5"]
    print(f"  T-1866 on S01 {name}: {q['calls']} calls, {q['days']} dates, step {q['step']:+.5f} [{q['ci95'][0]:+.5f}, {q['ci95'][1]:+.5f}], minus rotation {q['excess']:+.5f}, p {q['p_perm_centered']}")

print("7. Label 2 of sw061b00, 20 to 60 minutes after 14,400 s: like the wearer (3.09 ms) alone and in overlap with her, by conversation")
import csv, itertools
M = []
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if r["REC"] != "sw061b00" or r["Whale"] not in "12": continue
    n = int(float(r["nClicks"])); t = float(r["TsTo"])
    M.append(dict(w=r["Whale"], b=int(float(r["Bout"])), t=t, e=t + sum(float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))),
                  mid=st.median(float(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40) + 1))))
allm = [m for m in table(sys.argv[2]) if m["rec"] == "sw061b00"]
ones = [m for m in M if m["w"] == "1"]
C = defaultdict(lambda: [0, 0, 0, 0])
ends = [(m["t"], m["e"], m["w"], m["b"]) for m in M]
other = []
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    if r["REC"] == "sw061b00":
        n = int(float(r["nClicks"])); t = float(r["TsTo"])
        other.append((t, t + sum(float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))), r["Whale"]))
for m in M:
    if m["w"] != "2" or not 15600 <= m["t"] < 18000: continue
    like = abs(m["mid"] - 3.09) <= .1
    if any(a <= m["e"] and m["t"] <= e and w == "1" for a, e, w in other):
        C[m["b"]][2] += like; C[m["b"]][3] += 1
    elif not any(a <= m["e"] and m["t"] <= e and w != "2" for a, e, w in other):
        C[m["b"]][0] += like; C[m["b"]][1] += 1
a = [sum(v[k] for v in C.values()) for k in range(4)]
print(f"  alone {a[0]}/{a[1]}, in overlap {a[2]}/{a[3]}")
for b, v in sorted(C.items()): print(f"  conversation {b}: alone {v[0]}/{v[1]}, in overlap {v[2]}/{v[3]}")
q = [v for v in C.values() if v[1] and v[3]]
print(f"  conversations with both: overlap {sum(v[2] for v in q)}/{sum(v[3] for v in q)}, expected from the lone codas of the same conversation {sum(v[3] * v[0] / v[1] for v in q):.1f}; "
      f"overlapping codas in conversations without a lone one {sum(v[2] for v in C.values() if not v[1])}/{sum(v[3] for v in C.values() if not v[1])}")
