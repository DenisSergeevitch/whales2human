"""Check whether Gulf click-table depths identify a plotted tag profile and origin."""
import argparse
import hashlib
import math
import re
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from statistics import mean, median

import numpy as np

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
LATTE = "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"
LAYER = "de556953517b2fc44c3dc3b46c4297f3cc283186f22e4580e07e38fea7776b2e"
STARTS = {"10:13": (36780, 37680, 38040), "11:09": (40140, 37680, 38040)}
PANEL = (-13.07, -14.46, -14.76)  # Negative SWSS minus LATTE medians, #344.
SHIFTS = (0, -1800, 1800, -120, 120)
SPANS = (("early", 40500, 55800), ("late", 56700, 78000))
LABELS = "abc"
PROFILES = "ABC"
HYPOTHESIS = ("11:09", "ABC", 0)
RULES = [(clock, "".join(p), shift) for shift in SHIFTS
         for clock in STARTS for p in permutations(PROFILES)]


def require(path, digest):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"unexpected input {path.name}")


def clicks(path):
    require(path, CLICKS)
    table = [defaultdict(list) for _ in LABELS]
    counts, bad = Counter(), Counter()
    tags = {f'"sw02_254{c}"'.encode(): i for i, c in enumerate(LABELS)}
    with path.open("rb") as stream:
        next(stream)
        for row in stream:
            if b"sw02_254" not in row:
                continue
            _, sec, tag, z = row.split()
            if tag not in tags:
                continue
            i = tags[tag]
            counts[i] += 1
            if sec in (b"NA", b"NaN") or z in (b"NA", b"NaN"):
                bad[i] += 1
                continue
            t, depth = Decimal(sec.decode()), float(z)
            if not (t.is_finite() and t >= 0 and math.isfinite(depth)):
                bad[i] += 1
                continue
            table[i][t].append(depth)
    for i, pairs in enumerate(table):
        print(LABELS[i], "rows", counts[i], "bad", bad[i], "times", len(pairs),
              "repeats", counts[i]-bad[i]-len(pairs),
              "discordant times", sum(min(v) != max(v) for v in pairs.values()))
    return [{t: median(v) for t, v in pairs.items()} for pairs in table]


def axis_check(raw, height):
    ticks = re.findall(rb"250\.738 ([0-9.]+) m\n219\.398 \1 l\nS", raw)
    ticks = [float(y) for y in ticks if float(y) > 1000]
    labels = re.search(rb"\[\(-800\).*?\(0\)\]TJ", raw)
    if len(ticks) != 5 or not labels or not ticks == sorted(ticks):
        raise ValueError("depth ticks unavailable")
    depth = [abs(int(v)) for v in re.findall(rb"\((-?\d+)\)", labels.group())]
    if depth != [800, 600, 400, 200, 0]:
        raise ValueError("different depth labels")
    scale = 800/(1829.88-1029.55)
    # The difference between two linear functions peaks at an endpoint.
    residual = max(abs((1829.88-y)*scale-z) for y, z in zip(ticks, depth))
    edge = height*scale/2
    print(f"ticks {residual:.6f} m edge {edge:.6f} m combined {residual+edge:.6f} m")


def profiles(path, layer_only):
    # Axis calibration and complete B grid from @vezmenov, #344.
    if layer_only:
        raw = path.read_bytes()
    else:
        from pypdf import PdfReader
        require(path, LATTE)
        figure = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"]
        raw = figure.get_data()
    if hashlib.sha256(raw).hexdigest() != LAYER:
        raise ValueError("different LATTE figure stream")
    # Consecutive filled rectangles form one plotted series.
    pattern = rb"(?:(?:[0-9.]+ ){4}re\nf\n)+"
    blocks = []
    tallest = 0
    for match in re.finditer(pattern, raw):
        points = {}
        for line in match.group().splitlines()[::2]:
            left, bottom, width, height = map(float, line.split()[:4])
            if len(blocks) < 3:
                tallest = max(tallest, abs(height))
            if left in points:
                raise ValueError("duplicate plotted column")
            points[left] = (1829.88 - bottom - height/2)*800/(1829.88 - 1029.55)
        blocks.append(points)
    sizes = list(map(len, blocks))
    print("LATTE counts", sizes)
    if sizes != [13739, 13749, 13743, 6958, 7527, 7041]:
        raise ValueError("unexpected LATTE layers")
    axis_check(raw, tallest)
    grid = sorted(blocks[1])
    if any(set(d).difference(grid) for d in blocks[:3]):
        raise ValueError("unmatched abscissa")
    return [tuple(d.get(x) for d in blocks[:3]) for x in grid]


