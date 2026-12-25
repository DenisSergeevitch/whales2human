"""Recheck row membership, target, fitting and source links for T01."""
import csv
import sys
from collections import defaultdict
from math import cos, degrees, log1p, pi, remainder, sqrt
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
previous = run_path(str(ROOT / "turn-excess" / "score.py"))
source_audit = run_path(str(ROOT / "incoming" / "audit.py"))
base = previous["base"]
DEV, LATER = base["DEV"], base["LATER"]


def scalar_steps(rows):
    return [(degrees(remainder(float(q[1]-p[1]), 2*pi)) * cos((p[2]+q[2])/2),
             degrees(q[2]-p[2])) for p, q in zip(rows, rows[1:])]


def magnitude(angles):
    return [sqrt(mean(float(a)**2 for a in axis)) for axis in zip(*angles)]


def contrast(angles):
    a, b = magnitude(angles)
    return log1p(a)-log1p(b)


def ridge_predict(x, y, xp):
    """Fit with augmented least squares instead of normal equations."""
    active = np.flatnonzero(np.ptp(x, axis=0))
    xc, xt = x[:, active], xp[:, active]
    mu, sd = np.mean(xc, axis=0), np.std(xc, axis=0)
    zc = np.column_stack((np.ones(len(xc)), (xc-mu)/sd))
    zt = np.column_stack((np.ones(len(xt)), (xt-mu)/sd))
    penalty = sqrt(10)*np.eye(len(active)+1)[1:]
    fit = np.linalg.lstsq(np.vstack((zc, penalty)), np.r_[y, np.zeros(len(active))], rcond=None)[0]
    return zt @ fit


def reconstruct(root):
    registered = previous["select"](root, DEV + LATER)
    by_tag = defaultdict(list)
    for c in registered:
        by_tag[c.call.tag].append(c)
    calls, _, _ = base["calls_by_tag"](root, DEV + LATER)
    result = {}
    for tag, candidates in by_tag.items():
        fs, values = base["sensors"](root, tag)
        for c in candidates:
            a = c.call
            q = a.t+1
            def time(offset):
                return int((q+offset)*fs)

            history = values[[time(k) for k in range(-8, 1)]]
            upcoming = values[[time(k) for k in range(1, 6)]]
            trail = scalar_steps(history)
            d, _, p, r = history[-1]
            # The old selector independently computes common issue-time
            # calling-context fields while scoring a different target.
            common = c.x[-5:]
            for role, context_index in ((False, 0), (True, 2)):
                starts = [v.t for v in calls[tag] if v.other == role and a.t-10 <= v.t < a.t]
                count = len(starts)
                age = float(a.t-max(starts)) if starts else 10.0
                assert (count, age) == tuple(common[context_index:context_index+2])
            f = [d, p, np.sin(r), np.cos(r), d-history[-3, 0], p-history[-3, 2],
                 d-history[0, 0], p-history[0, 2], *(g for pair in trail for g in pair),
                 contrast(trail[:4]), contrast(trail[4:]), *common]
            later = scalar_steps(upcoming)
            result[a.row] = (tag, c.wearer, f, c.cue, contrast(later),
                             contrast(trail[4:]), magnitude(later))
    return result


def load_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        records = list(csv.DictReader(stream))
    indexed = {int(r["row"]): r for r in records}
    if len(indexed) != len(records):
        raise ValueError(f"Repeated locator in {path.name}")
    return indexed


def recheck(rows, reconstructed, tags):
    expected = {key for key, case in reconstructed.items() if case[0] in tags}
    if set(rows) != expected:
        raise ValueError(f"Row mismatch: {set(rows) ^ expected}")
    forecasts = {}
    histories, additions = [], []
    for tag in tags:
        tested = [key for key in sorted(rows) if rows[key]["tag"] == tag]
        if not tested:
            continue
        train = [r for r in reconstructed.values() if r[0] in DEV and r[1] != reconstructed[tested[0]][1]]
        test = [reconstructed[key] for key in tested]
        train_x = np.array([r[2]+[r[3]] for r in train])
        test_x = np.array([r[2]+[r[3]] for r in test])
        train_y = np.array([r[4] for r in train])
        h = ridge_predict(train_x[:, :-1], train_y, test_x[:, :-1])
        s = ridge_predict(train_x, train_y, test_x)
        ys = np.array([r[4] for r in test])
        histories.append(mean((h-ys)**2))
        additions.append(mean((s-ys)**2))
        for key, r, hp, sp in zip(tested, test, h, s):
            _, _, _, cue, y, repeat, (yaw, pitch) = r
            lh, ls = (hp-y)**2, (sp-y)**2
            fields = {"observed": y, "imbalance": cue, "repeat": repeat,
                      "history": hp, "source": sp, "yaw_rms": yaw, "pitch_rms": pitch,
                      "loss_history": lh, "loss_added": ls, "saved": lh-ls}
            for name, v in fields.items():
                if abs(v-float(rows[key][name])) > 1e-9:
                    raise ValueError(f"Recheck discrepancy at row {key}: {name}")
            forecasts[key] = (y, hp, sp)
    print(f"Verified {len(forecasts)} rows to 1e-9 by scalar geometry and augmented least squares")
    print(f"Equal-date check H={mean(histories):.9f} added={mean(additions):.9f}")
    return forecasts


def main(root, early_rows, later_rows):
    cases = reconstruct(root)
    early = recheck(load_rows(early_rows), cases, DEV)
    late = recheck(load_rows(later_rows), cases, LATER)
    source_audit["paired"](root / "retag.csv", early, late)


if __name__ == "__main__":
    main(*(Path(p) for p in sys.argv[1:]))
