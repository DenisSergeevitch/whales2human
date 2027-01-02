"""Issue a forecast inside Y's first gap, using only marks already listed."""
from collections import Counter
from decimal import Decimal as D
from itertools import product
from math import log
from pathlib import Path
import runpy
from statistics import median
import sys

import numpy as np

f = runpy.run_path(str(Path(__file__).with_name("forecast.py")))


def select(calls, flags, read, guard):
    allowed = D(150 - guard)/1000
    queue = []
    flow = Counter()
    out = []
    for y in sorted(calls.values(), key=lambda c: (c.file, c.onset, c.line)):
        queue = [h for h in queue if h.file == y.file and y.onset-h.onset <= 20]
        a = queue[-1] if queue else None
        queue.append(y)
        if not a or a.role == y.role or not 0 < y.onset - a.onset <= 5:
            flow["no_predecessor"] += 1
            continue
        if y.gaps and y.gaps[0] <= D(".150"):
            flow["already_clicked"] += 1
            continue
        g = a.before(y.onset + allowed)
        if not g or min(g) < f["MIN"] or a.times[1] < y.onset:
            flow["no_usable_update"] += 1
            continue
        flow["issued"] += 1
        flow["tie_Y1"] += int(a.times[1] == y.onset)
        past = [h for h in queue if h.onset < a.onset]
        lag = float(y.onset - a.onset)
        x = [log(lag), int(a.role == 1), int(y.role == 1),
             len(past), sum(h.role == y.role for h in past)]
        history = []
        for role in [a.role, y.role]:
            h = next((h for h in reversed(past) if h.role == role), None)
            history.append(h.line if h else 0)
            prefix = h.before(y.onset) if h else ()
            x += [int(bool(h)), float(y.onset-h.onset) if h else 0, len(prefix)]
            x += f["pace"](prefix) + f["flags4"](read(prefix))
        # The eight identically zero A-at-onset features have no slope.
        x += [0, len(g), lag, lag**2, log(g[0])] + f["flags4"](read(g[:1]))
        outcome = min(float(y.gaps[0]), .5) if y.gaps else .5
        out.append(f["Trial"](y.day, y.line, a.line, tuple(history), y.role == 1,
                              flags.isdisjoint([a.line, y.line, *history]), len(g) == 1,
                              bool(y.gaps and y.gaps[0] <= D(".5")), x, outcome))
    print("guard", guard, *flow.items())
    return out


def fit(panel):
    d = np.array([r.day for r in panel])
    x = np.asarray([r.features for r in panel])
    y = np.array([r.answer for r in panel])
    result = np.empty((len(panel), 3))
    positive = []
    if len(set(d)) < 2:
        raise ValueError("abstain, not enough dates")
    for day in sorted(set(d)):
        keep = d != day
        mean, sd = x[keep].mean(axis=0), x[keep].std(axis=0)
        z = (x - mean)/np.where(sd < 1e-10, 1, sd)
        avg = y[keep].mean()
        for i, xx in enumerate((z[:, :-5], z[:, :-4], np.c_[z[:, :-5], z[:, -4:]])):
            w = xx[keep]
            coef = np.linalg.solve(w.T@w + 20*np.eye(w.shape[1]), w.T@(y[keep]-avg))
            if i == 1:
                positive.append(int(np.sign(coef[-1])))
            result[~keep, i] = np.clip(avg + xx[~keep]@coef, .150, .500)
    return result, positive


def report(label, panel, show=False):
    preds, signs = fit(panel)
    daily = []
    for i, day in enumerate(sorted({r.day for r in panel})):
        errs = np.array([np.abs(p - r.answer) for p, r in zip(preds, panel) if r.day == day])
        a, b, c = errs.T
        daily.append([*errs.mean(axis=0), (a-b).mean(), (a-c).mean(), np.maximum(a-b, 0).mean()])
        if show:
            print(day, len(errs), signs[i], *(f"{v*1000:.5f}" for v in daily[-1]))
    vals = np.array(daily)*1000
    gains = vals[:, 3]
    tail = sum(abs(np.dot(gains, s)) >= abs(gains.sum())-1e-10
               for s in product([-1, 1], repeat=len(gains)))
    print(label, len(panel), len(vals), sum(t.reached for t in panel), signs.count(1),
          *(f"{v:.5f}" for v in vals.mean(axis=0)), tail, "/", 2**len(vals))


def main(root):
    calls, flagged = f["inputs"](root)
    training, _ = f["catalogue"](root)
    read = f["Reader"](training)
    selected = [r for r in f["rows"](f["ROOT"] / "experiments/own-last-type/cases.csv")
                if r["took_or_left"] == "took"]
    print("Y line, ms from A2 to repeated H gap deadline, actual Y2 minus deadline,",
          "same two quantities using H class median")
    for r in selected:
        h, a, y = [calls[int(r[k])] for k in ("own_last", "first", "second")]
        if y.onset >= a.times[4]:
            continue
        typ = median(g[0] for k, g in training if k == r["own_type"])
        print(y.line, *(f"{v*1000:.3f}" for g in (h.gaps[0], D(str(typ))) for v in
                        [y.onset+g-a.times[1], y.gaps[0]-g]))
    print("sample decisions days by_500ms positive | ms base gap type gain_gap gain_type oracle tail")
    for guard in (25, 100):
        sample = select(calls, flagged, read, guard)
        eligible = {r.line for r in sample}
        print("selected Y lines", *[r["second"] for r in selected if int(r["second"]) in eligible])
        report("guard_"+str(guard), sample, guard == 25)
        if guard == 25:
            report("unflagged", [r for r in sample if r.clean])
            report("just_A2", [r for r in sample if r.changed])
            for day in sorted({r.day for r in sample}):
                report("drop_"+day, [r for r in sample if r.day != day])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
