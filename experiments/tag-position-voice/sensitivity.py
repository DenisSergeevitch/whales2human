"""Post hoc sensitivity (plan, order of work step 4), counted after the score.
Usage: python3 -I sensitivity.py S19A.csv
"""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

rows = score.load(sys.argv[1])
print("same other ownwin otherwin agree | cases pairs | spacing R1 | other-later: spacing/n")
for agree in (0.15, 0.10, 0.25):
    pairs = score.build(rows, agree)
    for same, other in ((2.0, 6.0), (0.5, 1.5), (1.0, 3.0), (0.3, 1.0)):
        for ow, xw in ((30, 60), (15, 30), (60, 120)):
            res = score.cases(pairs, same, other, ow, xw)
            n = len(res)
            sp = sum(r["sp"] for r in res)
            r1 = sum(r["r1"] for r in res)
            w = [r for r in res if not r["r1"]]
            print(f"{same} {other} {ow} {xw} {agree} | {n} {len({r['date'] for r in res})} | {sp} {r1} | {sum(r['sp'] for r in w)}/{len(w)}")

# Focal labels against place (report only): for links, does the sign of delta go with which view is Focal?
pairs = score.build(rows, 0.15)
c = Counter()
for d, (ta, tb, O, recs) in pairs.items():
    for x in recs:
        lab = ("A" if x["fa"] in ("1", "1.0") else "-") + ("B" if x["fb"] in ("1", "1.0") else "-")
        # delta = (tA - tB) - local median: negative means tag A heard it relatively earlier
        side = "B-first(delta>+0.5)" if x["delta"] > 0.5 else ("A-first(delta<-0.5)" if x["delta"] < -0.5 else "middle")
        c[(lab, side)] += 1
print("Focal flags (A view, B view) by delay sign, |delta|>0.5 ms:")
for k in sorted(c):
    print(" ", k, c[k])
