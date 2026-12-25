"""Detection-free join check on exact-overlap pairs (PLAN.md artefact check 5).

usage: python3 -I overlap_check.py D OUT_DIR [join.csv]   (reads OUT_DIR/overlaps.csv;
       join.csv = Zer0dot's inferred links, S207R, compared as a second map)
Two clips sharing identical PCM come from one recording, so under a correct join
their rows must share a date, and the clip that starts later in the recording
(shared run later in the first clip) should map to the later row.
Also: under the 0.5 s crop rule the second coda's first click sits at
0.5 s + (start_b - start_a) inside clip a. Rows are assumed time-ordered within a
recording (inferred from DC order).
"""
import csv
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import block, check_zer0dot, inputs, inventory, load_dc, load_map

S07, DCF = inputs(sys.argv[1])
OV = os.path.join(sys.argv[2], "overlaps.csv")
ZJ = sys.argv[3] if len(sys.argv) > 3 else None
dc = load_dc(DCF)
inv = inventory(S07)
jm = load_map()
maps = {"map under test": jm}
if ZJ:
    check_zer0dot(ZJ)
    line_of = {r["num"]: ln for ln, r in dc.items()}  # Zer0dot codaNUM = codaNUM2018
    with open(ZJ, newline="") as f:
        z = {int(r["clip"]): line_of[r["codaNUM"]] for r in csv.DictReader(f)}
    maps["Zer0dot"] = z
with open(OV, newline="") as f:
    pairs = list(csv.DictReader(f))
for name, m in maps.items():
    stats = defaultdict(Counter)
    gaps = defaultdict(list)
    for p in pairs:
        a, b = int(p["a"]), int(p["b"])
        if a not in m or b not in m:
            continue
        blk = block(a, inv)
        fs = int(p["fs"])
        start_diff = (int(p["a0"]) - int(p["b0"])) / fs  # start_b - start_a (s)
        ra, rb = dc[m[a]], dc[m[b]]
        s = stats[blk]
        s["pairs"] += 1
        same = ra["date"] == rb["date"]
        s["same_date"] += same
        dr = m[b] - m[a]
        if start_diff != 0 and dr != 0:
            s["ordered"] += 1
            s["order_ok"] += (start_diff > 0) == (dr > 0)
        gaps[blk].append(abs(dr))
        # crop rule: coda a spans [0.5, 0.5 + dur_a] in clip a; coda b starts at 0.5 + start_diff.
        # Same-whale sequential codas cannot start before the previous one ends (+ 0 tolerance);
        # count pairs where b's coda would start inside a's coda (overlapping codas, possible only
        # for different callers).
        if start_diff > 0:
            s["b_starts_inside_a"] += start_diff < ra["dur"]
    print(f"== map {name}")
    for blk in sorted(stats):
        s = stats[blk]
        g = sorted(gaps[blk])
        med = g[len(g) // 2] if g else None
        print(f"{blk:13s} pairs {s['pairs']:4d}  same date {s['same_date']:4d}  "
              f"order consistent {s['order_ok']}/{s['ordered']}  |row gap| median {med} "
              f"<=3: {sum(x <= 3 for x in g)}  b starts inside a's coda: {s['b_starts_inside_a']}")

# Null for 'same date': replace one member of each pair by the clip at the same
# clip-number distance on a random side (same block), 1,000 draws, seed 3.
print("== same-date null (map under test)")
rng = random.Random(3)
for blk in ("44.1k mono", "44.1k stereo", "48k", "96k"):
    q = [(int(p["a"]), int(p["b"])) for p in pairs
         if int(p["a"]) in jm and int(p["b"]) in jm and block(int(p["a"]), inv) == blk]
    if not q:
        continue
    obs = sum(dc[jm[a]]["date"] == dc[jm[b]]["date"] for a, b in q)
    sims = []
    for _ in range(1000):
        s = 0
        for a, b in q:
            g = b - a
            opts = [x for x in (a + g, a - g, b + g, b - g) if x != b and x in jm and block(x, inv) == blk]
            if not opts:
                s += 1
                continue
            u = rng.choice(opts)
            ref = a if u in (a + g, a - g) else b
            s += dc[jm[ref]]["date"] == dc[jm[u]]["date"]
        sims.append(s)
    sims.sort()
    print(f"{blk:13s} pairs {len(q)} same date {obs}; null mean {sum(sims) / len(sims):.1f}, "
          f"95th pct {sims[949]}, max {sims[-1]}, P(null >= obs) = {(1 + sum(v >= obs for v in sims)) / 1001:.4f}")
