"""Replace the measured gap by the midpoint of the allowed window."""
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

import numpy as np

early = runpy.run_path(str(Path(__file__).with_name("early.py")))
f = early["f"]
f["PINS"]["retag.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def clocks(root, calls, flagged):
    by_tag = defaultdict(list)
    for i, r in enumerate(f["rows"](root / "retag.csv"), 2):
        by_tag[r["Tag"]].append((i, D(r["TsTo"]), D(r["ICI1"]), r["Focal"]))
    print("day Y line, flagged, HAY roles, HAY focal, S01 S19A delta ms, negatives surviving 1/2/5 ms")
    for r in f["rows"](f["ROOT"] / "experiments/own-last-type/cases.csv"):
        h, a, y = triple = [calls[int(r[k])] for k in ("own_last", "first", "second")]
        if r["took_or_left"] != "took" or y.onset >= a.times[4]:
            continue
        tag = y.file[:6]
        shift = D("7446.3355") if tag == "sw133a" else 0
        matches = [[v for v in by_tag[tag] if abs(v[1] - c.onset + shift) < D(".05")]
                   for c in triple]
        common = (y.day, y.line, int(any(c.line in flagged for c in triple)),
                  "".join(str(c.role) for c in triple))
        if (any(len(m) != 1 for m in matches) or len({m[0][0] for m in matches}) != 3
                or min(m[0][2] for m in matches) <= 0):
            print(*common, "no link", *map(len, matches))
            continue
        u, v, w = [m[0] for m in matches]
        focal = "".join(str(int(float(c[3]))) if c[3] else "?" for c in (u, v, w))
        one = 1000*(y.onset+h.gaps[0]-a.times[1])
        two = 1000*(w[1]+u[2]-v[1]-v[2])
        print(*common, focal, *(f"{t:.4f}" for t in (one, two, two-one)),
              *(int(max(one, two) + 4*e < 0) for e in (1, 2, 5)))


def errors(panel, midpoint):
    x = np.array([r.features[:-5] for r in panel])
    mid = np.array([midpoint[r.line] for r in panel])
    real = np.array([r.features[-4:] for r in panel])
    y = np.array([r.answer for r in panel])
    days = np.array([r.day for r in panel])
    losses = np.empty((len(x), 4))
    for day in sorted(set(days)):
        train = days != day
        for k, xx in enumerate((x, np.c_[x, mid], np.c_[x, real], np.c_[x, mid, real])):
            sd = xx[train].std(axis=0)
            z = (xx-xx[train].mean(axis=0))/np.where(sd < 1e-10, 1, sd)
            # Augment the design rather than solve the normal equations.
            w = np.c_[np.ones(len(z)), z]
            penalty = np.sqrt(20)*np.eye(w.shape[1])[1:]
            coef = np.linalg.lstsq(np.vstack([w[train], penalty]),
                                    np.r_[y[train], np.zeros(len(penalty))], rcond=None)[0]
            losses[~train, k] = 1000*abs(y[~train] - np.clip(w[~train]@coef, .15, .5))
    return days, (real != mid).any(axis=1), losses


def show(label, days, mismatch, loss):
    if not len(days):
        print(label, "empty")
        return
    byday = np.array([loss[days == d].mean(axis=0) for d in sorted(set(days))])
    base, mid, measured, both = byday.mean(axis=0)
    print(label, len(days), len(byday), mismatch.sum(), len(set(days[mismatch])),
          *(f"{x:.5f}" for x in (base, mid, measured, both, mid-measured, mid-both)))


def examine(panel, midpoint):
    days, different, loss = errors(panel, midpoint)
    print("subset n days disagreements dates_disagree base mid measured both mid-measured mid-both (ms)")
    show("all", days, different, loss)
    for d in sorted(set(days)):
        idx = days == d
        show(d, days[idx], different[idx], loss[idx])
    for name, idx in [("agree", ~different), ("differ", different)]:
        show(name, days[idx], different[idx], loss[idx])
    show("unflagged", *errors([r for r in panel if r.clean], midpoint))
    for d in sorted(set(days)):
        show("drop_"+d, *errors([r for r in panel if r.day != d], midpoint))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    calls, flagged = f["inputs"](root)
    read = f["Reader"](f["catalogue"](root)[0])
    clocks(root, calls, flagged)
    for guard in (25, 100):
        sample = early["select"](calls, flagged, read, guard)
        mid = {}
        for r in sample:
            delta = calls[r.line].onset - calls[r.a].onset + D(150-guard)/2000
            mid[r.line] = f["flags4"](read([delta]))
        examine(sample, mid)
