"""python3 maine.py list.csv sounds/: the other beat, in the Gulf of Maine. Three pulses 382 ms apart, again every 4 s."""
import csv, os, sys
from multiprocessing import get_context
import numpy as np
import pings


def one(r):
    os.makedirs(sys.argv[2], exist_ok=True); pings.listen((r, sys.argv[2])); name = f"{r['recorder']}_{r['stamp']}"
    z = np.load(os.path.join(sys.argv[2], name + '.npz')); t, n = z['t'][z['s'] >= 10], float(z['n']); best = (0,)
    for P in 4 + np.arange(-6, 7) * 3e-5:
        at = np.arange(int(n / P))[:, None] * P + np.arange(2000)[None] * P / 2000; hit = pings.near(t, at, .003).astype(np.int8)
        for j in (191, 192):
            h = (hit + np.roll(hit, -j, 1) + np.roll(hit, -2 * j, 1)) >= 2; c = h.sum(0); i = int(c.argmax())
            if c[i] > best[0]: best = (int(c[i]), P, 2 * j, h[:, i])
    k = np.flatnonzero(np.convolve(best[3], np.ones(10), 'same') >= 6)
    return [name, best[0], len(best[3]), f'{best[1]:.5f}', best[2], round(k[0] * best[1]) if len(k) else '', round(k[-1] * best[1]) if len(k) else '', round(n), str(z['sha'])]


if __name__ == '__main__':
    with get_context('fork').Pool(4) as p: R = p.map(one, list(csv.DictReader(open(sys.argv[1]))))
    print('recording,groups_heard,groups_possible,period,gap_ms,first_s,last_s,seconds,sha256')
    for r in R: print(*r, sep=',')
