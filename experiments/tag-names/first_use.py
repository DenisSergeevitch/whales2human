"""First use of the new clocks, chosen after the score: in the seven early departures of T-1384 on 2 and 31 March 2015, was a third tagged whale already clicking?

python3 -I first_use.py clall.txt DIVES.csv DEPLOYMENTS.csv        needs numpy and scipy, and the unchanged programs of T-1384 and T-1229 beside this folder
The moment a whale leaves is the start of its dive in DIVES.csv, in place of the pressure file.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "left-before-click"))
import left_before_click as m

# seconds to add to a time on the new tag to get the common clock of the day, on which b (061) or a (090) keeps its own time
CLOCK = {"sw15_061": ("sw15_061a", "sw15_061b", -4986), "sw15_090": ("sw15_090c", "sw15_090a", 4789)}

clicks, dive = m.cs.read(sys.argv[1]), defaultdict(list)
for r in csv.DictReader(open(sys.argv[2])):
    dive[r["tag"]].append(float(r["start_s"]))
worn = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(open(sys.argv[3]))}
total = gone = known = third = 0
for d, (new, base, shift) in CLOCK.items():
    offset = {t: o for g in m.cs.SHARED_CLICKS[d] for t, o in g.items()}
    t = clicks[new][0] + shift + offset[base]
    for _, pair, first, y, o, second, _, _ in (q for q in m.joint(clicks) if q[0] == d):
        at = max(s for s in dive[y] if s <= second - o + 5) + o; early = at < first; before = ((t >= at - 60) & (t < at)).any(); own = at - offset[base] - shift; on = worn[new][0] <= own <= worn[new][1]
        near = min((abs(s + shift + offset[base] - at) for s in dive[new]), default=np.inf)
        last = f", the last {at - t[t < at].max():.0f} s before" if ((t >= at - 600) & (t < at)).any() else ""
        total += 1; gone += early; known += early and on; third += early and before
        print(f"{d}: second whale {'left before' if early else 'left after'} the first click; {new} {'on its whale' if on else 'not on a whale'} then, {'clicking' if before else 'silent'} in the minute before; clicks of it within 10 min before {int(((t >= at - 600) & (t < at)).sum())}{last}; its nearest dive begins {'within 60 s' if near <= 60 else 'within 10 min' if near <= 600 else 'later'}")
print(f"{total} joint starts, second whale gone before the first click in {gone}; in {known} of them a third tag was on its whale, clicking in the minute before in {third}")
