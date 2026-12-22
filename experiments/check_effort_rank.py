"""T-1285: rebuild primary matches from S160W; compare with --details on stdin."""
import sys
from bisect import bisect_right
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
import rdata


def rebuild(path):
    if sha256(path.read_bytes()).hexdigest() != "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8":
        raise ValueError("Wrong S160W release")
    raw = rdata.read_rda(path)
    table = raw["mtab"]
    times, z, n, flag = (table[c].to_numpy() for c in ("datetime", "depth_first", "fluken", "BUZZ_pres"))
    use = raw["fitBool_baseline"]
    samples = {}
    for pair in ("241a 241b", "244a 245a", "255b 255c", "259a 259b"):
        for b, a in (pair.split(), pair.split()[::-1]):
            donor, recipient = [np.flatnonzero(table.ind == "sw19_" + t) for t in (a, b)]
            for i in recipient[5:]:
                k = bisect_right(times[donor], times[i]-120)-1
                if k < 2 or not 120 <= times[i]-times[donor[k]] < 180:
                    continue
                j = donor[k]
                if not (all(use[i-5:i+1]) and min(z[i-5:i+1]) >= 100 and all(use[j-2:j+1])):
                    continue
                x = [z[i]/200, *np.diff(z[i-3:i+1])/60, *flag[i-3:i], *n[i-3:i]/5,
                     abs(z[i]-z[j])/200, z[j]/200, *np.diff(z[j-2:j+1])/60,
                     *flag[j-2:j], *n[j-2:j+1]/5]
                samples[i] = (pair, b, j, x)
    stats = []
    found = {}
    for pair in sorted({s[0] for s in samples.values()}):
        train = sorted(i for i, s in samples.items() if s[0] != pair)
        x = np.array([samples[i][3] for i in train])
        selected = sorted(i for i, s in samples.items() if s[0] == pair)
        pred = {}
        for i in selected:
            distance = np.cumsum((x-samples[i][3])**2, axis=1)
            pred[i] = [int(sum(n[np.array(train)[np.lexsort((train, d))[:40]]]))
                       for d in (distance[:, -1], distance[:, 9])]
        edges = []
        for u, v in combinations(selected, 2):
            if not 6 <= v-u <= 15 or samples[u][1] != samples[v][1]:
                continue
            gap = abs(pred[u][0]-pred[v][0])
            if gap <= 40 and flag[samples[u][2]] != flag[samples[v][2]] and all(i in pred for i in range(u, v)):
                edges.append((gap, v-u, u, v))
        errors = []
        for _, _, u, v in sorted(edges):
            if u not in pred or v not in pred:
                continue
            i, j = (u, v) if flag[samples[u][2]] else (v, u)
            p, q = pred.pop(i), pred.pop(j)
            y, pre, last = (int(n[i-h]-n[j-h]) for h in (0, 5, 1))
            diff = [Fraction(a-b, 40) for a, b in zip(p, q)]
            found[i+1] = (samples[i][1], samples[i][2]+1, j+1, samples[j][2]+1, y, *diff, pre, last)
            errors.append(y-diff[0])
        stats.append((mean(e*e for e in errors), mean((e-1)**2 for e in errors), mean(errors)))
    joint, plus, residual = map(mean, zip(*stats))
    print(len(samples), "minutes; MSE", float(joint), float(plus),
          "max saving", float(max(0, residual)**2))
    return found


if __name__ == "__main__":
    expected = rebuild(Path(sys.argv[1]))
    count = len(expected)
    for line in sys.stdin:
        if line.startswith("match ") and not line.startswith("match tag "):
            _, tag, pos, *fields = line.split()
            if expected.pop(int(pos)) != (tag, *map(Fraction, fields)):
                raise ValueError(f"Mismatch at {pos}")
    if expected:
        raise ValueError(f"Missing {len(expected)} matches")
    print(count, "matches checked")
