"""Four-minute allocation of strokes after a marked feeding buzz."""
import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata
from scipy.spatial.distance import cdist

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]


@dataclass
class Case:
    group: str
    tag: str
    row: str
    minute: int
    features: list
    mark: bool
    stale: bool
    earlier: bool
    target: float


def extract(m, a, b, group):
    def grid(tag):
        subset = m[m.ind == "sw19_"+tag].sort_values("datetime")
        t = np.rint(subset.datetime.to_numpy(float)*10).astype(np.int64)
        assert np.all(np.diff(t) == 600)
        columns = ["depth_first", "fluken", "BUZZ_pres", "baseline"]
        return t, subset[columns].to_numpy(dtype=float, na_value=np.nan), list(subset.index)

    s, A, _ = grid(a)
    t, B, rows = grid(b)
    out, reasons = [], Counter()
    for i, time in enumerate(t):
        j = bisect_right(s, time)-1
        if i < 4 or j < 4 or time-s[j] >= 600:
            reasons["edge"] += 1
            continue
        left, right = A[j-4:j], B[i-4:i]
        if (not np.all(A[j-4:j+1, 3] == 1) or not np.all(B[i-4:i+1, 3] == 1)
                or not np.isfinite(left).all() or not np.isfinite(right).all()
                or not np.isfinite([A[j, 0], B[i, 0]]).all()):
            reasons["baseline/history"] += 1
            continue
        if min(A[j, 0], B[i, 0]) < 100:
            reasons["shallow"] += 1
            continue
        f = [A[j, 0]/500, B[i, 0]/500, (A[j, 0]-left[0, 0])/200,
             (B[i, 0]-right[0, 0])/200, *right[:, 1]/5, *right[:, 2], left[:, 1].sum()/20]
        target = B[i:i+4]
        if len(target) < 4 or not np.all(target[:, 3] == 1) or not np.isfinite(target[:, 1]).all():
            reasons["follow-up"] += 1
            continue
        if not target[:, 1].sum():
            reasons["zero"] += 1
            continue
        out.append(Case(group, b, str(rows[i]), i, f, bool(left[2, 2]), bool(left[0, 2]),
                        right[:2, 1].sum() > right[2:, 1].sum(),
                        target[:2, 1].sum()/target[:, 1].sum()))
    print(b, len(B), dict(reasons), "used", len(out))
    return out


def summarize(label, losses):
    if not len(losses):
        print(label, "empty")
        return
    value = np.mean(losses, axis=0)
    print(label, len(losses), np.round(value, 7), "gain", round(value[0]-value[1], 7))
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rdata", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    if sha256(args.rdata.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W")
    data = rdata.read_rda(args.rdata)
    m = data["mtab"]
    m["baseline"] = data["fitBool_baseline"]
    cases = []
    for x, y in PAIRS:
        for a, b in [(y, x), (x, y)]:
            cases.extend(extract(m, a, b, x))
    folds, separated = [], []
    print("MAE order: base cue always older")
    for x, _ in PAIRS:
        train = [r for r in cases if r.group != x]  # B tag then row
        test = [r for r in cases if r.group == x]
        if len(train) < 25 or not test:
            raise ValueError("insufficient training or test histories")
        distances = cdist([r.features for r in test], [r.features for r in train], "cityblock")
        ids = np.argsort(distances, axis=1, kind="stable")[:, :25]
        forecast = np.array([r.target for r in train])[ids].mean(axis=1)
        errors, spaced, last = [], [], {}
        for r, pred in zip(test, forecast):
            estimates = np.minimum(1, pred+.04*np.array([0, r.mark, 1, r.stale]))
            losses = abs(estimates-r.target)
            errors.append(losses)
            if r.minute >= last.get(r.tag, -8)+8:
                spaced.append(losses)
                last[r.tag] = r.minute
            if args.details:
                print("trial", r.tag, r.row, int(r.mark), round(r.target, 6), *np.round(estimates, 6))
        errors = np.array(errors)
        folds.append(summarize(x, errors))
        separated.append(summarize("spaced", spaced))
        summarize("marked", errors[[r.mark for r in test]])
        for flag in [False, True]:
            summarize(f"prior above half {flag}", errors[[r.earlier == flag for r in test]])
        gain = errors[:, 0]-errors[:, 1]
        for i in [gain.argmin(), gain.argmax()]:
            print("extreme", test[i].tag, test[i].row, test[i].target, forecast[i], gain[i])
    summarize("pairs", folds)
    summarize("pairs spaced", separated)
    print("omit one", [round(np.mean([v[0]-v[1] for j, v in enumerate(folds) if j != i]), 7)
                       for i in range(len(folds))])


if __name__ == "__main__":
    main()
