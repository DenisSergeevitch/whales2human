"""T-536. Compare prior movement with and without a pulse change, held out by wearer."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D, ROUND_CEILING
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

TAGS = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b".split()
STOP = dict(zip(TAGS, [30655, 23390, 33470, 26830, 35600, 34260]))
PINS = Path(__file__).parent / "translator/sensors.sha256"
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass
class Call:
    line: int
    rec: str
    wearer: str
    focal: D
    role: str
    start: D
    n: int
    gaps: tuple
    ipi: D | None


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version: {path.name}")
    return path


def read(root):
    tags = defaultdict(list)
    with checked(root / "S19A/retag.csv", TABLE).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag not in TAGS:
                continue
            n = int(r["nClicks"])
            # Retain the oversized row on the timeline. Only 40 gaps exist.
            gaps = tuple(D(r[f"ICI{k}"]) for k in range(1, min(n, 41)))
            pulses = (D(r[f"IPI{k}"] or 0) for k in range(1, 41))
            v = [p for p in pulses if p.is_finite() and p > 0 and p != 65535]
            tags[tag].append(Call(line, r["REC"], r["Name"], D(r["Focal"]), r["Whale"],
                                  D(r["TsTo"]), n, gaps, median(v) if len(v) >= 3 else None))
    return tags


def sensors(root, tag):
    (digest, name), = [(h, f) for h, f in map(str.split, PINS.read_text().splitlines())
                       if f[5:9] == tag]
    keys = ["p", "pitch", "roll"]
    mat = loadmat(checked(root / "S06" / name, digest), variable_names=keys + ["fs"],
                  squeeze_me=True)
    if mat["fs"] != 10:
        raise ValueError(name)
    trace = np.column_stack([mat[k] for k in keys]).astype(float)
    return trace[:10*(STOP[tag]-30)] if tag in STOP else trace


def reason(a, b, starts):
    if starts[a.start] > 1 or starts[b.start] > 1:
        return "tie"
    if a.rec != b.rec:
        return "boundary"
    if a.focal != 0 or b.focal != 0:
        return "credit"
    if any(not 3 <= c.n <= 41 or min(c.gaps) <= 0 for c in (a, b)):
        return "gaps"
    if b.start - a.start > 8:
        return "pause"
    if a.start + sum(a.gaps) >= b.start:
        return "overlap"
    if a.ipi is None or b.ipi is None:
        return "missing"
    if any(abs(x-y) > D(".020") for x, y in zip(a.gaps[:2], b.gaps[:2])):
        return "opening"
    return None


def possible_copy(c, calls):
    return any(x.focal == 1 and abs(x.start-c.start) <= D(".1") and x.n == c.n
               and all(abs(y-z) <= D(".002") for y, z in zip(x.gaps, c.gaps))
               for x in calls)


def movement(roll):
    step = (np.rad2deg(np.diff(roll[::5])) + 180) % 360 - 180
    pos = np.maximum(step, 0).sum()
    neg = np.maximum(-step, 0).sum()
    return np.log1p(min(pos, neg)), np.log1p(pos+neg)


def window(trace, tick, context):
    if tick < 80 or tick+40 >= len(trace):
        return None
    z = trace[tick-80:tick+41]
    if not np.isfinite(z).all():
        return None
    depth, pitch, roll = z[80]
    older, _ = movement(z[:41, 2])
    recent, travel = movement(z[40:81, 2])
    features = [older, recent, travel, np.sin(roll), np.cos(roll), pitch,
                depth, depth-z[40, 0], *context]
    target = movement(z[80:, 2])[0]
    return features, target, bool(max(abs(z[:, 1])) <= np.pi/3)


@dataclass
class Case:
    tag: str
    wearer: str
    a: int
    b: int
    first: int
    last: int
    flag: bool
    floor: bool
    copy: bool
    forward: tuple
    reverse: tuple


def collect(root, shift=0):
    rows, tags, loss = [], read(root), Counter()
    for tag in TAGS:
        trace = sensors(root, tag)
        calls = sorted(tags[tag], key=lambda c: c.start)
        if len({c.wearer for c in calls}) != 1:
            raise ValueError(f"Ambiguous wearer on {tag}")
        starts = Counter(c.start for c in calls)
        for a, b in pairwise(calls):
            issue = reason(a, b, starts)
            if issue:
                loss[issue] += 1
                continue
            first = int((10*a.start).to_integral_value(rounding=ROUND_CEILING))-41+shift
            last = int(10*(b.start+sum(b.gaps)))+1+shift
            info = list(map(float, [*a.gaps[:2], *b.gaps[:2], a.n, b.n,
                                    b.start-a.start, a.role == b.role]))
            fwd = window(trace, last, info)
            rev = window(trace, first, info)
            if fwd is None or rev is None:
                loss["coverage"] += 1
                continue
            high = abs(a.ipi-b.ipi) > D(".05")
            copies = any(possible_copy(c, calls) for c in (a, b))
            rows.append(Case(tag, a.wearer, a.line, b.line, first, last, high,
                             min(a.ipi, b.ipi) >= 2, copies, fwd, rev))
    print("shift", shift, "calls", sum(map(len, tags.values())), "loss", dict(loss),
          "eligible", len(rows), "floor losses", sum(not r.floor for r in rows))
    return rows


def disjoint(rows):
    end, used = {}, set()
    for r in rows:
        if r.first-80 > end.get(r.tag, -1) and not used.intersection((r.a, r.b)):
            yield r
            end[r.tag] = r.last+40
            used.update((r.a, r.b))


def ridge(x, y, w, test):
    w = w / w.sum()
    center = w @ x
    sd = np.sqrt(w @ ((x-center)**2))
    sd[sd < 1e-10] = 1
    z = (x-center) / sd
    fit = np.linalg.solve((z.T*w) @ z + .10*np.eye(z.shape[1]), z.T @ (w*(y-w@y)))
    return w@y + ((test-center)/sd) @ fit, fit[-1]


def score(rows, mode="forward", per_case=False):
    windows = [r.reverse if mode == "reverse" else r.forward for r in rows]
    x = np.array([v[0] for v in windows])
    y = np.array([v[1] for v in windows])
    flag = np.array([r.flag for r in rows], dtype=float)
    dates = np.array([r.tag for r in rows])
    wearer = np.array([r.wearer for r in rows])
    counts = Counter(dates)
    if mode == "rotate":
        for date in counts:
            here = dates == date
            flag[here] = np.roll(flag[here], 1)
    full = np.column_stack([x, flag])
    weights = np.array([1/counts[tag] for tag in dates])
    if per_case:
        weights[:] = 1
    forecasts = np.column_stack([x[:, 1], np.zeros((len(y), 2))])
    slopes = {}
    for animal in sorted(set(wearer)):
        test = wearer == animal
        for i, inputs in enumerate((x, full), 1):
            forecasts[test, i], beta = ridge(inputs[~test], y[~test], weights[~test], inputs[test])
        slopes[animal] = beta
    losses = (forecasts-y[:, None])**2
    by_day = {t: losses[dates == t].mean(0) for t in counts}
    return by_day, slopes, y, forecasts


def report(name, rows, mode="forward", details=None, per_case=False):
    daily, slopes, y, pred = score(rows, mode, per_case)
    exposure = Counter(r.tag for r in rows if r.flag)
    counts = Counter(r.tag for r in rows)
    mixed = sum(0 < exposure[t] < counts[t] for t in daily)
    errors = np.average(list(daily.values()), axis=0,
                        weights=[counts[t] for t in daily] if per_case else None)
    print(name, len(rows), sum(exposure.values()), len(daily), mixed, "MSE",
          *np.round(errors, 9), "gain", round(errors[1]-errors[2], 9),
          "positive slopes", sum(b > 0 for b in slopes.values()), "/", len(slopes))
    if name == "before":
        for tag, v in daily.items():
            print("before-date", tag, "gain", round(v[1]-v[2], 9))
    if name != "primary":
        return
    blocks = Counter()
    for tag, v in daily.items():
        wearer = next(r.wearer for r in rows if r.tag == tag)
        blocks[wearer] += v[1]-v[2]
        print("date", tag, counts[tag], exposure[tag], *np.round(v, 9),
              "gain", round(v[1]-v[2], 9), "slope", round(slopes[wearer], 9))
    g = np.array(list(blocks.values()))
    tail = sum(np.dot(s, g) >= g.sum()-1e-12 for s in product([-1, 1], repeat=len(g)))
    print("sign tail", tail, "/", 2**len(g))
    if details:
        with details.open("x", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow("tag A B prior_anchor anchor high observed persistence base augmented gain".split())
            for r, v, (p, h, a) in zip(rows, y, pred, strict=True):
                writer.writerow([r.tag, r.a, r.b, r.first, r.last, int(r.flag),
                                 v, p, h, a, (v-h)**2-(v-a)**2])


def crosscheck(path, rows, calls):
    by_tag = defaultdict(list)
    with checked(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2").open(
            newline="", encoding="utf-8-sig") as f:
        for v in csv.DictReader(f):
            by_tag[v["REC"][2:6]].append(v)
    index = defaultdict(list)
    for tag, group in by_tag.items():
        for j, v in enumerate(sorted(group, key=lambda v: D(v["TsTo"]))):
            index[tag, D(v["TsTo"])].append((j, v))
    matches, seen, kept = {}, Counter(), []
    for line, c in calls.items():
        found = index[c.rec[2:6], c.start]
        if len(found) != 1:
            seen["no unique onset"] += 1
            continue
        j, v = found[0]
        gaps = tuple(D(v[f"ICI{k}"]) for k in range(1, int(v["nClicks"])))
        ok = gaps == c.gaps and c.role == v["Whale"]
        matches[line] = j, v["REC"], ok
        seen["identical" if ok else "different"] += 1
    for case in rows:
        if case.a in matches and case.b in matches:
            i, f, a = matches[case.a]
            j, g, b = matches[case.b]
            seen["both starts"] += 1
            seen["cross REC"] += int(f != g)
            if f == g and a and b and i+1 == j:
                kept.append(case)
    print("S01 checks", dict(seen))
    return kept


def later(root, rows, s01):
    print("exploratory diagnostics")
    raw = read(root)
    lines = {i for r in rows for i in (r.a, r.b)}
    calls = {c.line: c for seq in raw.values() for c in seq if c.line in lines}
    print("distinct clicks", sum(c.n for c in calls.values()), "REC", len({c.rec for c in calls.values()}))
    tiny = {i for i, c in calls.items() if min(c.gaps)*120000 < 1}
    print("short-gap rows", sorted(tiny))
    own = [r for r in rows if any(c.focal == 1 and calls[r.b].start < c.start <=
                                  calls[r.b].start+sum(calls[r.b].gaps) for c in raw[r.tag])]
    print("wearer starts during B", len(own), "high", sum(r.flag for r in own))
    print("exact ties", sum(abs(calls[r.a].ipi-calls[r.b].ipi) == D(".05") for r in rows))
    levels = defaultdict(set)
    for r in rows:
        levels[r.tag].add(r.flag)
    groups = {"no-tiny": [r for r in rows if r.a not in tiny and r.b not in tiny],
              "mixed": [r for r in rows if len(levels[r.tag]) == 2]}
    if s01:
        groups["agreement"] = crosscheck(s01, rows, calls)
    for name, sample in groups.items():
        report(name, sample)
        report(name+"-before", sample, "reverse")
    report("equal-cases", rows, per_case=True)
    report("equal-cases-before", rows, "reverse", per_case=True)
    for t in TAGS:
        report("before-omit-"+t, [r for r in rows if r.tag != t], "reverse")


def main(root, details, s01):
    raw = collect(root)
    rows = [r for r in raw if r.floor]
    print("primary codas", len({i for r in rows for i in (r.a, r.b)}))
    report("primary", rows, details=details)
    report("before", rows, "reverse")
    report("rotate", rows, "rotate")
    for t in TAGS:
        report("omit-"+t, [r for r in rows if r.tag != t])
    report("no-floor", raw)
    report("level", [r for r in rows if r.forward[2] and r.reverse[2]])
    report("disjoint", list(disjoint(rows)))
    report("no-copy", [r for r in rows if not r.copy])
    for s in [-10, 10]:
        report(f"clock{s}", [r for r in collect(root, s) if r.floor])


    later(root, rows, s01)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", type=Path, help="new TSV for primary row errors")
    parser.add_argument("--s01", type=Path, help="optional S01 dialogue CSV for the boundary check")
    args = parser.parse_args()
    main(args.root, args.details, args.s01)