def indices(t, tag, begin, end):
    keys = {(starts[tag], s) for starts in STARTS.values() for s in SHIFTS}
    if not all(begin <= t+base+shift < end for base, shift in keys):
        return None
    # 11:09:42 = 40,182 seconds. Eligible offsets are positive.
    return {k: int((t+sum(k)-40182+Decimal("1.5")) // 3) for k in keys}


def ledger(tag, points, grid, begin, end):
    """A minute gets one vote, computed on a common set for all hypotheses."""
    bins = defaultdict(lambda: defaultdict(list))
    outside = gaps = eligible = 0
    for t, depth in points.items():
        cols = indices(t, tag, begin, end)
        if cols is None:
            outside += 1
            continue
        if any(None in grid[j] for j in cols.values()):
            gaps += 1
            continue
        eligible += 1
        minute = int(t // 60)
        for k, j in cols.items():
            for series, y in zip(PROFILES, grid[j]):
                bins[minute][(*k, series)].append(abs(y-depth))
    print("tag", LABELS[tag], "outside", outside, "missing", gaps,
          "times", eligible, "minutes", len(bins))
    return {m: {k: mean(v) for k, v in d.items()} for m, d in bins.items()}


def key(rule, i):
    clock, perm, shift = rule
    return STARTS[clock][i], shift, perm[i]


def errors(tables, omit_bin=None):
    out = []
    for table in tables:
        minutes = [d for m, d in table.items() if m//30 != omit_bin]
        if not minutes:
            return None
        out.append({k: mean(d[k] for d in minutes) for k in minutes[0]})
    return out


def tag_errors(means, rule, keep):
    return tuple(means[i][key(rule, i)] for i in keep)


def overall(means, rule, keep=range(3)):
    return mean(tag_errors(means, rule, keep))


def ranked(means, shifts, keep=range(3)):
    return sorted((overall(means, r, keep), r) for r in RULES if r[2] in shifts)


def margin(means, keep=range(3), shift=0):
    # On dropping a, the two clocks describe the same prediction on b and c.
    def signature(rule):
        return tuple(key(rule, i) for i in keep)
    target = (*HYPOTHESIS[:2], shift)
    rivals = ((v, rule) for v, rule in ranked(means, (shift,), keep)
              if signature(rule) != signature(target))
    best, r = min(rivals)
    return best - overall(means, target, keep), r


def analyze(label, start, end, clicks_by_tag, grid):
    print("span", label)
    tables = [ledger(i, d, grid, start, end) for i, d in enumerate(clicks_by_tag)]
    if min(map(len, tables)) < 10:
        print("insufficient support")
        return None
    means = errors(tables)
    for entry, rule in ranked(means, (0,)):
        vals = tag_errors(means, rule, range(3))
        print(*rule, *(f"{v:.3f}" for v in (*vals, entry)))
    candidate = overall(means, HYPOTHESIS)
    gap, best = margin(means)
    decoy, decoy_rule = ranked(means, (-1800, 1800))[0]
    print(f"later ABC {candidate:.3f} nominal gap {gap:.3f}", best,
          f"decoy gap {decoy-candidate:.3f}", decoy_rule)
    passed = (gap >= 10 and decoy - candidate >= 10
              and max(tag_errors(means, HYPOTHESIS, range(3))) <= 25)
    for lag in SHIFTS[1:]:
        winner, runner = ranked(means, (lag,))[:2]
        same = overall(means, ("11:09", "ABC", lag))
        print("shift", lag, winner[1], f"best {winner[0]:.3f} next {runner[0]:.3f}",
              f"later ABC {same:.3f}")
        if abs(lag) == 120:
            passed &= same < runner[0]
    for i, table in enumerate(tables):
        k = key(HYPOTHESIS, i)
        worst = max(table, key=lambda m: table[m][k])
        keep = [j for j in range(3) if i != j]
        spread, rival = margin(means, keep)
        print("tag", LABELS[i], "worst minute", worst, f"MAE {table[worst][k]:.3f}",
              f"drop tag gap {spread:.3f}", rival)
        for lag in (-120, 120):
            spread, rival = margin(means, keep, lag)
            print("drop", LABELS[i], "shift", lag, f"gap {spread:.3f}", rival)
    blocks = sorted({m//30 for table in tables for m in table})
    gaps = [(margin(r)[0], b) for b in blocks if (r := errors(tables, b))]
    if gaps:
        lo, hi = min(gaps), max(gaps)
        print("half-hours removed in turn", len(gaps), "of", len(blocks),
              f"gap {lo[0]:.3f} at {lo[1]} to {hi[0]:.3f} at {hi[1]}")
    print("span pass", passed)
    return passed


LAGS = tuple(range(-120, 121, 3))
ZERO = LAGS.index(0)


def residuals(tag, points, grid, label, begin, end):
    """Same support as the primary comparison, intersected across all fine lags."""
    minute, errors = [], []
    missing = 0
    for t, depth in points.items():
        cols = indices(t, tag, begin, end)
        if cols is None or any(None in grid[j] for j in cols.values()):
            continue
        j = cols[STARTS["11:09"][tag], 0]
        profile = [grid[j+lag//3][tag] for lag in LAGS]
        if None in profile:
            missing += 1
            continue
        minute.append(int(t//60))
        errors.append([y-depth for y in profile])
    print("fine", LABELS[tag], label, "additional gaps", missing, "times", len(minute),
          "minutes", len(set(minute)))
    return np.array(minute), np.array(errors)


def weighted(data, omit=None):
    minutes, delta = data
    keep = minutes//30 != omit if omit is not None else slice(None)
    minutes = minutes[keep]
    counts = Counter(minutes.tolist())
    if len(counts) < 10:
        raise ValueError("insufficient fine-lag support")
    sizes = np.array([counts[m] for m in minutes])
    return delta[keep], 1.0/(len(counts)*sizes), sizes, len(counts)


def offsets(delta, weights, sizes, nminutes):
    """Lower weighted median in each column. Resolve possible half ties exactly."""
    order = np.argsort(delta, axis=0)
    out = []
    for j, ix in enumerate(order.T):
        w = np.cumsum(weights[ix])
        k = np.searchsorted(w, 0.5-1e-10)
        if abs(w[k]-0.5) < 1e-10:
            scale = math.lcm(*set(sizes.tolist()))
            prefix = sum(scale//int(sizes[i]) for i in ix[:k+1])
            if 2*prefix < scale*nminutes:
                k += 1
        out.append(delta[ix[k], j])
    return np.array(out)


def fit(train, panel=0):
    delta, w, _, _ = train
    depth = offsets(*train)

    def best(diff):
        loss = np.sum(w[:, None]*np.abs(diff), axis=0)
        return min(range(len(LAGS)), key=lambda i: (loss[i], abs(LAGS[i]), LAGS[i]))

    time = best(delta)
    joint = best(delta-depth)
    return [(ZERO, 0), (ZERO, depth[ZERO]), (time, 0), (joint, depth[joint]),
            (best(delta-panel), panel)]


def evaluate(data, rules):
    delta, w, _, _ = data
    return np.array([np.sum(w*np.abs(delta[:, j]-z)) for j, z in rules])


def numbers(values):
    return " ".join(f"{v:.6f}" for v in values)


def calibrate(rows, grid):
    print("models: unchanged depth time joint panel")
    consistent = True
    passed = True
    for i, points in enumerate(rows):
        early, late = [residuals(i, points, grid, *s) for s in SPANS]
        train, test = weighted(early), weighted(late)
        rules = fit(train, PANEL[i])
        loss = evaluate(test, rules)
        print(PROFILES[i], "seconds,metres", *(f"{LAGS[j]},{z:.6f}" for j, z in rules))
        print("early", numbers(evaluate(train, rules)), "late", numbers(loss))
        consistent &= loss[4] < min(loss[1:3]) and abs(loss[4]-loss[3]) <= 5
        if i == 1:
            passed &= min(loss[:2])-loss[2] >= 5
        for stage, data in (("refit", early), ("remove", late)):
            for b in sorted(set(data[0]//30)):
                sample = weighted(data, b)
                alt = fit(sample, PANEL[i]) if stage == "refit" else rules
                loss = evaluate(test if stage == "refit" else sample, alt)
                print(PROFILES[i], stage, b, "time", LAGS[alt[2][0]], "joint", LAGS[alt[3][0]],
                      "panel", LAGS[alt[4][0]], "late", numbers(loss), "time gains", numbers(loss[:2]-loss[2]))
                if i == 1:
                    passed &= loss[2] < min(loss[:2])
    print("panel consistency", "pass" if consistent else "fail")
    print("time alone on B", "pass" if passed else "fail")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=Path)
    parser.add_argument("latte", type=Path)
    parser.add_argument("--layer-only", action="store_true", help="verified Fm0 in place of PDF")
    args = parser.parse_args()
    grid = profiles(args.latte, args.layer_only)
    rows = clicks(args.clall)
    tests = [analyze(*s, rows, grid) for s in SPANS]
    print("decision", "inconclusive" if None in tests else "pass" if all(tests) else "fail")
    calibrate(rows, grid)
