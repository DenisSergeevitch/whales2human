"""Second fit, from a date dictionary and an augmented design including intercept."""
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tables import load

r = load(sys.argv[1:])
def date(i):
    return datetime.fromtimestamp(float(r[i]["clock"]), timezone.utc).date()

tests = [i for i, v in enumerate(r) if v["kind"]=="fresh"]
history = "way15 way15to36 lines6 lines6to12 low_rising loud3 clicks3to15 noise3".split()
answers = np.array([float(v["after"]) for v in r])
dates = {date(i) for i in tests}

def solve(train, subset, equal_dates):
    counts = Counter(map(date,train))
    sites = sorted({r[i]["place"] for i in train})
    weights = np.array([1/counts[date(i)] if equal_dates else 1.0 for i in train])
    weights /= weights.sum()
    mat = [np.ones(len(r))]
    if subset is not None:
        source = [[float(v[s]) for v in r] for s in ["ascent", *subset]]
        source += [[float(v["place"]==p) for v in r] for p in sites]
        for values in source:
            v = np.asarray(values)
            if np.ptp(v[train])==0:
                continue
            center = np.average(v[train], weights=weights)
            scale = np.sqrt(np.average((v[train]-center)**2, weights=weights))
            mat.append((v-center)/scale)
    M = np.stack(mat, axis=1)
    lam = np.eye(len(mat))[1:]*np.sqrt(.1)
    A = np.vstack([M[train]*np.sqrt(weights[:,None]),lam])
    y = np.r_[answers[train]*np.sqrt(weights),np.zeros(len(lam))]
    return M @ np.linalg.lstsq(A,y,rcond=None)[0]

for gap, equal in [(1,True),(1,False),(7,True)]:
    tr = [i for i, v in enumerate(r) if v["kind"]=="old" and
          all(abs((date(i)-d).days)>gap for d in dates)]
    predictions = np.stack([solve(tr, s, equal) for s in
                            (None, [], history, history[:2], history[2:])], axis=1)
    losses = defaultdict(list)
    for i in tests:
        losses[date(i) if equal else i].append((predictions[i]-answers[i])**2)
    mean = np.mean([np.mean(a,axis=0) for a in losses.values()],axis=0)
    print(gap, equal, len(tr), len(losses), *(f"{x:.7f}" for x in mean))
    if gap==1 and equal:
        grid = np.linspace(0,1,1001)
        curves = []
        for d in sorted(dates):
            cases = [i for i in tests if date(i)==d]
            errs = []
            for j in cases:
                pred = (1-grid)*predictions[j,1]+grid*predictions[j,2]
                errs.append((answers[j]-pred)**2)
            curves.append(np.mean(errs,axis=0))
        curve = np.mean(curves,axis=0)
        print("best grid weight and gain", round(float(grid[curve.argmin()]),3), round(float(curve[0]-curve.min()),8))
