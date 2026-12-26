"""The planned comparison of the real gain with the gains of strangers. strangers.py gps.csv"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import company as c


def gain(a):
    keep = c.test
    c.test = lambda D, *_: (0, 0, c.gain(*D[:4]))
    try:
        return c.strangers(a)[0]
    finally:
        c.test = keep


if __name__ == "__main__":
    real = c.gain(*c.table(c.rows(c.load(sys.argv[1])), "way")[:4])
    with ProcessPoolExecutor(6) as ex:
        g = np.array(list(ex.map(gain, [(sys.argv[1], "way", s) for s in range(5000, 5120)])))
    print(f"real gain {real:+.2%}; strangers set beside each other, 120 seas: median {np.median(g):+.2%}, 95% {np.percentile(g, 95):+.2%}; {np.mean(g >= real):.0%} of them reach the real one")
