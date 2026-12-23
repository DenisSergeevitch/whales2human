"""Optional waveform check for the single separated May comparison."""
import argparse
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pause_direction import checked, may

CLIP = 'sw140b_Coda_27'
RATE = 60000
ROWS = (19, 20, 21, 73, 74, 75)


def peaks(samples, centers, width):
    shifts, ratios, clipped = [], [], []
    half = width*60
    for t in centers:
        local = samples[t-half:t+half+1]
        noise = samples[t-1200:t-300]
        assert len(noise) == 900 and len(local) == 2*half+1
        values = np.abs(local-local.mean())
        shifts.append(int(values.argmax())-half)
        ratios.append(values.max()/noise.std() if noise.std() else 0.)
        clipped.append(int(np.count_nonzero(abs(local) >= .999)))
    return shifts, round(float(min(ratios)), 5), clipped


def describe(tracks):
    edges, elapsed = [], []
    for w, n, r in (tracks[:3], tracks[3:]):
        g = [b-a for a, b in pairwise(n)]
        assert len(g) == 2 and min(g) > 0
        edges.append([min(g), max(g), sum(g)])
        elapsed.append(n[-1]-w[-1])
        print('gaps, difference, tie radius, W-N, wait (ms)',
              *(round(v/60, 6) for v in (*g, g[1]-g[0], abs(g[1]-g[0])/4,
                                         n[0]-w[-1], r[0]-n[-1])))
    change = [n[-1]-2*n[1]+n[0] for n in tracks[1::3]]
    print('opposite', change[0]*change[1] < 0,
          'ratios pass', all(4*max(x, y) <= 5*min(x, y) for x, y in zip(*edges)),
          'elapsed difference ms', round(abs(elapsed[0]-elapsed[1])/60, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    root = parser.parse_args().root
    manifest = Path(__file__).with_name('may-audio.sha256')
    hashes = {path: key for key, path in (s.split() for s in manifest.read_text().splitlines())}
    name = f'S04/{CLIP}.flac'
    audio = checked(root/name, hashes[name])
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(audio),
                                   '-f', 's16le', '-'])
    samples = np.frombuffer(raw, '<i2').astype(float)/32768
    tracks = []
    for m in may(root):
        if m.rec == CLIP and m.row in ROWS:
            t = [m.t]
            for gap in m.gaps:
                t.append(t[-1]+gap)
            tracks.append([round(v*RATE) for v in t])
    assert list(map(len, tracks)) == [7, 3, 7]*2
    print('worksheet')
    describe(tracks)
    for width in (2, 5):
        print('radius ms', width)
        moved = []
        for row, t in zip(ROWS, tracks):
            shifts, ratio, clipped = peaks(samples, t, width)
            print('row', row, 'shifts in samples', *shifts, 'min ratio', ratio,
                  'near limit by click', *clipped)
            moved.append([a+b for a, b in zip(t, shifts)])
        describe(moved)


if __name__ == '__main__':
    main()
