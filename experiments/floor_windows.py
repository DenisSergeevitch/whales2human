"""Reconstruct #255 transfer and check which forecasts can share one timeline."""
import argparse
import csv
import hashlib
import math
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import xlrd


DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
TRANSFER = ["sw103a", "sw140b", "sw143a"]
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Call:
    rec: str
    line: int
    role: str
    start: float
    end: float
    gaps: tuple


def show(*items):
    print(*(f"{v:.12g}" if isinstance(v, (float, np.floating)) else v for v in items))


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Check source: {path.name}")
    return data


def inputs(root, retag):
    recs = defaultdict(list)
    for path, digest in [(root / "S01/sperm-whale-dialogues.csv", SHA), (retag, RETAG)]:
        rows = checked(path, digest).decode("utf-8-sig").splitlines()
        for line, row in enumerate(csv.DictReader(rows), 2):
            rec = row["REC"]
            if not (rec[:6] in DEV if digest == SHA else row["Tag"] == "sw103a"):
                continue
            n = int(float(row["nClicks"]))
            gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, n))
            s = float(row["TsTo"])
            recs[rec].append(Call(rec, line, row["Whale"], s, s + sum(gaps), gaps))
    manifest = Path(__file__).with_name("inputs.sha256").read_text()
    sheets = {name: h for h, name in (s.split() for s in manifest.splitlines())
              if name.startswith("S04/sw14")}
    if len(sheets) != 27:
        raise ValueError("Check launch S04 manifest")
    for name in sorted(sheets):
        blob = checked(root / name, sheets[name])
        rec = Path(name).stem
        if rec.startswith("sw140a") or rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            show("omit_sheet", rec, "alternate_or_disputed")
            continue
        tab = xlrd.open_workbook(file_contents=blob).sheet_by_index(0)
        if not set(tab.col_values(1, 1)) <= {0, 1}:
            show("omit_sheet", rec, "labels")
            continue
        for line in range(1, tab.nrows):
            clicks = [float(t) for t in tab.row_values(line)[4:] if t != ""]
            gaps = tuple(b-a for a, b in zip(clicks, clicks[1:]))
            role = str(int(tab.cell_value(line, 1)))
            recs[rec].append(Call(rec, line + 1, role, clicks[0], clicks[-1], gaps))
    return recs


def assess(c, calls):
    if len(c.gaps) < 2 or not all(0 < g <= 1 for g in c.gaps):
        return "invalid"
    other = [k for k in calls if k.role != c.role]
    # Keep the exact #255 screen, including cases already underway at cue onset.
    if any(c.start <= k.start <= c.end or k.start < c.end < k.end for k in other):
        return "busy"
    if calls[-1].start < c.end + 10:
        return "short"
    earlier = [k.start for k in other if k.start < c.start]
    age = min(60, c.start - earlier[-1]) if earlier else 60
    recent = Counter(k.role == c.role for k in calls if c.start - 30 <= k.start < c.start)
    size = sum(len(c.gaps)+1 > limit for limit in (3, 4, 5, 9))
    features = (math.log1p(age), recent[False], math.log(sum(c.gaps)),
                *(int(size == i) for i in range(5)), recent[True])
    target = int(not any(c.end < k.start <= c.end + 10 for k in other))
    return features, target


def data(recs, tags, details):
    cases, x, y = [], [], []
    for tag in sorted(tags):
        counts = Counter()
        for rec in sorted(r for r in recs if r.startswith(tag)):
            calls = sorted(recs[rec], key=lambda c: (c.start, c.line))
            for c in calls:
                row = assess(c, calls)
                if isinstance(row, str):
                    counts[row] += 1
                    if details:
                        show("skip", rec, c.line, row)
                else:
                    cases.append(c)
                    x.append(row[0])
                    y.append(row[1])
                    counts["used"] += 1
                    if details:
                        show("input", rec, c.line, *row[0], row[1])
        show("screen", tag, counts.total(), counts["invalid"], counts["busy"],
             counts["short"], counts["used"])
    return cases, np.array(x), np.array(y)


