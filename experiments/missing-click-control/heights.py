"""What makes a peak high relative to its two reference windows?"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import hashlib
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import compare, fmt, split
from inputs import DEPLOYMENTS, verify
from windows import Device, matches, pair, read_times

LAGS = np.r_[-10:11, -30]


def exchange(c, r, h, s):
    """Compare D centre / D reference, D / H, H / D, H / H, then swap effects."""
    dd, dh, hd, hh = [float(np.mean(z)) for z in (c > r, c > s, h > r, h > s)]
    centre = ((dh - hh) + (dd - hd)) / 2
    return [dd, dh, hd, hh, centre, dd - hh - centre, dd - hh]


def measure(v, i, k):
    d, h = v[i + LAGS], v[k[:, None] + LAGS]
    ranks = ((d > h) + .5 * (d == h)).mean(0)
    local = ranks[10] - (ranks[0] + ranks[20]) / 2
    parts = exchange(d[10], max(d[0], d[20]), h[:, 10], np.maximum(h[:, 0], h[:, 20]))
    return np.r_[ranks[10], ranks[0], ranks[20], ranks[-1], local, parts, ranks[:-1]]


def cases(clicks, directory):
    verify(clicks, directory)
    t = read_times(clicks)
    keys, values, log = [], [], defaultdict(list)
    for tag in DEPLOYMENTS:
        device = Device(directory, tag)
        ds, ns = split(device.candidates(t[tag], Counter()))
        hs = device.candidates(t[tag], Counter(), hide=True)
        pairs = pair(ds, ns, device.p)
        _, ids = compare(tag, device, pairs, ns, hs, device.p, log)
        keys.extend(ids)
        cluster, previous = 0, -np.inf
        for d, _ in pairs:
            controls = matches(d, hs, device.p, hidden=True)
            if not len(controls):
                continue
            if d.t - previous > 360:
                cluster += 1
            previous = d.t
            values.append((tag[5:8], (tag, cluster), measure(device.rough, d.i, controls.i)))
    check = Path(__file__).with_name("check.txt").read_text(encoding="utf-8").splitlines()
    for label, item in [("selection", repr(keys)), ("case", "\n".join(log["lines"]))]:
        if label + " sha256 " + hashlib.sha256(item.encode()).hexdigest() not in check:
            raise ValueError(label)
    if (len(values), len(log["H"])) != (53, 3217):
        raise ValueError("case count")
    return values


def show(values):
    bydate = defaultdict(list)
    clusters = defaultdict(list)
    for day, event, obs in values:
        bydate[day].append(obs)
        clusters[event].append(obs)
    groups = {"091": "090", "100": "097"}

    def grouped(table):
        out = defaultdict(list)
        for day, items in table.items():
            out[groups.get(day, day)].append(np.mean(items, axis=0))
        return list(out), np.array([np.mean(block, axis=0) for block in out.values()])

    keys, g = grouped(bydate)
    if len(bydate) != 11 or len(g) != 9 or abs(g[:, 11].mean() - .165793144) > 1e-9:
        raise ValueError("changed first score")
    print("day n R0 R-10 R+10 R-30 L DD DH HD HH C S D-H")
    for day, items in bydate.items():
        print(day, len(items), fmt(np.mean(items, axis=0)[:12]))
    print("pooled", len(values), fmt(np.mean([x for _, _, x in values], axis=0)[:12]))
    print("groups", len(g), fmt(g.mean(axis=0)[:12]))
    for j, key in enumerate(keys):
        print("omit", key, fmt(np.delete(g, j, 0).mean(axis=0)[:12]))
    for test, delta in [("R0-.5", g[:, 0] - .5), ("L", g[:, 4])]:
        ge = sum(np.mean(delta * sign) >= delta.mean() - 1e-12
                 for sign in product([-1, 1], repeat=len(g)))
        print(test, "signs at least observed", ge, "/", 2**len(g))
    collapsed = defaultdict(list)
    for (tag, _), items in clusters.items():
        collapsed[tag[5:8]].append(np.mean(items, axis=0))
    print("clusters by size", dict(sorted(Counter(map(len, clusters.values())).items())))
    for label, table in [
            ("clusters", collapsed),
            ("at_least_5", {k: v for k, v in bydate.items() if len(v) >= 5}),
            ("omit_085_097", {k: v for k, v in bydate.items() if k not in ("085", "097")})]:
        _, result = grouped(table)
        print(label, sum(map(len, table.values())), len(result), "groups", fmt(result.mean(0)[:12]))
    print("R at offsets -10 to 10 samples", fmt(g.mean(0)[12:]))


if __name__ == "__main__":
    # Same unit peak excess. In the first example only the centre changes,
    # in the second only the two flanks change.
    for inputs, want in [((3, 2, 1, 2), [1, 0, 1]), ((2, 1, 2, 3), [0, 1, 1])]:
        parts = exchange(*inputs)
        if parts[-3:] != want:
            raise ValueError("synthetic example")
        print("D centre/ref H centre/ref", *inputs, "C S D-H", *parts[-3:])
    show(cases(*sys.argv[1:]))
