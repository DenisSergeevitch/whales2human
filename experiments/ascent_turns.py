"""Check the supplied heading against field rotations in the tag frame."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ascent_transfer import EXTRA, ascents, extra_pins, records


def measure(a, m, head):
    def length(x):
        return np.linalg.norm(x, axis=1)

    axis = a.mean(axis=0)
    if (not all(np.isfinite(x).all() for x in (a, m, head))
            or not np.linalg.norm(axis) or not length(m).min() or not length(a).min()):
        return 'invalid', ()
    axis /= np.linalg.norm(axis)
    plane = m-np.outer(m @ axis, axis)
    min_ratio = (length(plane)/length(m)).min()
    tilt = np.mean((a @ axis)/length(a) < np.cos(np.deg2rad(10)))
    if min_ratio < .2:
        return 'projection', (min_ratio, tilt)

    def turns(v):
        dot = (v[:-1]*v[1:]).sum(axis=1)
        cross = np.cross(v[:-1], v[1:]) @ axis
        return np.arctan2(cross, dot)/(2*np.pi)

    increments = turns(plane)
    step = np.max(abs(increments))
    quality = (min_ratio, tilt, step*360)
    if step >= .25:
        return 'jump', quality
    if tilt > .01:
        return 'tilt', quality
    net = increments.sum()
    minutes = increments.reshape(5, 600).sum(axis=1)
    sparse = turns(plane[::10]).sum()
    supplied = np.diff(np.unwrap(head)).sum()/(2*np.pi)
    passed = (abs(net) >= 10 and abs(abs(net)-abs(supplied)) <= .5
              and min(minutes*np.sign(net)) >= 1 and abs(net-sparse) <= .1)
    return 'pass' if passed else 'miss', (*quality, net, supplied, sparse, *minutes)


def main(root):
    flow = defaultdict(Counter)
    print('group tag end(s) gate, minimum projection, tilt fraction, max step (deg),',
          'field turns, supplied turns, 1 Hz turns, five minute totals')
    for pins in (None, extra_pins()):
        for tag, p, pitch, a, m, head in records(root, pins, ('M', 'head')):
            if m.shape != a.shape or head.shape != p.shape:
                raise ValueError(tag)
            for _, kind, i, _ in ascents(tag, p, pitch, a):
                group = 'additional' if tag in EXTRA else kind
                w = slice(i-3000, i+1)
                gate, values = measure(a[w], m[w], head[w])
                flow[group, tag[:3]][gate] += 1
                print(group, tag, i/10, gate, *(f'{x:.8f}' for x in values))
    for group in sorted({g for g, d in flow}):
        total = Counter()
        for (g, day), counts in sorted(flow.items()):
            if g == group:
                total.update(counts)
                print('date', g, day, dict(counts))
        print('total', group, dict(total), 'measurable', total['pass']+total['miss'], '/', total.total())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path)
    main(ap.parse_args().data)
