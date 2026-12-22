"""Independent shape-control check using original verified event locators.

First reproduce and independently check tempo_forecast.py's manifest in the same mode.
Rebuild all features from pinned raw rows, score with NumPy augmented least squares.
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--original-events", type=Path, required=True)
    parser.add_argument("--shape-events", type=Path, required=True)
    args = parser.parse_args()
    assert hashlib.sha256(args.dialogues.read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    raw = dict(enumerate(read(args.dialogues), 2))
    orig = {int(r["target"]): r for r in read(args.original_events)}
    new = {int(r["target"]): r for r in read(args.shape_events)}
    assert len(orig) == len(new) and orig.keys() == new.keys()
    onsets = defaultdict(list)
    for r in raw.values():
        onsets[r["REC"]].append(float(r["TsTo"]))
    x, y, ds, loc = [], [], [], []
    for target, r in orig.items():
        s = new[target]
        keys = ("date", "rec", "cue", "target", "prior0", "prior1", "prior_other")
        assert all(r[k] == s[k] for k in keys)
        loc.append(target)
        ds.append(r["date"])
        ids = [int(r[k]) for k in ("prior0", "prior1", "prior_other", "cue")] + [target]
        calls = [raw[i] for i in ids]
        gaps = np.array([[float(c[f"ICI{j}"]) for j in range(1, 5)] for c in calls])
        spans = gaps.sum(axis=1)
        t = np.array([float(c["TsTo"]) for c in calls])
        flags = (np.ptp(gaps[:4], axis=1) <= .5 * gaps[:4].min(axis=1)).astype(int)
        ref_flags = [int(s[k]) for k in ("old_own_regular", "last_own_regular",
                                       "old_other_regular", "cue_regular")]
        assert list(flags) == ref_flags
        fifth = t[3] + spans[3]
        count = sum(t[3]-30 <= start < t[3] for start in onsets[r["rec"]])
        x.append(np.r_[np.log(spans[[1, 0, 2]]),
                       np.log1p([fifth-t[1], t[1]-t[0], fifth-t[2], count]),
                       flags, np.log(spans[3])])
        y.append(np.log(spans[4]))
        assert abs(t[4]-fifth-float(s["margin"])) < 1e-9
        assert abs(y[-1]-float(s["y"])) < 1e-9
        assert abs(x[-1][0]-float(s["persistence"])) < 1e-9
    x, y, ds = np.array(x), np.array(y), np.array(ds)
    # Independently reconstruct the chronological, shape-preserving shift.
    groups = defaultdict(list)
    for target in loc:
        s = new[target]
        groups[(s["rec"], s["cue_regular"])].append(target)
    shifts = {}
    for g in groups.values():
        g.sort(key=lambda key: float(raw[int(new[key]["cue"])]["TsTo"]))
        if len(g) > 1:
            shifts.update(zip(g, g[1:]+g[:1]))
    errors = defaultdict(list)
    for day in sorted(set(ds)):
        train, test = ds != day, ds == day
        for cols, name in ((11, "baseline"), (12, "enhanced")):
            xt, yt = x[train, :cols], y[train]
            center, scale = xt.mean(axis=0), xt.std(axis=0)
            scale[scale == 0] = 1
            z = (xt-center)/scale
            coef, *_ = np.linalg.lstsq(np.vstack([z, np.eye(cols)]),
                                       np.r_[yt-yt.mean(), np.zeros(cols)], rcond=None)
            if name == "enhanced":
                print(day, "independent added slope", f"{coef[-1]:+.6f}")
            for i in np.flatnonzero(test):
                key = loc[i]
                pred = yt.mean() + ((x[i, :cols]-center)/scale) @ coef
                assert abs(pred-float(new[key][name])) < 1e-9
                errors[(day, name)].append((pred-y[i])**2)
                if name != "enhanced":
                    continue
                if key not in shifts:
                    assert new[key]["decoy_cue"] == "" and new[key]["decoy"] == ""
                    continue
                other = shifts[key]
                assert new[key]["decoy_cue"] == new[other]["cue"]
                decoy = x[i].copy()
                decoy[-1] = x[loc.index(other), -1]
                dp = yt.mean() + ((decoy-center)/scale) @ coef
                assert abs(dp-float(new[key]["decoy"])) < 1e-9
    for name in ("baseline", "enhanced"):
        print(name, f"{np.sqrt(np.mean([np.mean(errors[(d, name)]) for d in sorted(set(ds))])):.6f}")
    print(f"Verified {len(loc)} paired source locators, all flags and both held-date predictions; "
          f"{len(shifts)} shape-preserving rotated predictions agree to 1e-9.")


if __name__ == "__main__":
    main()
