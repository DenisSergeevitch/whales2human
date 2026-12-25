"""Second check: is the difference "after against before" of part 2 there when no recorder is ever deaf?
  python3 -I review_mirror.py N        N sets of 20 made-up days a row, from the first agent's own generator (placed.py fake), all days together"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, placed as p
for deaf in (0., .1):
    for rate in (60, 25):
        D = []
        for s in range(int(sys.argv[1])):
            rng = np.random.default_rng([s, int(100 * deaf), rate, 77]); D += [p.rows(p.fake(rng, deaf, rate)) for _ in range(20)]
        print('\nmade-up lists, deaf for 15 s in a share %.1f of cases, middle rate %d calls an hour' % (deaf, rate), flush=True); p.count([d for d in D if len(d)], nb=1000)
