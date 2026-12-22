"""T-199. Compare simultaneous recipients of one candidate feeding signal."""
import csv
import hashlib
import io
import sys
from bisect import bisect_right
from collections import Counter
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np
from PIL import Image
from pypdf import PdfReader


def norway(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"):
        raise ValueError("Expected S23")
    starts = dict(a=47147, b=52995, c=61032)
    tags = {k: {} for k in starts}
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            k = r["tagid"].removeprefix("sw05_199")
            if k not in tags:
                continue
            t = starts[k]+round(float(r["sfromtot"]))
            if t <= starts["b"]+48600:
                assert t not in tags[k] and r["buzz"] in ("0", "1")
                tags[k][t] = float(r["depth"]), int(r["buzz"]), i
    return tags


def cases(tags, k, shift=0, guard=False):
    a = tags[k]
    clocks = {j: sorted(v) for j, v in tags.items() if j != k}
    counts = Counter()
    for t in sorted(a):
        s = t-120-shift*60
        if not all(x in a for x in (s, t-120, t-60)):
            counts["source"] += 1
            continue
        z = (a[t-120][0]+a[t-60][0])/2
        if not isfinite(z) or z < 50:
            counts["layer"] += 1
            continue
        peers = []
        for j, clock in clocks.items():
            b = tags[j]
            index = bisect_right(clock, t)-1
            if index < 0 or clock[index] <= t-60:
                counts["overlap"] += 1
                break
            u = clock[index]
            if not isfinite(b[u][0]) or b[u][0] < 50:
                counts["shallow"] += 1
                break
            if not all(x in b and isfinite(b[x][0]) for x in (u-120, u-60)):
                counts["history"] += 1
                break
            if not all(x in b and isfinite(b[x][0]) for x in (u+60, u+120)):
                counts["follow"] += 1
                break
            old, now, future = (b[x][0] for x in (u-120, u, u+120))
            gap = abs(now-z)
            projection = max(0, now+(now-old)/2)
            peers.append((gap, j, b[u][2], abs(old-z)-gap,
                          gap-abs(projection-z), gap-abs(future-z)))
        if len(peers) != 2:
            continue
        near, far = sorted(peers)
        if far[0]-near[0] < 20:
            counts["tie"] += 1
            continue
        if guard and near[3] > far[3]:
            continue
        counts["used"] += 1
        yield (k, a[s][2], *near[1:3], *far[1:3], a[s][1],
               near[4]-far[4], near[5]-far[5])
    if not shift and not guard:
        print(k, len(a), counts)


def rotation_audit(tags, groups):
    """Keep the same rows. This time include the identity shift in both means."""
    shifts, savings = [], {}
    for k, rows in groups.items():
        by_id = {loc: t for t, (_, _, loc) in tags[k].items()}
        cells = []
        for row in rows:
            s = by_id[row[1]]
            change = tags[k][s+60][0]-tags[k][s][0]
            phase = -1 if change < -30 else int(change > 30)
            cells.append((row[2], phase, row[-2] > 0))
        counts = Counter(cells)
        marked = Counter(c for c, r in zip(cells, rows) if r[-3])
        mixed = {c for c in counts if 0 < marked[c] < counts[c]}
        # Every eligible mark occupies each position once over a complete cycle.
        flags, pred, target = np.array([r[-3:] for r in rows]).T
        penalty = abs(pred+10-target)-abs(pred-target)
        costs = np.array([np.roll(flags, i) @ penalty for i in range(len(rows))])
        shifts.append(costs-costs[0])
        context = np.array([marked[c]/counts[c] for c in cells]) @ penalty
        savings[k] = context-costs[0]
        print("cells", k, len(mixed), len(counts), sum(counts[c] for c in mixed),
              sum(marked[c] for c in mixed), "residual", savings[k]/len(rows))

    n = sum(map(len, shifts))
    gap = sum(map(np.mean, shifts))/n
    residual = sum(savings.values())/n
    joint = np.add.outer(np.add.outer(*shifts[:2]), shifts[2])/n
    print("as good or better", np.count_nonzero(joint <= 1e-9), joint.size)
    print("source gap, control change, residual", gap, gap-residual, residual)
    for k, amount in savings.items():
        print("omit", k, (sum(savings.values())-amount)/(n-len(groups[k])))


def evaluate(tags, shift=0, guard=False):
    pooled, groups = [], {}
    for k in tags:
        trials = list(cases(tags, k, shift, guard))
        groups[k] = trials
        positives = sum(r[-3] for r in trials)
        for row in trials:
            flag, pred, target = row[-3:]
            base = abs(pred-target)
            always = abs(pred+10-target)
            actual = always if flag else base
            # All other eligible flags appear exactly once at this position.
            rotated = (base+(always-base)*(positives-flag)/(len(trials)-1)
                       if len(trials)>1 else float("nan"))
            pooled.append((k, flag, base, actual, always, rotated))
            if "--rows" in sys.argv and not shift and not guard:
                print("row", *row, base-actual)

    def report(label, rows):
        if not rows:
            print(label, "empty")
            return
        print(label, len(rows), sum(r[1] for r in rows),
              *(round(mean(col), 5) for col in list(zip(*rows))[2:]),
              Counter("win" if b > a else "loss" if b < a else "tie"
                      for _, flag, b, a, _, _ in rows if flag))

    report((shift, guard), pooled)
    if not shift and not guard:
        for k in tags:
            report(k, [r for r in pooled if r[0] == k])
            report("omit-"+k, [r for r in pooled if r[0] != k])

    if not shift and not guard and "--audit" in sys.argv:
        rotation_audit(tags, groups)


def gulf_pixels(path, threshold=31):
    """Keep the original depth and symbol columns available for timing checks."""
    if path.suffix.lower() == ".pdf":
        page = PdfReader(path).pages[127]
        data = page["/Resources"]["/XObject"]["/Im12"].get_data()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != (
            "9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528"):
        raise ValueError("Expected S174G Figure 5.7.6")
    image = Image.open(io.BytesIO(data))
    ink = np.asarray(image.convert("L")) < 45
    # Recover the isolated template directly from the plot. Geometry from #174.
    template = ink[164:176, 247:262]
    assert template.sum() == 37
    windows = np.lib.stride_tricks.sliding_window_view(ink, template.shape)
    hits = np.einsum("ijkl,kl->ij", windows, template.astype("uint8"))
    rgb = np.asarray(image, dtype=int)
    red, green, blue = np.moveaxis(rgb, -1, 0)
    trace = (np.ptp(rgb, axis=-1)>55) & (green <= np.maximum(red, blue)+55)
    for name, origin, left, right in (("top", 68, 156, 1085), ("mid", 334, 174, 1085),
                                      ("low", 600, 278, 1082)):
        band = hits[origin+14:origin+179, left-7:right-6]
        cols = np.flatnonzero(band.max(axis=0) >= threshold)+left
        depth = {}
        for x in range(left, right+1):
            dark = np.flatnonzero(trace[origin-2:origin+185, x])
            depth[x] = float(4*(np.median(dark)-2)) if dark.size else float("nan")
        yield name, depth, cols


def sample_gulf(pixels, second=0):
    """Apply one grid origin to marks and depths on all three panels."""
    # 717 columns in 240 minutes = 4800/239 seconds per column.
    # Keep marks on a bin boundary in the later bin, even for fractional origins.
    s, d = second.numerator, second.denominator
    for name, depth, cols in pixels:
        minute = set(660+((cols-249)*4800*d-s*239)//(239*60*d))
        rows = {}
        for t in range(600, 960):
            x = round(249+((t-660)*60+second)*239/4800)
            if x in depth:
                rows[t*60+second] = depth[x], int(t in minute), t
        yield name, rows, cols, minute


def gulf_panels(path, threshold=31):
    return sample_gulf(gulf_pixels(path, threshold))


def gulf(path, threshold=31):
    result = {}
    for name, rows, cols, minute in gulf_panels(path, threshold):
        print(name, "columns", len(cols), "minutes", len(minute), "samples", len(rows))
        result[name] = rows
    return result


if __name__ == "__main__":
    for region, tags in (("Norway", norway(Path(sys.argv[1]))),
                         ("Gulf", gulf(Path(sys.argv[2])))):
        print(region)
        evaluate(tags)
        evaluate(tags, guard=True)
        for shift in (-1, 1):
            evaluate(tags, shift)
    print("Gulf strict")
    evaluate(gulf(Path(sys.argv[2]), 36))
