"""Direct FIR at absolute frame indices, then enumerate line intersections."""
import hashlib
import sys
import wave
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np


def admits(boxes, constant=False):
    # The boundary of a feasible slope interval occurs at two endpoints.
    slopes = {0}
    if not constant:
        for i, j in combinations(boxes, 2):
            for x, y in product(boxes[i], boxes[j]):
                slopes.add(Fraction(x-y, i-j))
    for slope in slopes:
        residuals = [(l-slope*t, h-slope*t) for t, (l, h) in boxes.items()]
        if max(x for x, y in residuals) <= min(y for x, y in residuals):
            return True
    return False


def measure(f, u, cutoff):
    assert u+179 <= cutoff
    f.setpos(u-180)
    raw = np.frombuffer(f.readframes(360), "<i2").reshape(360, 2).astype(float)
    if np.max(abs(raw)) >= 32767:
        return None
    j = np.arange(-24, 25)
    taps = (0.54 + 0.46*np.cos(np.pi*j/24)) * (
        13/24*np.sinc(13/24*j) - 1/8*np.sinc(j/8))
    # Direct sum, no filtering of the remainder of the recording.
    def cut(half, channel):
        indices = 180 + np.arange(-half, half)[:, None] - j
        return (raw[indices, channel]-raw[indices-1, channel]) @ taps

    x, y = cut(36, 0), cut(136, 1)
    valid = []
    for pos in range(201):
        z = y[pos:pos+72]
        norm = (x @ x)*(z @ z)
        if norm > 0 and (x @ z)**2 >= .49*norm:
            valid.append(pos-100)
    if valid:
        return min(valid)-2, max(valid)+2
    return None


def main(directory):
    wav = directory / "SpermSurvey.wav"
    table = Path(__file__).resolve().parents[1] / "stereo-spacing/output.txt"
    assert hashlib.sha256(wav.read_bytes()).hexdigest() == "3b10094ad7d7c6a5a2656f8bf2f04026882e8e147b92892e1994880b814286e5"
    assert hashlib.sha256(table.read_bytes()).hexdigest() == "8af656712aacc9d13b5ba43d31b148711df35e3dcd173e8b08e6145138dc9116"
    total = 0
    with wave.open(str(wav)) as f:
        for line in table.read_text().splitlines()[85:96]:
            t, block, age, a0, a, b0, b = map(int, line.split()[1:8])
            at = t-age
            groups = [[t-b-b0, t-b, t], [at-a-a0, at-a, at]]
            points = {u: measure(f, u, t+1200) for triplet in groups for u in triplet}
            if None in points.values():
                print(t, "unresolved")
                continue
            fixed = all(admits({u: points[u] for u in group}, True) for group in groups)
            joint = admits(points)
            total += int(fixed and not joint)
            print(t, "two fixed", fixed, "joint affine", joint,
                  "B then A oldest first", *points.values())
    print("splits", total, "of 11")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