def logistic(x, y, test):
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = np.column_stack((np.ones(len(y)), (x - center) / sd))
    pen = np.eye(z.shape[1])
    pen[0, 0] = 0
    w = np.zeros(len(pen))
    for _ in range(60):
        p = 1 / (1 + np.exp(-z @ w))
        h = z.T @ ((p * (1-p))[:, None] * z) + pen
        step = np.linalg.solve(h, z.T @ (y-p) - pen @ w)
        w += step
        if np.max(abs(step)) < 1e-10:
            break
    else:
        raise ValueError("No convergence")
    return 1 / (1 + np.exp(-(w[0] + (test - center) @ (w[1:] / sd)))), w[-1]/sd[-1]


def simulate(b, a, y, days, forced, details):
    rng = np.random.default_rng(20261223)
    delta = a-b

    def gains(values):
        saved = delta * (2 * (values - b) - delta)
        return np.column_stack([saved[:, ix].mean(axis=1) for ix in days])

    observed = gains(y[None, :]).mean()
    draws = rng.random((1000, len(y))) < b
    null = gains(draws).mean(axis=1)
    bad = draws[:, forced].sum(axis=1)
    # Consume the planned power draws in their published order.
    for label, p in (("base", b), ("cue", a)):
        gs = gains(rng.random((100, len(y))) < p)
        g = gs.mean(axis=1)
        tail = (1 + (null[:, None] >= g).sum(axis=0)) / 1001
        support = (g > 0) & ((gs > 0).sum(axis=1) >= 2) & (tail <= .0125)
        show("power", label, "support/fail/inconclusive", support.sum(), (g <= 0).sum(),
             ((g > 0) & ~support).sum())
    residual = y - b
    perm = np.empty((1000, len(y)))
    for row in perm:
        for ix in days:
            row[ix] = rng.permutation(residual[ix])
    implied = b + perm
    alternative = gains(implied).mean(axis=1)
    tol = 1e-10
    nonbinary = (np.minimum(abs(implied), abs(1-implied)) > tol).sum(axis=1)
    outside = ((implied < -tol) | (implied > 1+tol)).sum(axis=1)
    if details:
        for i in range(1000):
            show("draw", i+1, null[i], bad[i], alternative[i], nonbinary[i], outside[i])
    for label, ref in (("bernoulli", null), ("residual", alternative)):
        count = (ref >= observed).sum()
        show("tail", label, count, (1+count)/1001)
    show("contradictions", (bad > 0).sum(), bad.sum(), bad.min(), bad.max(),
         "chance_none", np.prod(1-b[forced]))
    show("nonbinary", nonbinary.sum(), (nonbinary > 0).sum(), "outside",
         outside.sum(), (outside > 0).sum(), implied.min(), implied.max())
    if ((null >= observed).sum(), (alternative >= observed).sum()) != (27, 2):
        raise ValueError("Check random stream against #255")


def schedule(indices, cases, saved):
    """Best total among maximum-cardinality schedules for each sign, plus greedy."""
    ids = sorted(indices, key=lambda i: (cases[i].end, cases[i].line))
    finishes = [cases[i].end + 10 for i in ids]
    greedy = []
    for i in ids:
        if not greedy or cases[i].end >= cases[greedy[-1]].end + 10:
            greedy.append(i)
    result = []
    for sign in (-1, 1):
        best = [(0, 0., ())]
        ways = [1]
        for j, i in enumerate(ids):
            prev = bisect_right(finishes, cases[i].end, 0, j)
            n, score, chosen = best[prev]
            # Include and exclude are distinct families; count both on size ties.
            old = best[-1][0]
            ways.append((ways[-1] if old >= n+1 else 0) + (ways[prev] if old <= n+1 else 0))
            best.append(max(best[-1], (n+1, score + sign*saved[i], chosen + (i,))))
        picked = best[-1][2]
        if len(picked) != len(greedy) or any(cases[k].end + 10 > cases[l].end
                                             for k, l in zip(picked, picked[1:])):
            raise ValueError("Invalid disjoint selection")
        result.append(picked)
    return (result[0], greedy, result[1]), ways[-1]


