"""Cross train-time and prediction-time label choices on the same decisions."""
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

import numpy as np

source = runpy.run_path(str(Path(__file__).with_name("challenge.py")))
early, f = source["early"], source["f"]


def crossed(panel, calls, read, guard):
    days = np.array([r.day for r in panel])
    y = np.array([r.answer for r in panel])
    observed = np.asarray([r.features[:-5]+r.features[-4:] for r in panel])
    midpoint = observed.copy()
    for i, t in enumerate(panel):
        lag = calls[t.line].onset-calls[t.a].onset
        midpoint[i, -4:] = f["flags4"](read([lag+D(150-guard)/2000]))
    differs = (midpoint != observed).any(axis=1)
    results = []
    for day in sorted(set(days)):
        train = days != day
        predictions = []
        for fit in (midpoint, observed):
            center = fit[train].mean(axis=0)
            scale = fit[train].std(axis=0)
            scale[scale < 1e-10] = 1
            w = (fit[train]-center)/scale
            avg = y[train].mean()
            slope = np.linalg.solve(w.T@w+20*np.eye(w.shape[1]), w.T@(y[train]-avg))
            for test in (midpoint, observed):
                z = (test[~train]-center)/scale
                predictions.append(np.clip(avg+z@slope, .15, .5))
        mm, mr, rm, rr = predictions
        if np.any(((mm != mr) | (rm != rr)) & ~differs[~train]):
            raise ValueError("fixed-fit prediction changed on the same input")
        if not differs[train].any() and not (np.array_equal(mm, rm) and np.array_equal(mr, rr)):
            raise ValueError("fit changed with identical training")
        results.append(np.abs(np.array(predictions)-y[~train]).mean(axis=1)*1000)
        print(day, int(differs[~train].sum()), *(f"{v:.6f}" for v in results[-1]))
    means = np.mean(results, axis=0)
    mm, mr, rm, rr = means
    print("equal-date", *(f"{v:.6f}" for v in means))
    print("test first, then train", f"{mm-mr:.6f}", f"{mr-rr:.6f}")
    print("train first, then test", f"{mm-rm:.6f}", f"{rm-rr:.6f}")
    return [t for t, select in zip(panel, differs) if select]


def links(panel, root, calls, read):
    annotations = list(f["rows"](root / "retag.csv"))
    for t in panel:
        a, y = calls[t.a], calls[t.line]
        tag = a.file[:6]
        shift = D("7446.3355") if tag == "sw133a" else 0
        print("A Y lines", a.line, y.line, "roles", a.role, y.role, "mid, measured -1/0/+1 ms",
              read([y.onset-a.onset+D(".025")]),
              *(read([a.gaps[0]+D(i)/1000]) for i in [-1, 0, 1]))
        match = [[r for r in annotations if r["Tag"] == tag
                  and abs(D(r["TsTo"])-c.onset+shift) < D(".05")] for c in (a, y)]
        if any(len(m) != 1 for m in match) or match[0] == match[1]:
            print("ambiguous", *map(len, match))
            continue
        r, s = match[0][0], match[1][0]
        print("A Y focal", r["Focal"] or "?", s["Focal"] or "?",
              "same first intervals", D(r["ICI1"]) == a.gaps[0], D(s["ICI1"]) == y.gaps[0],
              "same A2-Y1", D(r["TsTo"])+D(r["ICI1"])-D(s["TsTo"]) == a.times[1]-y.onset)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    calls, flagged = f["inputs"](root)
    read = f["Reader"](f["catalogue"](root)[0])
    for guard in (25, 100):
        sample = early["select"](calls, flagged, read, guard)
        print("day changed labels | train-test MAE ms: mid-mid mid-real real-mid real-real")
        subset = crossed(sample, calls, read, guard)
        if guard == 100:
            links(subset, root, calls, read)
