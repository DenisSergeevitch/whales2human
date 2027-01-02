"""Diagnose why the target list lacks a nearby selected center."""

import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import hashlib
import importlib.util
from pathlib import Path

import numpy as np

GAP = 9600
CATEGORIES = ("rank", "neighbor", "both")


def checked(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"changed input: {path.name}")
    return data.decode().splitlines()


def reference(folder, table):
    source = folder / "score.py"
    checked(source, "ac761abbc4862f30e44da33ad64d77be1507b1f07219a3efe7defbce9a61cba8")
    checked(folder / "inputs.sha256", "84f1a22adc864d71a16f04665e02b3e3acbf6953e5ba36c92643477cf5eec57e")
    lines = checked(table, "adb70d772bbab0f78addf7f97189acdc371427db1cee35786930b3515bae629c")
    spec = importlib.util.spec_from_file_location("hydro_peaks", source)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    prior = {}
    for r in csv.DictReader(lines):
        key = r["stamp"], int(r["low_khz"]), int(r["high_khz"])
        prior[key] = int(r["local_ms"]), *(tuple(map(int, r[s].split())) for s in "AB")
    return base, prior


def obstacles(position, left, stop, winners, priority, size, gap):
    """Hold the earlier picks fixed. Pick 29 sets the cutoff but cannot block entry."""
    first = winners[:-1]
    distances = np.abs(first - position)
    blockers = first[np.minimum(distances, size - distances) < gap]
    rank = priority(position) <= priority(winners[-1])
    blocked = len(blockers) > 0
    if not (rank or blocked) or (blocked and priority(blockers[0]) <= priority(position)):
        raise ValueError("unexplained rejection or wrong selection order")
    category = "both" if rank and blocked else "rank" if rank else "neighbor"
    wrap_only = blocked and not np.any(distances < gap)
    full = False
    if blocked:
        # Only earlier winners whose masks reach the neighborhood matter.
        covered = np.zeros(stop - left, dtype=bool)
        for i in first:
            for center in (i - size, i, i + size):
                lo = max(left, center - gap + 1)
                hi = min(stop, center + gap)
                if lo < hi:
                    covered[lo-left:hi-left] = True
        full = bool(covered.all())
    return category, full, bool(wrap_only)


def target(base, block, offset, edges, old):
    start = 3 * base.F + offset * 48
    band = base.filtered(block - block.mean(), edges)[start:start + base.N]
    winners = base.select(band, base.K, GAP, 480)
    if tuple(sorted(winners)) != old:
        raise ValueError("different #5479 list")
    power = np.convolve(band**2, np.ones(49) / 49, "same")

    @lru_cache(None)
    def priority(i):
        # Division by the common window length cannot change the ordering.
        return sum(Fraction(float(v))**2 for v in band[i-24:i+25]), -int(i)

    @lru_cache(None)
    def inspect(center, radius):
        if np.any(np.abs(winners - center) <= radius):
            return None
        left = max(480, center - radius)
        stop = min(base.N - 480, center + radius + 1)
        # Keep 24 samples of context for the original exact tie resolver.
        start = left - 24
        scores = power[start:stop + 24].copy()
        scores[:24] = scores[-24:] = -np.inf
        best = start + base.best_center(scores, band[start:stop + 24], 24)
        return best, *obstacles(best, left, stop, winners, priority, base.N, GAP)

    return inspect


def classify(source, checks, shift, radius):
    """One matched pair contributes two half-units, split across missing sides."""
    for a in source[0]:
        for b in source[1]:
            if abs(a - (b - shift)) > 144:
                continue
            absent = []
            for side, point, inspect in zip("AB", (a, b), checks):
                hit = inspect(point, radius)
                if hit is not None:
                    absent.append((side, point, *hit))
            for row in absent:
                yield *row, 2 // len(absent)


def counts(events):
    tally = Counter()
    for _, _, _, category, full, wrap, weight in events:
        tally[category] += 1
        tally[category + "_weight"] += weight
        tally["full"] += int(full)
        tally["wrap"] += int(wrap)
    return tally


def collect(root, base, prior):
    pairs, primary = base.inputs(root)
    data = defaultdict(dict)
    for stamp, (device, path_a, path_b) in sorted(pairs.items()):
        panel = "primary" if stamp in primary else "reused"
        fixed = base.FIXED[device]
        _, a = base.read(path_a, base.F)
        _, b = base.read(path_b, 4 * base.F)
        for lower in (3, 6):
            for src, dest in ((20, 12), (12, 20)):
                local, *source = prior[stamp, lower, src]
                _, old_a, old_b = prior[stamp, lower, dest]
                edges = (lower * 1000, dest * 1000)
                checks = (target(base, a, 0, edges, old_a), target(base, b, fixed, edges, old_b))
                for clock, shift in (("fixed", 0), ("local", (local - fixed) * 48)):
                    for ms in (10, 5, 20):
                        key = panel, stamp[:8], lower, src, clock, ms
                        events = classify(source, checks, shift, ms * 48)
                        data[key][device, stamp] = counts(events)
    return data

def shares(panel):
    sizes = Counter(device for device, _ in panel)
    weighted = [sum(Fraction(c[k + "_weight"], sizes[d]) for (d, _), c in panel.items())
                for k in CATEGORIES]
    denominator = sum(weighted)
    return [v / denominator for v in weighted] if denominator else None


def verdict(main, safeguards):
    if None in main:
        return "unresolved"
    if min(main) <= Fraction(1, 2):
        return "failed"
    if None in safeguards or min(safeguards) <= Fraction(1, 2):
        return "unresolved"
    return "supported here"


def show(data):
    print("source high 20 = lost, 12 = gained")
    print("set date low source_high clock ms | links | missing endpoints rank neighbor both | fully_masked wrap_only | link shares %")
    primary, safeguards = [], []
    for key, panel in data.items():
        sample, _, _, src, clock, ms = key
        total = sum(panel.values(), Counter())
        links = sum(total[k + "_weight"] for k in CATEGORIES) // 2
        fractions = shares(panel)
        rates = " ".join(f"{100 * v:.4f}" for v in fractions) if fractions else "NA"
        print(*key, "|", links, "|", *(total[k] for k in CATEGORIES),
              "|", total["full"], total["wrap"], "|", rates)
        if sample == "primary" and src == 20:
            rank = fractions[0] if fractions else None
            safeguards.append(rank)
            if clock == "fixed" and ms == 10:
                primary.append(rank)
                omissions = []
                for omit in panel:
                    values = shares({k: c for k, c in panel.items() if k != omit})
                    omissions.append(values[0] if values else None)
                safeguards.extend(omissions)
                if None not in omissions:
                    print("omit one, rank only (%)", f"{100 * min(omissions):.4f}",
                          f"{100 * max(omissions):.4f}")
                else:
                    print("omissions include empty denominator")
    print("Rank alone majority", verdict(primary, safeguards))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path, help="54 verified WAVs")
    parser.add_argument("helper", type=Path, help="pinned #5476 experiments/hydro-peaks")
    parser.add_argument("table", type=Path, help="pinned #5479 peaks.csv")
    args = parser.parse_args()
    show(collect(args.wav, *reference(args.helper, args.table)))
