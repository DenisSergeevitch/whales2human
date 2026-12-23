"""Case checks for W03. Use original marks and the two S04 mono recordings."""
import argparse
import csv
import sys
from bisect import bisect_left
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inside_opening import DEV, MS, files, ns, read


def gaps(train):
    return [y-x for x, y in pairwise(train)]


TICK = 3 * MS  # 1/3 nanosecond ticks per ms. Exact for S01 and 60 kHz.


def split(t, pad):
    # Necessary conditions. Each interval and each two-interval span has
    # at most twice the single-mark uncertainty, including the ratio test.
    x, y, u, v = gaps(t)
    return (all(200*TICK-pad <= z <= 320*TICK+pad for z in (x, y))
            and all(100*TICK-pad <= z <= 200*TICK+pad for z in (u, v))
            and 5 * (x+y+pad) >= 7 * (u+v-pad))


def partitions(times):
    tick = TICK
    fits, after, delays = [0, 0], [0, 0], []
    for indices in combinations(range(1, 10), 4):
        first = [times[0]] + [times[i] for i in indices]
        other = [times[i] for i in range(1, 10) if i not in indices]
        lag = [b-a for a, b in zip(first, other)]
        delays.append(max(lag) - min(lag))
        for i, pad in enumerate((0, 4)):
            if split(first, pad*tick) and split(other, pad*tick):
                if not i:
                    print("fit", "".join("A" if t in first else "B" for t in times),
                          "A2-B1 ms", round((first[1]-other[0])/tick, 5))
                fits[i] += 1
                after[i] += other[0] >= first[1] - pad*tick
    print(len(delays), "partitions, both split / B1 possibly after A2",
          list(zip(fits, after)), f"fixed-echo min spread {min(delays)/tick:.4f} ms")


def challenge(tag, a, b, prior, prior_a):
    tick = TICK
    times = sorted(a + b)
    if len(a) != 5 or len(b) != 5 or min(gaps(times)) <= 4*tick:
        raise ValueError("Check count or uncertain arrival order")
    elapsed = a[1] - b[0]
    old = gaps(prior)[:4]
    print(tag, "lag A2-B1 oldB old-budget max-budget until-B2 (ms)",
          *(round(x / tick, 5) for x in (b[0]-a[0], elapsed, old[0],
                                         old[0]-elapsed, max(old)-elapsed, b[1]-a[1])))
    for label, train in (("A", prior_a), ("B", prior)):
        g = gaps(train)[:4]
        print("previous", label, "regular", len(g) == 4 and 360*tick <= sum(g) <= 600*tick
              and 2*max(g) <= 3*min(g))
    print("split", split(a, 0), split(b, 0))
    print("if previous roles swapped, B budget ms", (gaps(prior_a)[0]-elapsed)/tick)
    partitions(times)


def march(root):
    recs, _ = read(root, DEV)
    rows = {c.row: c for calls in recs for c in calls}
    for i in (1784, 1917):
        a, b = rows[i], rows[i+1]
        q = max((c for c in rows.values() if c.rec == a.rec and c.role == b.role
                 and c.start < a.start), key=lambda c: c.start)
        p = max((c for c in rows.values() if c.rec == a.rec and c.role == a.role
                 and c.start < a.start), key=lambda c: c.start)
        challenge((a.row, b.row, q.row), *([t*3 for t in c.times] for c in (a, b, q, p)))
    # Search even inside a longer retagged row. Keep all candidate matches.
    _, source = next(files(root, {"S19A"}))
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for j, r in enumerate(csv.DictReader(stream), 2):
            if r["Tag"] != "sw085a":
                continue
            ds = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            marks = list(accumulate(ds, initial=ns(r["TsTo"])))
            for i in (1779, 1783, 1784, 1785, 1915, 1916, 1917, 1918):
                c = rows[i]
                for k in range(len(marks) - len(c.times) + 1):
                    deviation = max(abs(x-y) for x, y in zip(c.times, marks[k:]))
                    if deviation <= 2*MS:
                        print("S01", i, "inside S19A", j, "from click", k+1,
                              "max ms", deviation/MS, "row first gap", ds[0]/MS)


FS = 60_000


def detect(v, diff, cutoff):
    level = np.abs(np.diff(v, prepend=v[0])) if diff else np.abs(v - np.median(v))
    hits = np.flatnonzero(level > cutoff)
    masked = np.zeros(len(v), dtype=bool)
    for k in hits[np.argsort(-level[hits], kind="stable")]:
        if not masked[k]:
            masked[max(0, k-1200):k+1201] = True
            yield int(k), float(level[k])


