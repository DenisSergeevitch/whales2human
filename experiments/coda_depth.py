"""A necessary source-distance inequality for the depth joins in #488."""
import argparse
from decimal import Decimal
from pathlib import Path
from runpy import run_path

import numpy as np

PAIR = run_path(str(Path(__file__).with_name("pair_range.py")))
TICKS = 10000  # 0.1 ms
SAMPLE = TICKS // 10
SHIFT = 112700


def tick(t):
    v = Decimal(str(t))*TICKS
    if v != int(v):
        raise ValueError("unexpected start precision")
    return int(v)


def depths(links, a, b):
    ta = np.array([tick(x["ta"]) for x in links])
    tb = np.array([tick(x["tb"]) for x in links])
    # Floor indices can change only on one of these residues modulo 1000.
    residues = np.unique(np.r_[-ta, SHIFT-tb] % SAMPLE)
    cuts = np.concatenate([np.arange(k, SHIFT+1, SAMPLE) for k in residues])
    cuts = np.unique(np.r_[0, cuts, SHIFT])
    x = cuts[:, None]
    ia = np.vstack([ta, ta+x]) // SAMPLE
    ib = np.vstack([tb, tb+x-SHIFT]) // SAMPLE
    if ia.min() < 0 or ib.min() < 0 or ia.max() >= len(a) or ib.max() >= len(b):
        raise ValueError("uncovered depth")
    gaps = abs(a[ia].astype(float)-b[ib].astype(float))
    if not np.isfinite(gaps).all():
        raise ValueError("missing depth")
    return ta, tb-ta, cuts, gaps


def bounds(inputs, signs, ppm=50, epsilon=.001, depth_error=2., speed=1500):
    t, lag, _, gaps = inputs
    left, right = np.where((signs[:, None] == 1) & (signs[None, :] == -1))
    if not len(left):
        raise ValueError("no opposite credit")
    delta = (lag[left]-lag[right] + ppm*1e-6*abs(t[left]-t[right]))/TICKS
    z = np.maximum(0., gaps-depth_error)
    h = (z[:, left]+z[:, right]-speed*(delta+2*epsilon))/4
    return np.maximum(0., h), left, right


def difference(h):
    peak = h.max(axis=1)
    return float(peak[1:].min()-peak[0])


def describe(links, inputs, signs, **assumptions):
    h, i, j = bounds(inputs, signs, **assumptions)
    peak = h.max(axis=1)
    cuts = inputs[2]
    print("  unshifted, split min/max, min contrast",
          peak[0], peak[1:].min(), peak[1:].max(), difference(h))
    for row in (0, 1, len(cuts), 1+np.argmin(peak[1:]), 1+np.argmax(peak[1:])):
        k = h[row].argmax()
        print("  x", "original" if row == 0 else cuts[row-1]/TICKS,
              "H", peak[row], "A rows", links[i[k]]["ra"], links[j[k]]["ra"])
    return h, i, j


def main(root):
    pairs, _, marks = PAIR["link"](PAIR["read"](root))
    links, _ = PAIR["direct"](pairs, marks)
    a, b = (PAIR["load_depth"](root, tag) for tag in ("091a", "091b"))
    for episode in PAIR["bouts"](links["091a", "091b"]):
        if PAIR["score"](episode)["kind"] != "two-way":
            continue
        signs = np.array([x["s"] for x in episode])
        inputs = depths(episode, a, b)
        print("bout", episode[0]["ra"], "calls", len(episode), "splits", len(inputs[2]))
        h, i, j = describe(episode, inputs, signs)
        print("  opposite-credit pairs", len(i))
        deletions = [(difference(h[:, (i != k) & (j != k)]), x["ra"])
                     for k, x in enumerate(episode)]
        print("  leave one: min and max with excluded A row", min(deletions), max(deletions))
        rotations = [difference(bounds(inputs, np.roll(signs, k))[0])
                     for k in range(len(episode))]
        print("  rotations min max count >3 total", min(rotations), max(rotations),
              sum(v > 3 for v in rotations), len(rotations))
        print("  stress")
        describe(episode, inputs, signs, ppm=100, epsilon=.002,
                 depth_error=4., speed=1536)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
