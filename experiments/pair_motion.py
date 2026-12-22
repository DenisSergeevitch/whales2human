"""T02 #1375. Measure two pre-onset changes on shared, annotated coda clocks."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median, mean
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_start as one  # #1341, same checksums, roles, disputed credits and clocks

T = one.T
H = T // 10
# Tenths of a second relative to the planned sensor windows, in tag name order.
SHIFTS = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-3, -3)]


def marks(tables, name):
    recs = one.labels(tables, name)
    index = {k: iter(v) for k, v in recs.items()}
    tags = defaultdict(list)
    for i, row in enumerate(tables[name], 2):
        rec = row["REC"]
        if not rec:
            continue
        tag = rec[:6]
        tags[tag]
        if tag == "sw061b":  # no second deployment
            continue
        a = next(index[rec])
        assert a.at == one.ticks(row["TsTo"]) - (
            one.ticks(7446.3355) if name == "S01" and tag == "sw133a" else 0
        )
        a.rec, a.row = rec, i
        if not a.invalid and len(a.gaps) >= 3:
            tags[tag].append(a)
    return tags, recs


def match(left, right, reverse=False):
    candidates = []
    for a, b in product(left, right):
        other = b.gaps[::-1] if reverse else b.gaps
        if len(a.gaps) == len(other) and all(
            abs(x - y) <= 20000 for x, y in zip(a.gaps, other)
        ):
            candidates.append((a, b))
    counts = Counter(m.row for pair in candidates for m in pair)
    by_rec = defaultdict(list)
    audit = Counter(raw=len(candidates))
    for a, b in candidates:
        if counts[a.row] == counts[b.row] == 1:
            by_rec[a.rec, b.rec].append((a, b))
            audit["unique"] += 1
    links = []
    residuals = []
    for block in by_rec.values():
        if len(block) < 3:
            continue
        for a, b in block:
            dt = b.at - a.at
            error = dt - median([y.at - x.at for x, y in block if x is not a])
            audit["references"] += 1
            for sign in (-1, 1):
                audit["displaced"] += int(abs(error + sign * 5 * T) <= H)
            if abs(error) <= H:
                links.append((a, b))
                residuals.append(abs(error) / T)
    audit["aligned"] = len(links)
    return links, audit, max(residuals, default=0)


def sensors(path, tag):
    m = loadmat(path, variable_names=["A", "fs"], squeeze_me=True)
    a = m["A"].astype(float)
    assert a.shape[1] == 3 and m["fs"] in (10, 12.5)
    step = one.ticks(1 / m["fs"])
    stop = min(len(a) * step - 60 * T, (one.OFF.get(tag[2:], 10**6) - 30) * T)
    return a, step, stop


def signs(mark, traces):
    a, step, stop = traces[mark.tag]

    def ix(t):
        return -(-t // step)

    at = mark.at
    if at < 55 * H or at >= stop or not np.isfinite(a[ix(at - 55 * H) : ix(at)]).all():
        return None

    def energy(end):
        # Mean squared step length is monotone in RMS.
        part = a[ix(end - T) : ix(end)]
        assert len(part) >= 10
        return np.mean(np.sum(np.diff(part, axis=0) ** 2, axis=1))

    out = {}
    for shift in (-3, -1, 0, 1):
        for lag in (0, -30):
            end = at + (shift + lag - 2) * H
            out[shift, lag] = int(np.sign(energy(end) - energy(end - T)))
    return out


def prior(a, recs, ticks):
    return not any(
        b is not a and b.at <= a.at and max(b.clicks) >= a.at - ticks
        for b in recs[a.rec]
    )


def successor(a, recs):
    later = [b for b in recs[a.rec] if b.at > a.at]
    dt = min((b.at - a.at for b in later), default=0)
    first = [b for b in later if b.at == a.at + dt]
    if H <= dt <= 3 * T and len(first) == 1:
        return first[0]


def score_pairs(tables, name, traces):
    tags, recs = marks(tables, name)
    anchors = []
    totals = Counter()
    for x, y in combinations(sorted(tags), 2):
        if x[:5] != y[:5]:
            continue
        hits, counts, error = match(tags[x], tags[y])
        reverse, alt, _ = match(tags[x], tags[y], True)
        print(
            name,
            x,
            y,
            dict(counts),
            "max |s|",
            round(error, 7),
            "reverse",
            alt["raw"],
            len(reverse),
        )
        totals.update(counts)
        anchors.extend(hits)
    used = Counter(m.row for pair in anchors for m in pair)
    take = {}
    for a, b in anchors:
        if max(used[a.row], used[b.row]) > 1:
            totals["multi"] += 1
        elif a.role < 0 or b.role < 0:
            totals["missing"] += 1
        elif a.disputed or b.disputed:
            totals["disputed"] += 1
        else:
            assert a.role + b.role <= 1
            take[a.row, b.row] = (a, b)
    out = []
    for a, b in take.values():
        category = "single" if a.role + b.role else "external"
        totals[category] += 1
        pair = (a, b)
        c, d = [successor(m, recs) for m in pair]
        exchange = bool(
            category == "single"
            and c
            and d
            and (c.row, d.row) in take
            and (c.role, d.role) == (b.role, a.role)
        )
        repeat = bool(
            category == "single"
            and c
            and d
            and (c.row, d.row) in take
            and (c.role, d.role) == (a.role, b.role)
        )
        totals["switch"] += int(exchange)
        if not all(prior(m, recs, 22 * H) for m in pair):
            totals[category + " recent"] += 1
            totals["switch recent"] += int(exchange)
            continue
        edge = any(not any(r.at < m.at for r in recs[m.rec]) for m in pair)
        if edge:
            totals[category + " edge"] += 1
            totals["switch edge"] += int(exchange)
            continue
        left, right = [signs(m, traces) for m in pair]
        if left is None or right is None:
            totals[category + " sensor"] += 1
            totals["switch sensor"] += int(exchange)
            continue
        totals[category + " scored"] += 1
        joint = [[left[x, lag], right[y, lag]] for x, y in SHIFTS for lag in (0, -30)]
        out.append(
            dict(
                tags=[a.tag, b.tag],
                section=[a.rec, b.rec],
                rows=[a.row, b.row],
                at=[a.at, b.at],
                category=category,
                first=a.role - b.role,
                signs=joint,
                reply=[c.row, d.row] if exchange else [],
                same=[c.row, d.row] if repeat else [],
                delay=[c.at - a.at, d.at - b.at] if exchange else [],
                after=bool(exchange and c.at > a.clicks[-1] and d.at > b.clicks[-1]),
                clear=all(prior(m, recs, 52 * H) for m in pair),
            )
        )
    print(name, "funnel", dict(totals))
    return out


def agree(signs):
    return int(signs[0] * signs[1] > 0)


def summary(name, events):
    dates = defaultdict(list)
    for e in events:
        dates[e["tags"][0][:5]].append(e)
    if not dates:
        print(name, "empty")
        return
    diffs, shuffle, changes = [], [], []
    for day, rows in sorted(dates.items()):
        n = len(rows)
        near = [agree(r["signs"][0]) for r in rows]
        early = [agree(r["signs"][1]) for r in rows]
        # Uniform within-pair assignments preserve each tag's marginal changes.
        groups = defaultdict(list)
        for r in rows:
            groups[tuple(r["tags"]), r["first"]].append(r["signs"][0])
        expected = sum(
            Fraction(sum(agree((a[0], b[1])) for a, b in product(g, repeat=2)), len(g))
            for g in groups.values()
        )
        shuffle.append(expected / n)
        diff = [
            Fraction(
                sum(agree(r["signs"][k]) - agree(r["signs"][k + 1]) for r in rows), n
            )
            for k in range(0, len(SHIFTS) * 2, 2)
        ]
        diffs.append(diff[0])
        changes.append(diff)
        print(
            name,
            day,
            n,
            "near early",
            sum(near),
            sum(early),
            "gained lost",
            sum(a > b for a, b in zip(near, early)),
            sum(a < b for a, b in zip(near, early)),
            "re-paired count",
            round(float(expected), 4),
            "cells",
            sorted(map(len, groups.values())),
            "near signs",
            dict(Counter(tuple(r["signs"][0]) for r in rows)),
        )
    k = len(dates)
    flips = sum(
        sum(x * y for x, y in zip(diffs, s)) >= sum(diffs)
        for s in product((-1, 1), repeat=k)
    )
    deleted = [(sum(diffs) - v) / (k - 1) for v in diffs] if k > 1 else []
    score = [
        mean(
            Fraction(sum(agree(r["signs"][i]) for r in rows), len(rows))
            for rows in dates.values()
        )
        for i in [0, 1]
    ]
    print(
        name,
        len(events),
        k,
        "near earlier re-paired",
        np.round(list(map(float, score + [mean(shuffle)])), 6),
        "differences",
        np.round(np.mean(np.array(changes, float), axis=0), 6),
        "delete",
        np.round(list(map(float, deleted)), 6),
        "flips",
        flips,
        "of",
        2**k,
    )
    changed = [
        sum(agree(r["signs"][i]) != agree(r["signs"][0]) for r in events)
        for i in range(2, len(SHIFTS) * 2, 2)
    ]
    print(name, "near changed", changed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--other", action="store_true")
    parser.add_argument("--audit", type=Path)
    args = parser.parse_args()
    files, tables = one.inputs(args.data, args.other)
    traces = {tag: sensors(path, tag) for tag, path in files.items()}
    for name in ["S19A", "S01", "S81A"] if args.other else ["S19A"]:
        events = score_pairs(tables, name, traces)
        if args.audit and name == "S19A":
            with args.audit.open("x") as f:
                for r in events:
                    print(json.dumps(r), file=f)
        for label, rows in [
            ("exchange", [e for e in events if e["reply"]]),
            ("no-overlap", [e for e in events if e["after"]]),
            ("single", [e for e in events if e["first"]]),
            ("external", [e for e in events if not e["first"]]),
        ]:
            summary(name + " " + label, rows)
            summary(name + " " + label + " clear", [e for e in rows if e["clear"]])


if __name__ == "__main__":
    main()
