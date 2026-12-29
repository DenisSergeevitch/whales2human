"""T-2858: can photo and depth clocks exclude a five-second error?"""
import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LABELS = ROOT / "experiments/behaviour-labels"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments/dive-order")]
import photographs
import s06

# March day, tags and wearer IDs in #4296 order, second camera lag (s),
# evaluation reference A minus B (centiseconds). See plan.md for provenance.
DATES = [
    (2, ("061b", "061c", "061a"), ("5586", "5712", "5719"), 148, 383384),
    (19, ("078a", "078b", "078c"), ("5151", "5133", "6070"), 154, 122422),
    (31, ("090a", "090b", "090c"), ("5560", "5151", "6058"), 0, 144972),
]
FLUKES = set("F NNF ESCF FF ESF SLOWF NN1F NN2F FFF NNFFCF F/D".split()) | {"NNF FCF"}
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
ERRORS = (10, 290, 380, 500, 3000)


def episodes(seconds):
    shots = sorted(set(seconds))
    kept = [s for i, s in enumerate(shots) if i == 0 or s-shots[i-1] > 20]
    groups = []
    for s in kept:
        if not groups or s-groups[-1][-1] > 180:
            groups.append([])
        groups[-1].append(s)
    return groups


def dives(p, on, off):
    x = p[:min(off, len(p)//10)*10].reshape(-1, 10)
    valid = (x >= -5) & (x <= 1300)
    good = valid.sum(axis=1) >= 6
    depth = np.full(len(x), np.nan)
    depth[good] = np.nanmedian(np.where(valid[good], x[good], np.nan), axis=1)
    edges = np.flatnonzero(np.diff(np.r_[False, depth > 5, False]))
    return [int(i) for i, j in edges.reshape(-1, 2)
            if i > on and depth[i-1] <= 5 and depth[i:j].max() >= 100]


def read_depth(folder, tag, pins, wear):
    name = "sw15_" + tag
    path = folder / (name + "prh10.mat")
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == pins[path.name]
    m = s06.loadmat(path, variable_names=["p", "fs"], repair=("faults", "end"))
    assert m["fs"].item() == 10
    on, off = wear[name]
    if tag == "078c":
        off = min(off, 16346)
    return dives(m["p"].ravel(), on, off)


def merge(intervals):
    """Union of closed intervals. Preserve gaps, even between adjacent integers."""
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def clock_sets(groups, starts, lag):
    """Best continuous clock sets, first intact then deleting each dive."""
    # Edges change only at integer seconds. Odd ticks represent open gaps.
    edges = defaultdict(set)
    for i, group in enumerate(groups):
        for j, start in enumerate(starts):
            for shot, shift in product(group, {0, lag}):
                center = shot + shift - start
                lo, hi = max(14400, center-5), min(63000, center+5)
                for tick in range(2*lo, 2*hi+1):
                    edges[tick].add((i, j))

    # Even the latest possible shot precedes the next episode by >10 s.
    # Feasible edges cannot cross. Take the earliest unused dive per episode.
    ordered = {tick: sorted(pairs) for tick, pairs in edges.items()}
    fits = []
    for lost in [None, *range(len(starts))]:
        best, winners = 0, []
        for tick, pairs in ordered.items():
            last_i = last_j = -1
            score = 0
            for i, j in pairs:
                if i > last_i and j > last_j and j != lost:
                    score += 1
                    last_i, last_j = i, j
            if score > best:
                best, winners = score, []
            if score and score == best:
                # A winning open gap includes both endpoints by closed tolerance.
                winners.append((tick//2, (tick+1)//2))
        fits.append((best, merge(winners)))
    return fits


def differences(x, y):
    """Local X time minus Y time equals Y camera start minus X camera start."""
    return merge((c-b, d-a) for (a, b), (c, d) in product(x, y))


def paired(left, right):
    for fits in (left, right):
        if fits[0][0] < 3 or any(n < 2 for n, _ in fits[1:]):
            return []
    return ([differences(x, right[0][1]) for _, x in left]
            + [differences(left[0][1], y) for _, y in right[1:]])


def inside(ranges, value):
    return any(lo*100 <= value <= hi*100 for lo, hi in ranges)


def decision(sets, ref, error=500):
    if not sets:
        return "abstain"
    if not all(inside(s, ref) for s in sets):
        return "reference lost"
    if any(inside(s, ref+shift) for s in sets for shift in (-error, error)):
        return "alternative retained"
    return "pass"


def show_ab(sets, ref, tags, starts):
    print("A-B intact", decision(sets[:1], ref), "with deletions", decision(sets, ref))
    if not sets:
        return
    print("reference retained", sum(inside(s, ref) for s in sets), "of", len(sets))
    omitted = [(tag, n+1) for tag, rows in zip(tags[:2], starts[:2]) for n in range(len(rows))]
    for (tag, n), spans in zip(omitted, sets[1:], strict=True):
        if spans != sets[0]:
            print("without", tag, "dive", n, spans)
    for error in ERRORS:
        for sign in (-1, 1):
            hits = [inside(s, ref+sign*error) for s in sets]
            print("shift %+g s" % (sign*error/100), "intact", hits[0],
                  "deletions retaining shift", sum(hits[1:]), "of", len(omitted))


def main(book, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions for the input checks")
    photos = photographs.rows(book)
    manifest = (LABELS / "inputs.sha256").read_text().splitlines()
    pins = {name: h for h, name in map(str.split, manifest)}
    path = LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == WEAR
    with path.open(encoding="utf8") as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f)}

    verdicts = []
    for day, tags, ids, lag, ref in DATES:
        date = f"2015-03-{day:02d}"
        groups = [episodes(r["s"] for r in photos if r["day"] == date
                           and r["whale"] == whale and r["part"] in FLUKES) for whale in ids]
        starts = [read_depth(folder, tag, pins, wear) for tag in tags]
        print(date, "camera lag", lag)
        fits = [clock_sets(g, d, lag) for g, d in zip(groups, starts)]
        for tag, g, d, f in zip(tags, groups, starts, fits):
            print(tag, "episodes dives matches", len(g), len(d), f[0][0])
        for i, j in combinations(range(3), 2):
            sets = paired(fits[i], fits[j])
            print(tags[i], tags[j], "intact", sets[0] if sets else "abstain",
                  "union", merge(span for s in sets for span in s))
            if (i, j) == (0, 1):
                show_ab(sets, ref, tags, starts)
                verdicts.append(decision(sets, ref))
        sensitivity = defaultdict(list)
        for shift in [0, *range(140, 160)]:
            sets = paired(*(clock_sets(groups[k], starts[k], shift) for k in (0, 1)))
            sensitivity[decision(sets[:1], ref), decision(sets, ref)].append(shift)
        for outcome, shifts in sensitivity.items():
            print("lag check intact/with deletions", *outcome, shifts)

    for omit in [None, 2, 19, 31]:
        kept = [v for (day, *_), v in zip(DATES, verdicts) if day != omit and v != "abstain"]
        print("omit", omit, "pass", kept.count("pass"), "of", len(kept))
    eligible = len(verdicts)-verdicts.count("abstain")
    print("Decision", "inconclusive" if eligible < 2 else
          "pass" if verdicts.count("pass") >= 2 else "retire")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("book", type=Path)
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    main(args.book, args.folder)
