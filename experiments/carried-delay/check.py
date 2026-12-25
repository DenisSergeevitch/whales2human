"""Scalar reproduction from raw timestamps. No imports from the primary analysis."""
import hashlib
import math
import sys
from array import array
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from scipy.io import loadmat

TXT = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MAT = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
DEV = ("03_253", "18_140", "19_241", "19_255", "19_259", "21_215")


def lists(folder):
    path = folder / "clall.txt"
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == TXT
    rows = defaultdict(lambda: array("d"))
    with path.open(encoding="ascii") as stream:
        next(stream)
        for line in stream:
            _, time, label, _ = line.split()
            tag = label.strip('"')
            year = int(tag[2:4])
            if tag[2:8] in DEV or (year not in (3, 17, 18, 19, 21)
                                   and tag != "sw16_134ad" and not tag.startswith("sw15_078")):
                rows[tag].append(float(time))
    for k in sorted(rows):
        group = k[2:8] if k[2:8] in DEV else "20"+k[2:4]
        yield group, k, rows.pop(k)
    path = folder / "sw17_196a_data.mat"
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == MAT
    mat = loadmat(path, struct_as_record=False, squeeze_me=True)
    for n, dive in enumerate(mat["whale"], 1):
        yield "outside", f"dive{n}", dive.CLclean.tolist()


def examples(raw):
    times = sorted({x for x in raw if math.isfinite(x)})
    i = 5
    while i+10 < len(times):
        past = [times[k]-times[k-1] for k in range(i-4, i+1)]
        p = sorted(past)[2]
        if .25 <= min(past) and max(past) <= 2 and all(abs(v-p) <= p*.15 for v in past):
            rel = [t-times[i] for t in times[i-5:i+11]]
            forward = [rel[k+1]-rel[k] for k in range(5, 15)]
            stable = all(p*.5 <= v <= p*1.5 for v in forward)
            yield rel, [v/p for v in forward], stable
            i += 16
        else:
            i += 1


def measure(t):
    scale = median(t[k]-t[k-1] for k in range(1, 6))
    period = median(t[k]-t[k-1] for k in range(4, 9))
    u, v = t[9]/scale, t[10]/scale
    grid = .5-(abs(u-round(u))+abs(v-round(v)))/2
    first = abs((t[9]-t[8])/period - 1.25)
    second = abs((t[10]-t[9])/period - 1)
    span = abs((t[10]-t[8])/period - 2.25)
    return tuple(round(a, 9) for a in (grid, first, span, max(first, second)))


def variants(t, d):
    yield [v + d*(i >= 9) for i, v in enumerate(t)]
    yield t
    yield sorted(v + d*(i == 9) for i, v in enumerate(t))
    yield [v + d*max(i-8, 0) for i, v in enumerate(t)]
    yield t[:9]+t[10:]


def thresholds(cal):
    def bound(col):
        cum = 0
        for value, w in sorted((item[col], 1/(6*len(block))) for block in cal.values() for item in block):
            cum += w
            if cum >= .05-1e-12:
                return value
    return [bound(col) for col in range(4)]


def verify(block, cut):
    tallies = [[0]*5 for _ in cut]
    add = [0]*3
    for t in block:
        delta = sorted([t[k]-t[k-1] for k in range(4, 9)])[2]/4
        for c, altered in enumerate(variants(t, delta)):
            got = measure(altered)
            for m in range(4):
                tallies[m][c] += got[m] < cut[m]
        # A two-mark timestamp error produces identical observations through the decision.
        two = [v+delta*(i in (9, 10)) for i, v in enumerate(t)]
        assert measure(two) == measure(next(variants(t, delta)))
        for col, altered in enumerate(variants(t, .120)):
            if col in (0, 2, 3):
                add[(0, 2, 3).index(col)] += measure(altered)[3] < cut[3]
    rates = [[count/len(block) for count in row] for row in tallies]
    return rates, tallies[3], [count/len(block) for count in add]


def summarize(label, results, fixed):
    rates = [[mean(col) for col in zip(*rows)] for rows in zip(*results)]
    net = [r[0]-max(r[1:]) for r in rates]
    print(label, "pair", *[round(x, 7) for x in rates[3]], "advantage", round(net[-1]-max(net[:3]), 7))
    print(label, "120ms, step/mark/slower", *[round(mean(x), 7) for x in zip(*fixed)])


def main(folder):
    cal, groups, slow = defaultdict(list), defaultdict(list), defaultdict(list)
    for group, k, vals in lists(folder):
        for t, future, ok in examples(vals):
            if group in DEV:
                if ok:
                    cal[group].append(measure(t))
                continue
            if ok:
                groups[group].append(t)
            if 1.15 <= future[0] <= 1.35:
                gain = [min(1, abs(x-1))-min(1, abs(x-future[0])) for x in future]
                band = "short" if future[1] < .5 else "long" if future[1] > 1.5 else "middle"
                unequal = abs((t[7]-t[6])-t[6]) > .001
                slow[group].append((gain[1], gain[7], ok, band, unequal, k))
    cut = thresholds(cal)
    print("thresholds", *cut)
    assert cut == [.065691531, .093219399, .05134255, .143993093]
    for outside in [False, True]:
        years = sorted(k for k in groups if (k == "outside") == outside)
        label = "outside" if outside else "transfer"
        results, fixed = [], []
        for year in years:
            rates, counts, extra = verify(groups[year], cut)
            results.append(rates)
            fixed.append(extra)
            print("recount", year, len(groups[year]), *counts, "natural", len(slow[year]),
                  *(round(mean(row[j] for row in slow[year]), 7) for j in (0, 1)), flush=True)
        summarize(label, results, fixed)
        for name, flag in (("all", lambda v: True), ("steady", lambda v: v[2]),
                           ("short", lambda v: v[3] == "short"), ("middle", lambda v: v[3] == "middle"),
                           ("long", lambda v: v[3] == "long"), ("unequal", lambda v: v[4])):
            by_group = [[r for r in slow[yr] if flag(r)] for yr in years]
            means = [mean(r[0] for r in v) for v in by_group if v]
            # Denominator for contributions is all natural late gaps within the year.
            contributions = [sum(r[0] for r in v)/len(slow[yr]) for v, yr in zip(by_group, years)]
            print(label, name, sum(map(len, by_group)), "groups", len(means),
                  "gain", round(mean(means), 7) if means else "-", "contribution", round(mean(contributions), 7))
    all_rows = slow["outside"]
    for i in (0, 1):
        omitted = [mean(row[i] for row in all_rows if row[5] != "dive"+str(n)) for n in range(1, 28)]
        print("omit dive, gap", (2, 8)[i], min(omitted), max(omitted))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
