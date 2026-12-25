"""Forecast mean depth relative to a straight path between minute edges."""
import argparse
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"


def grid(m, tag):
    sub = m[m.Tag_ID == "sw17_"+tag].sort_values("Start_UTC")
    t = np.rint(sub.Start_UTC.to_numpy(float)*10).astype(np.int64)
    assert np.all(np.diff(t) == 600)
    fields = ["depth_first", "depth_mean", "nBUZZ"]
    return (t, sub[fields].to_numpy(float, na_value=np.nan),
            (sub.Session == "Baseline").to_numpy(bool), list(sub.index))


def trials(m, a, b, details):
    s, A, eligible_a, _ = grid(m, a)
    t, B, eligible_b, ids = grid(m, b)
    first = next(time for time in t if time >= s[0])
    out, counts = [], Counter()
    last = -6
    for i, time in enumerate(t):
        j = bisect_right(s, time)-1
        if i < 4 or j < 4 or time-s[j] >= 600:
            counts["edge"] += 1
            continue
        if (not np.all(eligible_a[j-4:j+1]) or not np.all(eligible_b[i-4:i+1])
                or not np.isfinite(A[j-4:j, [0, 2]]).all()
                or not np.isfinite(B[i-4:i]).all() or not np.isfinite([B[i, 0], A[j, 0]]).all()):
            counts["history"] += 1
            continue
        if min(A[j, 0], B[i, 0]) < 100:
            counts["shallow"] += 1
            continue
        delta = B[i, 0]-B[i-1, 0]
        if abs(delta) < 20:
            counts["slow"] += 1
            continue
        if (i+1 >= len(B) or not eligible_b[i+1]
                or not np.isfinite([B[i, 1], B[i+1, 0]]).all()):
            counts["follow-up"] += 1
            continue

        def departure(k):
            return np.sign(delta)*(B[k, 1]-(B[k, 0]+B[k+1, 0])/2)

        base = departure(i-1)/2
        cue = A[j-2, 2] > 0
        old = A[j-4, 2] > 0
        answers = np.array([base, base+2*cue, 0, base+2, base+2*old])
        y = departure(i)
        spaced = i-last >= 6
        if spaced:
            last = i
        own = any(B[i-4:i, 2] > 0)
        out.append([cue, own, spaced, (time-first)//36000, *abs(answers-y)])
        if details:
            print(b, ids[i], "mark", int(cue), "outcome", round(y, 5), "forecasts", np.round(answers, 5))
    print(b, len(t), dict(counts), "used", len(out))
    return out


def show(label, x):
    if len(x):
        v = x[:, 4:].mean(axis=0)
        print(label, len(x), np.round(v, 6), "gain", round(v[0]-v[1], 6))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rdata", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    if sha256(args.rdata.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S148M")
    m = rdata.read_rda(args.rdata)["mtab"]
    print("MAE in m: half previous, cue, zero, always, older")
    for pair in ["182", "186"]:
        a, b = pair+"a", pair+"b"
        x = np.array(trials(m, b, a, args.details)+trials(m, a, b, args.details))
        show(pair, x)
        show("marked", x[x[:, 0] == 1])
        show("spaced", x[x[:, 2] == 1])
        for own in [0, 1]:
            show(f"B mark={own}", x[x[:, 1] == own])
        gain = x[:, 4]-x[:, 5]
        omitted = [gain[x[:, 3] != h].mean() for h in set(x[:, 3])]
        print("block deletions n, min/max", len(omitted), min(omitted), max(omitted))
        print("improved, worsened", (gain > 0).sum(), (gain < 0).sum())


if __name__ == "__main__":
    main()
