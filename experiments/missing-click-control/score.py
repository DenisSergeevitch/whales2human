"""T-3845. Rebuild the old pairs first, then evaluate the hidden-centre comparison."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import hashlib
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import DEPLOYMENTS, verify
from windows import Device, matches, nearest, pair, read_times


def split(pool):
    double = pool.width / pool.h > 1.5  # two disjoint ratio bands already applied
    return pool[double], pool[~double]


def replay(times, directory):
    cuts = Counter()
    expected, problems = {}, []
    counts = np.zeros(7, dtype=int)
    for tag in DEPLOYMENTS:
        device = Device(directory, tag)
        doubles, normal = split(device.candidates(times[tag], cuts))
        pairs = pair(doubles, normal, device.p)
        fixed = pair(doubles, normal, device.fixed)
        expected[tag] = [(d.key, n.key) for d, n in pairs]
        if expected[tag] != [(d.key, n.key) for d, n in fixed]:
            problems.append(tag)
        idx = np.array([(d.i, n.i) for d, n in pairs], dtype=int).reshape(-1, 2)
        counts += np.array([len(doubles), len(normal), len(pairs),
                            *device.peak(idx).sum(0), *device.peak(idx - 30).sum(0)])
        print(tag, "D N matched", len(doubles), len(normal), len(pairs))
    print("original cuts", {k: int(v) for k, v in cuts.items()}, "edge gaps", 6 * len(times))
    print("D N matched Dpeak Npeak Dearly Nearly", *counts)
    print("repaired depth changed original pairs", problems)
    if list(counts) != [57, 258984, 54, 22, 16, 15, 17]:
        raise ValueError("T-1889 replay failed. Stop here.")
    return expected


def compare(tag, device, pairs, normal, hidden, p, log):
    """Retain the D as the unit. Many compatible H do not multiply its weight."""
    y = device.peak
    rows, selections = [], []
    for d, n in pairs:
        h = matches(d, hidden, p, hidden=True)
        b = matches(d, normal, p)
        selections.append((tag, int(d.key), int(n.key), h.key.tolist(), b.key.tolist()))
        if not len(h):
            log["lost"].append((tag, int(d.key)))
            continue
        near = nearest(d, h)
        q1 = np.floor(10 * (h.t - h.width / 4)).astype(int)
        q3 = np.floor(10 * (h.t + h.width / 4)).astype(int)
        f = y(q1) + y(q3)
        rows.append((tag[5:8], [y(d.i), y(n.i), y(h.i).mean(), f.mean()/2, y(b.i).mean(),
                                y(near.i), y(d.i - 30), y(h.i - 30).mean(),
                                y(d.i - 1), y(h.i - 1).mean(), y(d.i + 1), y(h.i + 1).mean()]))
        data = (d.key, n.key, y(d.i), y(n.i), len(h), y(h.i).sum(), f.sum(), len(b),
                y(b.i).sum(), near.key, y(near.i), y(d.i - 30), y(h.i - 30).sum(),
                y(d.i - 1), y(h.i - 1).sum(), y(d.i + 1), y(h.i + 1).sum())
        log["lines"].append(tag[5:] + " " + " ".join(map(str, data)))
        log["H"].extend((tag, int(k)) for k in h.key)
        log["B"].extend((tag, int(k)) for k in b.key)
        log["sizes"].append(len(h))
        log["error"].extend(h.error)
        log["width"].extend(abs(h.width - d.width))
        log["pace"].extend(abs(h.h - d.h))
    return rows, selections


def contrasts(values):
    d, n, h, f, b, near, past, ref, left, hl, right, hr = np.asarray(values).T
    return np.array([d - n, d - h, h - f, f - b, b - n, d - near, past - ref,
                     left - hl, right - hr]).T


def report(rows, cutoff=1):
    bydate = defaultdict(list)
    for day, obs in rows:
        bydate[day].append(obs)
    groups = defaultdict(list)
    print("minimum cases/date", cutoff)
    print("date n D N H F B nearest D-3s H-3s D-1 H-1 D+1 H+1")
    for day, values in bydate.items():
        if len(values) >= cutoff:
            means = np.mean(values, axis=0)
            print(day, len(values), fmt(means))
            groups[{"091": "090", "100": "097"}.get(day, day)].append(means)
    if len(groups) < 2:
        print("Too few groups")
        return
    selected = [x for day, x in rows if len(bydate[day]) >= cutoff]
    g = np.array([np.mean(block, axis=0) for block in groups.values()])
    print("pooled", len(selected), fmt(np.mean(selected, axis=0)))
    print("group", len(g), fmt(g.mean(axis=0)))
    print("contrasts    D-N D-H H-F F-B B-N D-near earlier earlier_sample later_sample")
    diffs = contrasts(g)
    print("pooled", fmt(contrasts(np.mean(selected, axis=0))))
    print("equal", fmt(diffs.mean(axis=0)))
    for i, key in enumerate(groups):
        print("omit", key, fmt(np.delete(diffs, i, 0).mean(axis=0)))
    adv = diffs[:, 1]
    ge = sum(np.mean(adv * signs) >= adv.mean() - 1e-12
             for signs in product([-1, 1], repeat=len(g)))
    print("signs at least observed", ge, "/", 2**len(g))


def fmt(x):
    return " ".join(f"{z:.6f}" for z in x)


def main(clicks, directory):
    verify(clicks, directory)
    times = read_times(clicks)
    wanted = replay(times, directory)
    cuts, stats = Counter(), defaultdict(list)
    rows, fixed_rows, keys = [], [], []
    differences = []
    for tag in DEPLOYMENTS:
        device = Device(directory, tag)
        doubles, normal = split(device.candidates(times[tag], Counter()))
        hidden = device.candidates(times[tag], cuts, hide=True)
        cuts["accepted"] += len(hidden)
        pairs = pair(doubles, normal, device.p)
        if [(d.key, n.key) for d, n in pairs] != wanted[tag]:
            raise ValueError(tag)
        current, keep = compare(tag, device, pairs, normal, hidden, device.p, stats)
        repaired, alternative = compare(tag, device, pair(doubles, normal, device.fixed),
                                        normal, hidden, device.fixed, defaultdict(list))
        if keep != alternative:
            differences.append(tag)
        rows.extend(current)
        fixed_rows.extend(repaired)
        keys.extend(keep)
    print("H cuts", {k: int(v) for k, v in cuts.items()})
    print("no H", stats["lost"])
    print("tag D N yD yN #H sumH sumF(2H) #B sumB nearH yNear yD-3s sumH-3s yD-1 sumH-1 yD+1 sumH+1")
    print(*stats["lines"], sep="\n")
    print("selection sha256", hashlib.sha256(repr(keys).encode()).hexdigest())
    print("case sha256", hashlib.sha256("\n".join(stats["lines"]).encode()).hexdigest())
    for name in ["H", "B"]:
        c = Counter(stats[name])
        print(name, "matches/unique/reused/most uses",
              c.total(), len(c), sum(k > 1 for k in c.values()), max(c.values(), default=0))
    for name in ["sizes", "error", "width", "pace"]:
        if stats[name]:
            print(name, "min median max", fmt(np.percentile(stats[name], [0, 50, 100])))
    report(rows)
    report(rows, 5)
    print("changed selections after depth repair", differences)
    if differences or rows != fixed_rows:
        report(fixed_rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
