"""Last sensitivity tests on the selected minute, after the primary scan."""
from itertools import combinations
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, correlate, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detect
import paths as p


def curve(y, near, far, t):
    ref = y[near][t-400:t+400]
    x = y[far][t-15900:t+15900]
    return correlate(x, ref, mode='valid', method='fft')/np.sqrt((ref @ ref)*detect.energy(x, 800))


def challenge(pts, curves, error):
    losses = []
    for i, j in combinations(range(3), 2):
        u, v = curves[i], curves[j]
        dt = abs(pts[i].t-pts[j].t)/p.HZ
        width = floor((2*error+42.25*(dt+.002))*p.MS)
        best = maximum_filter1d(v, 2*width+1, mode='constant', cval=-1)
        loss = np.maximum(u.max()-u, v.max()-best)
        loss[(u < .50) | (best < .50)] = np.inf
        losses.append((float(loss.min()), (i+1, j+1)))
    print('lag error', error, 'best score loss and pair', min(losses), 'all', losses)


def test(folder):
    name = next(iter(p.FILES))
    path = folder/(name+'.flac')
    detect.check(path)
    cfg = p.config(name)
    links = p.join(*p.inputs(folder, name), cfg, 0)
    w, = [w for w in p.scan(links) if w.time == 57]
    rows = sum(w.groups, [])
    with sf.SoundFile(path) as f:
        start = 55*p.HZ-p.HZ//10
        f.seek(start)
        raw = f.read()
    for side, (near, far, _) in enumerate(cfg[:2]):
        tri, _ = max(p.triangles(rows, side), key=lambda x: x[1])
        pts = sorted(rows[i][side] for i in tri)
        y = {j: sosfiltfilt(detect.BAND, raw[:, j]) for j in (near, far)}
        curves = [curve(y, near, far, x.t-start) for x in pts]
        assert all(c.argmax()-15500 == x.lag for c, x in zip(curves, pts))
        print('side', 'AB'[side], 'peaks', [float(c.max()) for c in curves])
        for error in (.15, .30):
            challenge(pts, curves, error)
    del raw, y
    for freq in ((2000, 18000), (4000, 15000)):
        sets = {'A': [], 'B': []}
        band = butter(4, freq, 'bandpass', fs=p.HZ, output='sos')
        for key, t, l1, _, d, margin in detect.measure(path, band):
            sets[key].append(p.Point(t, l1, d, margin))
        links = p.join(sets['A'], sets['B'], cfg, 0)
        print('band', freq, 'links', len(links), flush=True)
        for t in (43.25, 57.):
            subset = [x for x in links if t <= x[0].t/p.HZ < t+2]
            print('window', t, 'A times and delays',
                  ' '.join(f'{a.t/p.HZ:.6f}/{a.d:.3f}' for a, _ in subset))
            found = list(p.groups(subset))
            if not found:
                print('case', t, 'no triple')
            for d, g in found:
                print('case', t, np.round(d, 3), list(map(len, g)), p.costs(sum(g, [])))


if __name__ == '__main__':
    test(Path(sys.argv[1]))
