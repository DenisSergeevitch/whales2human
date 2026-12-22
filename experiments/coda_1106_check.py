"""T-1106 independent stereo tally using rational times and full correlation."""
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfiltfilt

CASES = [(1368,7270,7257), (1369,6980,6971), (1369,7270,7257),
         (1392,6980,6971), (1392,7270,7257), (1212,4939,4962),
         (1217,4944,4968), (1266,4993,5005), (1301,5028,5053),
         (1359,5086,5114), (1366,5093,5116), (1401,5128,5147),
         (1403,5130,5149), (1405,5132,5120)]


def verify(wav, path):
    h = sha256()
    for i in range(1, 1502):
        h.update(sha256((wav/f"{i}.wav").read_bytes()).digest())
    if h.hexdigest() != "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea":
        raise ValueError("Check S07 release")
    if sha256(path.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Check S19A")
    with path.open(encoding="utf-8-sig") as f:
        return {int(r["codaNUM2018"]):r for r in csv.DictReader(f)}


def pos(r, offset):
    def nearest(z):
        z *= 120000
        return (1 if z >= 0 else -1)*((2*abs(z.numerator)+z.denominator-1)//(2*z.denominator))

    initial = Fraction(r["TsTo"]) - offset
    gaps = [Fraction(r["ICI"+str(k)]) for k in range(1, int(r["nClicks"]))]
    return np.array([nearest(t) for t in accumulate(gaps, initial=initial)])


def primary(x, events):
    squared = sosfiltfilt(butter(4, [1/30, .5], btype="band", output="sos"), x, axis=0)**2
    masks = []
    for row in squared.T:
        power = np.convolve(np.pad(row,(12,11), mode="symmetric"), np.ones(24)/24, "valid")
        peaks = np.convolve((power >= 100*np.median(power)).astype(int), np.ones(37), "valid")
        masks.append(set(np.flatnonzero(peaks)+18))
    valid = masks[0] & masks[1]
    candidates = sorted(set.intersection(*[{t-j for t in valid} for j in events]))
    return candidates[(len(candidates)-1)//2]


def allowed(loc, n, reference):
    return min(loc) >= 48 and max(loc) < n-48 and np.min(abs(loc[:, None]-reference)) >= 120


def rank(x, t, guard):
    values = []
    for k in range(1000):
        z = (t+k*len(x)//1000)%len(x)
        if not allowed(z, len(x), guard):
            assert k > 0
            continue
        matrix = x[z[:, None]+np.arange(-48, 49)]
        profiles = []
        for pair in matrix:
            left, right = (pair-pair.mean(axis=0)).T
            norm = np.sqrt((left@left)*(right@right))
            profiles.append(np.correlate(right,left,"full")[84:109]/norm if norm else np.zeros(25))
        fit = profiles[1]+profiles[3]
        j = int(abs(fit).argmax())
        values.append((profiles[0][j]+profiles[2][j])*(.5 if fit[j] >= 0 else -.5))
    return len(values)-1, *(round(float(v),7) for v in (values[0],
        sum(a>=values[0] for a in values)/len(values), values[0]-np.median(values[1:])))


def run(wav, path):
    table = verify(wav, path)
    for clip, a, b in CASES:
        with wave.open(str(wav/f"{clip}.wav")) as f:
            assert f.getnchannels()==2 and f.getframerate()==120000
            x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2).astype(float)
        origin = Fraction(table[a]["TsTo"])
        left, right = pos(table[a], origin), pos(table[b], origin)
        if a in (6980,7270):
            start = primary(x, left if a==6980 else np.delete(left,[1,3]))
            print("test", clip, start, *rank(x, right[1:5]+start, left+start))
            continue
        left, right = left+60000, right+60000
        for k in range(250,1000):
            places = (right[1:5]+k*len(x)//1000)%len(x)
            if allowed(places,len(x),np.concatenate((left,right))):
                break
        print("blank", clip, k, *rank(x, places, left))
        for i, j in zip(right[1:5], places):
            before, after = x[i-48:i+49].copy(), x[j-48:j+49]
            ratio = np.sqrt(after.var(axis=0).sum()/before.var(axis=0).sum())
            after += (before-before.mean(axis=0))*min(.5,2*ratio)
        print("inserted", clip, k, *rank(x, places, left))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
