#!/usr/bin/env python3
"""Do the minutes of two Norwegian tags begin together? For all pairs that were worn at the same time for an hour or more.

  python3 -I minutes.py S160W S148M      the files Supplementary_data.Rdata and Manuscript_mtab_etab.Rd. Needs NumPy and rdata, takes a few seconds

If they do not, and a program finds the next minute by its number (time // 60), then in one direction of the pair the sender's last minute is not over when the listener's next one begins.
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))     # python3 -I leaves this folder out
from plots import tables  # noqa: E402


def main(new, old):
    starts = {tag: np.sort(x[0][np.isfinite(x[0])]) for tag, x in tables(new, old).items()}
    second = {}
    for tag, t in starts.items():
        into = t % 60
        second[tag] = float(np.median(into))
        apart = np.abs(into - second[tag])
        if np.minimum(apart, 60 - apart).max() > .1:
            print(f"{tag}: its own minutes do not all begin at the same second")
    n = late = 0
    for a, b in itertools.combinations(sorted(starts), 2):
        both = (min(starts[a][-1], starts[b][-1]) - max(starts[a][0], starts[b][0])) / 3600
        if both < 1:
            continue
        x, y = second[a], second[b]
        n += 1
        late += abs(x - y) > .5
        over = f"by number the last minute of {a if x > y else b} runs {abs(x - y):4.1f} s into the next of {b if x > y else a}" if abs(x - y) > .5 else "together"
        print(f"{a} and {b}: {both:4.1f} h, their minutes begin at {x:4.1f} and {y:4.1f} s, {over}")
    print(f"{n} pairs, {late} of them do not begin together")


if __name__ == "__main__":
    if len(sys.argv) != 3 or "--help" in sys.argv:
        sys.exit(print(__doc__))
    main(*sys.argv[1:])
