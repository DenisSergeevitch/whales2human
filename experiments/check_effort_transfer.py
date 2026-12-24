"""Independent reconstruction of both primary splits. Feed --details on stdin."""
import sys
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
import rdata

TRAIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
TEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"


def samples(path, training):
    if sha256(path.read_bytes()).hexdigest() != (TRAIN if training else TEST):
        raise ValueError("Wrong source version")
    raw = rdata.read_rda(path)
    tab = raw["mtab"]
    if training:
        names = tab.ind.astype(str).to_numpy()
        time, count, marks = (tab[c].to_numpy() for c in ("datetime", "fluken", "BUZZ_pres"))
        use = raw["fitBool_baseline"]
        cycles = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]
    else:
        names = tab.Tag_ID.to_numpy()
        time, count, marks = (tab[c].to_numpy() for c in ("Start_UTC", "fl_rate", "nBUZZ"))
        use = (tab.Session == "Baseline").to_numpy(dtype=bool)
        cycles = ["199a 199b 199c", "182a 182b", "186a 186b"]
    depth = tab.depth_first.to_numpy()
    valid = use & np.isfinite(depth) & np.isfinite(count) & np.isfinite(marks)
    output = {}
    for cycle in cycles:
        tags = cycle.split()
        prefix = "sw19_" if training else ("sw05_" if len(tags) == 3 else "sw17_")
        stop = {"182": 1498947480, "186": 1499314320}.get(cycle[:3], np.inf)
        for k, tag in enumerate(tags):
            donor = np.flatnonzero(names == prefix + tags[k-1])
            listener = np.flatnonzero(names == prefix + tag)
            # Start at A; look forward to the first B start >=120 s after A's start.
            future = np.searchsorted(time[listener], time[donor]+120)
            for j, slot in zip(donor[2:], future[2:], strict=True):
                if slot < 5 or slot >= len(listener):
                    continue
                i = listener[slot]
                if time[i]+60 > stop or not 120 <= time[i]-time[j] < 180:
                    continue
                if not (use[i] and np.isfinite(count[i]) and np.all(depth[i-5:i+1] >= 100)
                        and valid[i-5:i].all() and valid[j-2:j+1].all()):
                    continue
                if i in output or time[i]-time[i-5] != 300 or time[j]-time[j-2] != 120:
                    raise ValueError("Repeated target or gapped clock")
                x = [depth[i]/200, *np.diff(depth[i-3:i+1])/60,
                     *(marks[i-3:i] > 0), *count[i-3:i]/5,
                     abs(depth[i]-depth[j])/200, *np.diff(depth[j-2:j+1])/60,
                     *count[j-2:j+1]/5, *(marks[j-2:j] > 0), depth[j]/200]
                output[i] = tag, j, marks[j] > 0, x
    return output, count


def reconstruct(training, testing):
    train, y = samples(training, True)
    test, z = samples(testing, False)
    ids = np.array(sorted(train))
    x = np.array([train[i][3] for i in ids])
    predictions = {}
    for i, (_, _, _, features) in test.items():
        d = np.cumsum((x-features)**2, axis=1)
        predictions[i] = [Fraction(int(sum(y[ids[np.lexsort((ids, dist))[:40]]])), 40)
                          for dist in (d[:, -1], d[:, 9])]
    edges = []
    for u, v in combinations(sorted(test), 2):
        if not 6 <= v-u <= 15 or test[u][0] != test[v][0] or test[u][2] == test[v][2]:
            continue
        gap = abs(predictions[u][0]-predictions[v][0])
        if gap <= 1 and all(p in test for p in range(u+1, v)):
            edges.append((gap, v-u, u, v))
    matches, losses, used = {}, defaultdict(list), set()
    for _, _, u, v in sorted(edges):
        if u in used or v in used:
            continue
        used.update((u, v))
        i, j = (u, v) if test[u][2] else (v, u)
        c, h = (a-b for a, b in zip(predictions[i], predictions[j], strict=True))
        obs, pre, last = (int(z[i-t]-z[j-t]) for t in (0, 5, 1))
        tag = test[i][0]
        matches[i+1] = (tag, test[i][1]+1, j+1, test[j][1]+1, obs, c, h, pre, last)
        losses[tag[:3]].append(((obs-c)**2, (obs-c-1)**2, (obs-h)**2, pre, last, obs))
    if set(losses) != {"199", "182", "186"}:
        raise ValueError("Missing evaluation group")
    by_group = [[mean(column) for column in zip(*values, strict=True)] for values in losses.values()]
    print("training, test, contrasts:", len(train), len(test), len(matches))
    print("C F H pre last target:", *(float(mean(col)) for col in zip(*by_group, strict=True)))
    for index in (7, 8, 4):
        values = [m[index] for m in matches.values()]
        print("more/tied/fewer:", sum(v > 0 for v in values), values.count(0), sum(v < 0 for v in values))
    return matches


def compare(expected, lines):
    pending = expected.copy()
    for line in lines:
        if line.startswith("match ") and not line.startswith("match tag "):
            _, tag, pos, *fields = line.split()
            if pending.pop(int(pos), None) != (tag, *map(Fraction, fields)):
                raise ValueError(f"Extra, duplicate or wrong contrast at {pos}")
    if pending:
        raise ValueError(f"Missing {len(pending)} contrasts")
    print(len(expected), "contrasts verified")


if __name__ == "__main__":
    compare(reconstruct(Path(sys.argv[1]), Path(sys.argv[2])), sys.stdin)
