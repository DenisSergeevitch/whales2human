#!/usr/bin/env python3
"""Made-up echoes with a known tail, in quiet and in noise, with and without clicks of other whales: does smear.py give the tail back?

    python3 made_up.py > made_up.txt
"""
import sys
from multiprocessing import Pool

import numpy as np

import smear as s

STEP = np.exp(-.5 * ((np.arange(-8, 9) / s.FB * 1e3) / .35) ** 2)


def sound(tail, over, others, rng):
    """A minute of one whale. Every click has its own pulses, and an echo of about six small arrivals with delays by chance."""
    n, ms = int(rng.integers(30, 70)), float(rng.uniform(60, 400))
    E = np.zeros(int(62 * s.FB))

    def add(t, a):
        i = int(round(t * s.FB))
        if 8 <= i < len(E) - 9:
            E[i - 8:i + 9] += a * STEP

    t = np.sort(rng.uniform(1, 60, n))
    for at, loud in zip(t, 10 ** rng.normal(0, .25, n)):
        for d, a in ((0., 1.), (.0035, .15), (.007, .05), (.0105, .03)):
            add(at + d, a * loud)
        k = rng.poisson(6) + 1
        for d, a in zip(rng.exponential(tail, k), rng.exponential(1., k)):
            add(at + (ms + d) / 1e3, a / 6 * .12 * loud)
    for _ in range(rng.poisson(others * 60)):
        add(rng.uniform(0, 62), 10 ** rng.uniform(-2, .3))
    height = .12 / (1 + tail / .9)
    return dict(t=t, s=np.full(n, 30.)), E + height / 10 ** (over / 10) * rng.gamma(2., .5, len(E)), ms


def one(job):
    tail, over, others, seed = job
    z, E, ms = sound(tail, over, others, np.random.default_rng(seed))
    return job[:3], s.fit(s.course(z, E, 31., ms, 0.)[0])["T"]


if __name__ == "__main__":
    tails, noise, crowd = (1., 2., 4., 8., 16.), (10, 3, -3), (0, 2, 8)
    with Pool() as pool:
        R = pool.map(one, [(t, o, c, i) for t in tails for o in noise for c in crowd for i in range(60)], chunksize=20)
    print("Tail that smear.py gives back, ms, the middle of 60 made-up minutes")
    print("clicks of others a second / echo over noise, dB: " + "  ".join(f"{c}/{o:+d}" for c in crowd for o in noise))
    for t in tails:
        print(f"put in {t:4.0f}: " + "  ".join(f"{np.median([v for k, v in R if k == (t, o, c)]):5.1f}" for c in crowd for o in noise))
