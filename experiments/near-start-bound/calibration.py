"""False witnesses after splitting isolated codas and exact synthetic panels.

Run python3 -I experiments/near-start-bound/calibration.py D
where D holds S19A/ as in the plan. Standard library only.
"""

import csv
import hashlib
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TRIALS = 100


def isolated(root):
    """Keep full-table order. Any touch within REC disqualifies both rows."""
    path = Path(root, S19A)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"Unexpected file digest for {S19A}")
    calls = []
    records = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            marks = [float(row["TsTo"])]
            for k in range(1, min(40, int(float(row["nClicks"])))):
                marks.append(marks[-1] + float(row[f"ICI{k}"] or 0))
            records[row["REC"]].append(len(calls))
            calls.append(marks)
    excluded = set()
    for indices in records.values():
        indices.sort(key=lambda i: calls[i][0])
        for i, j in zip(indices, indices[1:]):
            # The next start tests for overlaps on the right. A nested
            # earlier call can extend across several starts on the left.
            if calls[j][0] <= calls[i][-1]:
                excluded.add(i)
        end = -math.inf
        for i in indices:
            if calls[i][0] <= end:
                excluded.add(i)
            end = max(end, calls[i][-1])
    return [t for i, t in enumerate(calls) if i not in excluded and len(t) >= 5]


def witness(w, o):
    """Nearest earlier-row mark to each mark of the later-starting row."""
    a, b = (w, o) if w[0] <= o[0] else (o, w)
    return any(.001 <= min(abs(u - v) for u in a) < .020 for v in b)


def passes(w, o):
    """Both #2357 screens against the paired wearer alone."""
    if any(v - .001 <= u <= v + .001 for v in o for u in w):
        return False
    if len(w) == len(o) and abs(w[0] - o[0]) <= 2:
        if all(abs((y - x) - (v - u)) <= .010
               for x, y, u, v in zip(w, w[1:], o, o[1:])):
            return False
    return True


def split_control(calls):
    """Each draw gives one random split and two auxiliary #2524 controls.

    Use the same split at both size minima and for the shared-mark variant.
    Apply the size minimum before copying one wearer mark to the other row.
    A separate stream supplies Gaussian errors on a complete duplicate.
    """
    splits = random.Random(2357)
    shared = random.Random(2358)
    copies = random.Random(2359)
    counts = defaultdict(lambda: [0, 0])
    sources = defaultdict(set)
    marked_sources = defaultdict(set)

    def add(key, source, marked):
        counts[key][0] += 1
        counts[key][1] += marked
        sources[key].add(source)
        if marked:
            marked_sources[key].add(source)

    def trial(kind, source, w, o, size):
        if size < 2:
            return
        marked = witness(w, o)
        stages = ["size"]
        if abs(o[0] - w[0]) < .150:
            stages.append("near")
            if passes(w, o):
                stages.append("screened")
        for minimum in (2, 3):
            if size >= minimum:
                for stage in stages:
                    add((kind, minimum, stage), source, marked)

    for i, t in enumerate(calls):
        for _ in range(TRIALS):
            w, o = [t[0]], []
            for click in t[1:]:
                (w if splits.random() < .5 else o).append(click)
            size = min(len(w), len(o))
            if size >= 2:
                trial("split", i, w, o, size)
                trial("shared", i, w, sorted(o + [shared.choice(w)]), size)
            duplicate = sorted(v + copies.gauss(0, .0003) for v in t)
            trial("duplicate", i, t, duplicate, len(t))

    print(f"Isolated S19A rows >=5 marks: {len(calls)}, {TRIALS} attempts per row.")
    print("Split seed 2357, shared mark 2358, Gaussian duplicate (SD 0.3 ms) 2359.")
    print("Size per side before sharing. Near adds |start difference| <150 ms.")
    print("Screened adds both pairwise vetoes. Sources count distinct input rows.")
    print("kind       min stage       marked   draws   fraction  sources_with_hit/sources")
    for kind in ("split", "shared", "duplicate"):
        for minimum in (2, 3):
            if kind == "duplicate" and minimum == 3:
                continue  # All full copies have at least five marks per side.
            for stage in ("size", "near", "screened"):
                key = (kind, minimum, stage)
                n, k = counts[key]
                fraction = f"{k/n:.6f}" if n else "NA"
                print(f"{kind:10} {minimum:3} {stage:10} {k:7} {n:7} {fraction:>10}"
                      f"  {len(marked_sources[key])}/{len(sources[key])}")


def binomial(n, p):
    """Integer numerators for Bin(n, p/1000) with denominator 1000**n."""
    return [math.comb(n, i) * p**i * (1000 - p)**(n-i) for i in range(n+1)]


def panels():
    """Convolve counts exactly. Round only when printing probabilities."""
    n = 116
    denominator = 1000**n
    print("\nSynthetic panels, independent witnesses. A cut is one false pair.")
    print("Below: 1 - (M/116)/.562 < cuts/116, with no truncation.")
    print("Exclude: M > 64, applying perfect specificity even if p_cut > 0.")
    print("cuts p_two p_cut            P(below)       P(exclude 52)")

    def probability(numerator):
        remainder = denominator - numerator
        if 0 < remainder < denominator // 100000:
            return f"1-{remainder/denominator:.8g}"
        return f"{numerator/denominator:.10g}"

    for cuts in (0, 52):
        for p_two in (562, 750, 950):
            for p_cut in (0, 10):
                mass = [0] * (n + 1)
                for i, a in enumerate(binomial(n - cuts, p_two)):
                    for j, b in enumerate(binomial(cuts, p_cut)):
                        mass[i + j] += a * b
                assert sum(mass) == denominator
                # A nominal .45 and the realized 52/116 give the same
                # integer boundary (M >= 36) for the second panel.
                below = sum(v for m, v in enumerate(mass)
                            if 1000 * m > 562 * (n - cuts))
                exclude = sum(mass[65:])
                assert cuts != 52 or p_cut != 0 or exclude == 0
                print(f"{cuts:4} {p_two/1000:.3f} {p_cut/1000:.3f}"
                      f" {probability(below):>19} {probability(exclude):>19}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -I calibration.py D")
    split_control(isolated(sys.argv[1]))
    panels()