def main(args):
    retag = args.retag or args.root / "S88A/dswp-2014-2016-retagged-maor-2025.csv"
    recs = inputs(args.root, retag)
    _, x, train = data(recs, DEV, args.details)
    cases, test, y = data(recs, TRANSFER, args.details)
    b, _ = logistic(x[:, :-1], train, test[:, :-1])
    a, slope = logistic(x, train, test)
    show("training", len(train), train.sum(), slope)
    if len(train) != 1496 or round(slope, 4) != .1064:
        raise ValueError("Check #255 training data")
    days = [np.array([i for i, c in enumerate(cases) if c.rec.startswith(tag)]) for tag in TRANSFER]
    files = defaultdict(list)
    for i, c in enumerate(cases):
        files[c.rec].append(i)
    saved = (b-y)**2 - (a-y)**2
    forced = np.zeros(len(cases), bool)
    for i, c in enumerate(cases):
        witness = next((cases[k].line for k in files[c.rec] if cases[k].role != c.role
                        and c.end < cases[k].start <= c.end + 10), 0)
        forced[i] = bool(witness)
        if args.details:
            show("case", c.rec, c.line, c.role, c.start, c.end, y[i], b[i], a[i], saved[i], witness)
    if y[forced].any():
        raise ValueError("Inconsistent observed outcome")
    expected = [(66, 25, .19129, .18295), (112, 20, .10266, .10362), (103, 50, .15284, .15255)]
    for tag, ix, want in zip(TRANSFER, days, expected):
        base, cue = ((model[ix]-y[ix]) @ (model[ix]-y[ix]) / len(ix) for model in (b, a))
        show("date", tag, len(ix), y[ix].sum(), base, cue, saved[ix].mean(),
             "forced/files/with_forced", forced[ix].sum(), len({cases[i].rec for i in ix}),
             len({cases[i].rec for i in ix if forced[i]}))
        if (len(ix), y[ix].sum(), round(base, 5), round(cue, 5)) != want:
            raise ValueError(f"Check #255 transfer cases: {tag}")
    show("all", len(cases), len(files), np.mean([saved[ix].mean() for ix in days]),
         "wins/losses", (saved > 0).sum(), (saved < 0).sum())
    simulate(b, a, y, days, forced, args.details)
    omitted = []
    selected = np.zeros((3, len(y)), bool)
    alternatives = {}
    for rec, ids in files.items():
        schedules, alternatives[rec] = schedule(ids, cases, saved)
        for k, chosen in enumerate(schedules):
            selected[k, list(chosen)] = True
            if args.details:
                show("schedule", rec, k, *(cases[i].line for i in chosen))
        keep = np.array([c.rec != rec for c in cases])
        sizes = [keep[ix].sum() for ix in days]
        if min(sizes) < 5:
            raise ValueError("Insufficient date after omission")
        score = np.mean([saved[ix[keep[ix]]].mean() for ix in days])
        omitted.append((score, rec))
        if args.details:
            show("omit", rec, len(ids), score)
    show("omissions", *min(omitted), *max(omitted))
    scores = []
    for tag, ix in zip(TRANSFER, days):
        scores.append([saved[ix[mask[ix]]].mean() for mask in selected])
        show("disjoint", tag, selected[0, ix].sum(), *scores[-1])
        show("choices", tag, math.prod(v for r, v in alternatives.items() if r.startswith(tag)))
    show("combinations", math.prod(alternatives.values()))
    show("bounds", "min/greedy/max", *np.mean(scores, axis=0))
    show("positive_dates", *np.sum(np.array(scores) > 0, axis=0))
    for i in (saved.argmin(), saved.argmax()):
        show("example", cases[i].rec, cases[i].line, saved[i])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--retag", type=Path, help="Override the S19A file location")
    cli.add_argument("--details", action="store_true")
    main(cli.parse_args())
