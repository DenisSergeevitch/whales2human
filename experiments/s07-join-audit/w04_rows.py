"""Impact on W04: which 'historical' (DominicaCodas 2005-2012) sharp openings sit on
S07 clips, in which block, and what the frozen per-clip class says there. Own
implementation of the W04 selection rule (discoveries/fourth-click.md); counts by
date are compared with experiments/fourth-by-day.csv. Prints locators and classes only.

usage: python3 -I w04_rows.py D OUT_DIR   (reads OUT_DIR/classes.csv from summarize.py)
"""
import csv
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import inputs, load_dc

_, DCF = inputs(sys.argv[1])
dc = load_dc(DCF)
with open(os.path.join(sys.argv[2], "classes.csv"), newline="") as f:
    cls = {int(r["line"]): r for r in csv.DictReader(f)}
with open(os.path.join(HERE, "..", "fourth-by-day.csv"), newline="") as f:
    ref = {r["date"]: r for r in csv.DictReader(f) if r["source"] == "historical"}
cnt = defaultdict(Counter)
sharp_rows = []
for ln, r in dc.items():
    y = int(r["date"][:4])
    if not (2005 <= y <= 2012) or r["n"] < 4 or len(r["ici"]) < 3:
        continue
    g1, g2, g3 = r["ici"][:3]
    if g1 < 0.220 or g2 < 0.220 or not (0.015 <= g3 < 0.160):
        continue
    sharp = g3 / ((g1 + g2) / 2) < 1 / 3
    seven = r["n"] >= 7
    c = cnt[r["date"]]
    c["sharp" if sharp else "mild"] += 1
    c[("sharp" if sharp else "mild") + "_seven"] += seven
    if sharp:
        sharp_rows.append(ln)
agree = 0
for d in sorted(set(cnt) | set(ref)):
    mine = cnt[d]
    rr = ref.get(d)
    same = rr and all(int(rr[k]) == mine[k] for k in ("sharp", "sharp_seven", "mild", "mild_seven"))
    agree += bool(same)
    if not same:
        print("date differs", d, dict(mine), {k: rr[k] for k in ("sharp", "sharp_seven", "mild", "mild_seven")} if rr else None)
print(f"dates agreeing with fourth-by-day.csv: {agree}/{len(set(cnt) | set(ref))}")
tot = Counter()
for ln in sharp_rows:
    c = cls.get(ln)
    blk = c["block"] if c else "not in S07"
    tot[blk] += 1
    print(f"sharp DC line {ln} {dc[ln]['date']} n>=7:{dc[ln]['n'] >= 7} -> {blk}"
          + (f" clip {c['clip']} class {c['cls']} (f {c['f']}, f_free {c['f_free']})" if c else ""))
print("sharp cases by S07 block:", dict(tot))