def locate(x):
    # Published lag and first gap in 60 kHz samples. Check all three distances.
    levels = dict(detect(x, True, .003))
    points = sorted(levels)
    for lag in (11675, 16296-11675):
        matches, complete = [], []
        for k, a in enumerate(points):
            i = bisect_left(points, a+lag-240)
            j = bisect_left(points, a+16296-240)
            if i < len(points) and j < len(points):
                b, c = points[i], points[j]  # 8 ms search windows < 20 ms separation
                if max(abs(b-a-lag), abs(c-a-16296), abs(c-b-(16296-lag))) <= 240:
                    matches.append(a)
                    if (i, j) != (k+1, k+2) or k+10 > len(points):
                        continue
                    ten = sorted(((s, levels[s]) for s in points[k:k+10]), key=lambda v: -v[1])
                    groups = divide(ten)
                    if all(len(g) == 5 and split([s*50_000 for s in g], 0) for g in groups):
                        first, other = sorted(groups)
                        if (first[0], other[0], first[1]) == (a, b, c):
                            complete.append(a)
        print("full file peaks", len(points), "lag samples", lag, "triplets", len(matches),
              "both split from samples", complete)


def peaks(x, start, end, diff, cutoff):
    found = [(k+start*FS, v) for k, v in detect(x[start*FS:end*FS], diff, cutoff)]
    return divide(found)


def divide(found):
    ratios = [p/q for (_, p), (_, q) in pairwise(found)]
    cut = ratios.index(max(ratios)) + 1
    return [sorted(k for k, _ in g) for g in (found[:cut], found[cut:])]


def shapes(x, p, q, a, b):
    """No levels or timing intervals in similarity. Labels used only for comparison."""
    snippets = {}
    for k in p+q+a+b:
        y = x[k-480:k+480].astype(float)
        y = y - y.mean()
        snippets[k] = y / np.linalg.norm(y)
    similarity = {}
    for j, k in combinations(snippets, 2):
        corr = np.correlate(snippets[j], snippets[k], "full")
        similarity[j, k] = similarity[k, j] = float(max(abs(corr[599:1320])))

    def contrast(group):
        within, across = [], []
        for j, k in combinations(a+b, 2):
            same = (j in group) == (k in group)
            (within if same else across).append(similarity[j, k])
        return mean(within) - mean(across)

    score = contrast(a)
    ranks = [contrast((a[0], *g)) for g in combinations(a[1:]+b, 4)]
    print(f"shape contrast {score:.5f}, at least as high {sum(v >= score for v in ranks)}/126")
    for label, group in (("A", a), ("B", b)):
        print("earlier-shape votes for", label,
              "".join("A" if mean(similarity[k, j] for j in p) >
                      mean(similarity[k, j] for j in q) else "B" for k in group))


def may(sheet, x):
    # Can any three marks in the sheet give both published differences?
    marks = np.array([float(t) for j in range(1, sheet.nrows)
                      for t in sheet.row_values(j)[4:] if t != ""]) * 1000
    nearest = min(max(min(abs(marks-t-d)) for d in (194.58333, 271.6)) for t in marks)
    print("worksheet marks", len(marks), f"best joint mismatch {nearest:.5f} ms")
    locate(x)
    for diff in (True, False):
        for cutoff in (.0015, .003, .006):
            a, b = peaks(x, 24, 26, diff, cutoff)
            p, q = peaks(x, 19, 22, diff, cutoff)
            print("difference" if diff else "pressure", cutoff, "earlier / target counts",
                  len(p), len(q), len(a), len(b))
            if cutoff != .003 or (len(a), len(b)) != (5, 5):
                continue
            print("sample indices A / B", a, b)
            # Separate the earlier lower-level trains at their largest gap.
            old = q[1 + gaps(q).index(max(gaps(q))):]
            print("previous B candidates", old)
            old_a = p[1 + gaps(p).index(max(gaps(p))):]
            challenge("May", *([k*50_000 for k in seq] for seq in (a, b, old, old_a)))
            shapes(x, p, q, a, b)


def displacement(sheet, x):
    d = np.abs(np.diff(x, prepend=x[0]))
    for i in range(14, 18):
        for k, t in enumerate(sheet.row_values(i-1)[4:6], 1):
            loc = round(t * FS)
            window = x[loc-120:loc+121]
            clipped = np.any((window == -1) | (window == 32767/32768))
            other = [loc + 600*j for j in range(-5, 6) if j]
            peak = max(d[loc-120:loc+121])
            rivals = sum(max(d[j-120:j+121]) >= peak for j in other)
            print("25 row", i, "click", k, "rail", bool(clipped),
                  "displaced >= true", rivals, "/ 10")


def main(root):
    march(root)
    stems = {"sw140b_Coda_25", "sw140b_Coda_27"}
    sheets = {p.stem: p for _, p in files(root, {"S04"}, stems=stems)}
    for _, path in files(root, {"S04"}, "may-mono.tsv", stems):
        sheet = xlrd.open_workbook(str(sheets[path.stem])).sheet_by_index(0)
        x, fs = sf.read(path, dtype="float32", frames=-1 if path.stem.endswith("_27") else 45*FS)
        if fs != FS or x.ndim != 1:
            raise ValueError("Expected mono 60 kHz")
        (may if path.stem.endswith("_27") else displacement)(sheet, x)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
