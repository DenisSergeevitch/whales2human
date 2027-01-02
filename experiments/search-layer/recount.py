"""Rebuild nominal forecast rows by timestamp lookup and fit by augmented least squares."""
from hashlib import sha256
from itertools import permutations
from math import isfinite
from pathlib import Path
from statistics import median, mean
import sys

import numpy as np
import rdata


def features(seq):
    # Newest first.
    last = seq[0]
    return [last.depth_first, last.depth_mean, last.pitch_mean, last.fl_rate,
            last.nBUZZ, last.RC_prop, last.depth_mean-seq[5].depth_mean,
            abs(last.depth_mean-seq[1].depth_mean),
            mean(s.nBUZZ for s in seq[:5]), mean(s.RC_prop for s in seq[:5])]


def complete(s):
    return s and all(isfinite(x) for x in
                     (s.depth_first, s.depth_mean, s.pitch_mean, s.fl_rate, s.nBUZZ, s.RC_prop))


def profile(values):
    if not values:
        return [0]*3
    middle = median(values)
    return [len(values), middle, median(abs(v-middle) for v in values)]


def events(frame, tags):
    data = {}
    for tag in tags:
        track = frame[frame.Tag_ID == tag]
        data[tag] = {round(s.Start_UTC*1000): s for s in track.itertuples() if s.Session == "Baseline"}
    for a, b in permutations(tags, 2):
        origin = min(data[a])
        for t, target in data[b].items():
            if not isfinite(target.RC_prop):
                continue
            u = origin + (t-100000-origin)//60000*60000
            mark = data[a].get(u)
            if not mark or not isfinite(mark.depth_mean) or mark.depth_mean < 100 or not isfinite(mark.nBUZZ):
                continue
            left = [data[a].get(u-i*60000) for i in range(1, 11)]
            right = [data[b].get(t-i*60000) for i in range(1, 14)]
            if not all(map(complete, left+right)):
                continue
            if min(left[0].RC_prop, right[0].RC_prop) <= 0 or right[0].depth_mean < 100:
                continue
            pools = [[s.depth_mean for s in seq if s.nBUZZ > 0 and s.depth_mean >= 100]
                     for seq in (left, right[3:])]
            joint = pools[0]+pools[1]
            z, w = mark.depth_mean, right[0].depth_mean
            gaps = [abs(d-median(joint)) for d in (z, w)] if joint else [0, 0]
            x = features(right)+features(left)+[z, abs(w-z)]
            for depths in [*pools, joint]:
                x += profile(depths)
            yield x+gaps, target.RC_prop, mark.nBUZZ > 0, left[4].nBUZZ > 0, all(pools)


def sample(frame, prefix, ids):
    return [np.asarray(c, float) for c in zip(*events(frame, [prefix+i for i in ids]))]


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
frame = rdata.read_rda(path)["mtab"]
x, y, *_ = sample(frame, "sw05_199", "abc")
print("training", len(y))
center = x.mean(axis=0)
scale = np.where(x.std(axis=0) > 0, x.std(axis=0), 1)
matrix = np.vstack(((x-center)/scale, np.sqrt(20)*np.eye(33)))
coeff = np.linalg.lstsq(matrix, np.r_[y-y.mean(), np.zeros(33)], rcond=None)[0]
for prefix in ["sw17_182", "sw17_186"]:
    z, observed, mark, earlier, both = sample(frame, prefix, "ab")
    p = np.clip(y.mean()+((z-center)/scale)@coeff, 0, 60)
    for mask in [both >= 0, both == 1]:
        print(prefix, mask.sum(), int(mark[mask].sum()),
              [round(float(np.mean((np.maximum(p-adjust, 0)-observed)[mask]**2)), 6)
               for adjust in (0, mark, earlier)])
