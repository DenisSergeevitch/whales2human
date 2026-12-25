"""T-492. Measure within-trial agreement with the GPS range direction."""
import argparse
import hashlib
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat


def read(root, trial, name):
    key = f"{trial}/{name}.mat"
    manifest = Path(__file__).with_name("sea-range.sha256")
    expected, = [row.split()[0] for row in manifest.read_text().splitlines()
                 if row.split()[1] == key]
    path = root / key
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input {key}")
    return loadmat(path, variable_names=[name])[name]


def blocks(r, d, threshold=0., deadband=0., keep=None):
    signs, reasons, jumps = {}, Counter(), []
    for i in range(0, len(r)-8, 9):
        if keep is not None and i not in keep:
            continue
        gps, cue = r[i:i+9], d[i:i+9]
        if not np.isfinite(gps).all() or not np.isfinite(cue).all() or min(gps) <= 0:
            reasons["invalid"] += 1
            continue
        x, y, z = (median(gps[j:j+3]) for j in (0, 3, 6))
        a, b, c = (median(cue[j:j+3]) for j in (0, 3, 6))
        if min(a, b, c) <= 0:
            reasons["zero delay"] += 1
            continue
        if abs(z-y) <= threshold:
            reasons["tie or too small"] += 1
            continue
        target = int(np.sign(z-y))
        acoustic = int(np.sign(b-c)) if abs(b-c) > deadband else 0
        signs[i] = (target, acoustic, int(np.sign(y-x)))
        jumps.append(abs(z-y))
    return signs, dict(reasons), jumps


def scores(signs):
    return tuple(sum(v[0]*v[k] for v in signs.values()) for k in (1, 2))


def run(root, trial):
    gps = read(root, trial, "Ranges_GT").ravel()
    delays = read(root, trial, "TDOA_measured")
    if delays.shape != (3, len(gps)):
        raise ValueError("unaligned columns")
    d = np.median(abs(delays), axis=0)
    d[~np.isfinite(delays).all(axis=0)] = np.nan
    signs, exclusions, jumps = blocks(gps, d)
    n = len(signs)
    print(trial, "columns", len(gps), "tail", len(gps) % 9,
          "scored", n, exclusions, "median |change|", median(jumps) if jumps else None)
    print("  first column: GPS / delay / previous GPS (+ farther, - closer, 0 abstain)")
    for i, triple in signs.items():
        delta = median(gps[i+6:i+9])-median(gps[i+3:i+6])
        print(" ", i+1, "".join({1: "+", -1: "-", 0: "0"}[x] for x in triple),
              "GPS change m", round(float(delta), 3))
    a, b = scores(signs)
    null = sorted(scores(blocks(gps, np.roll(d, k), keep=signs)[0])[0]
                  for k in range(len(d)))
    q95 = null[(95*len(null)-1)//100]
    print("  sums acoustic, trend, hold, shifted q95", a, b, 0, q95,
          "shifts >= observed", sum(x >= a for x in null), "/", len(null))
    if n > 1:
        omit = [scores({j: v for j, v in signs.items() if j != i}) for i in signs]
        print("  deletion margin over best baseline", min(x-max(0, y) for x, y in omit),
              max(x-max(0, y) for x, y in omit), "denominator", n-1)
    for name, values in (
            ("GPS >1 m", blocks(gps, d, threshold=1.)),
            ("delay deadband", blocks(gps, d, deadband=.1)),
            ("use next column", blocks(gps, np.r_[d[1:], np.nan])),
            ("use previous column", blocks(gps, np.r_[np.nan, d[:-1]]))):
        kept, reasons, _ = values
        print(" ", name, len(kept), scores(kept), reasons,
              "zero predictions", sum(t[1] == 0 for t in kept.values()))
    return n, {v[0] for v in signs.values()}, a > max(b, 0, q95)


def verdict(results):
    if min(n for n, _, _ in results) < 5 or len(set.union(*(s for _, s, _ in results))) < 2:
        return "inconclusive"
    return "pass" if all(ok for _, _, ok in results) else "fail"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    results = [run(args.root, f"Exp_{t}") for t in (260, 470, 790)]
    print("verdict", verdict(results))
    print("leave one trial out", [verdict(results[:i]+results[i+1:]) for i in range(3)])
