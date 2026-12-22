"""T-789. Move the same five marks across the full stereo clip in 24 orders."""
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from hashlib import sha256
from itertools import accumulate, permutations
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import powers, wham
import quietjoin_spectra as reference


# WhAM file, S19A line (header is 1), coda, tag.
CONTROLS = [(1258, 56, 4985, "sw061b"), (1260, 58, 4987, "sw061b")]
QUERIES = [(1492, 2186, 7132, "sw090a"), (1494, 2404, 7345, "sw090b"),
           (1499, 2128, 7066, "sw090a")]
CHECK = {p: s for p, s in reference.HASHES.items() if p not in ("S07/493.wav","S07/494.wav")}
CHECK.update({
    "S07/1492.wav": "446b7ce42eeaf7a1c31b43b4c9e5b16673188c04c799d881ef2e9af5a0663831",
    "S07/1494.wav": "da26b7e17a004fdb244c82647e97ddacba385a100d6ec893f33b09a63d9874f3",
    "S07/1499.wav": "8121f8f4f957a595541cf3d64b4e79d128ce05cc74bf2c9d58ab0d21618d8d90",
})


def peaks(fs, samples):
    # T02 energy and an explicit convolution, checked in quietjoin_edges.
    primary, other = powers(samples, fs)
    width = 2*round(fs*.00015)+1
    x, y = primary[:,1:], other[:,1:]
    assert x.shape[1]==2 and np.all(np.median(x,axis=0)>0)
    pooled = maximum_filter1d(x/np.median(x,axis=0),width,axis=0).min(1)
    windows = np.lib.stride_tricks.sliding_window_view(y,width,axis=0)
    check = windows.max(2)/np.median(y,axis=0)
    return pooled[width//2:-(width//2)], check, width//2


def scan(i, row, fs, samples):
    raw = tuple(Decimal(row[f"ICI{k}"]) for k in range(1,5))
    assert len(set(raw))==4 and min(raw)>0
    both, check, radius = peaks(fs, samples)
    # Test all origins with five complete search windows.
    scores, second = {}, {}
    for order in permutations(range(4)):
        tick = (round(raw[k]*10**7) for k in order)
        offsets = [reference.nearest(t*fs,10**7) for t in accumulate(tick,initial=0)]
        size = len(both)-offsets[-1]
        assert size>0
        trace = np.minimum.reduce([both[k:k+size] for k in offsets])
        best = int(np.argmax(trace))
        score = trace[best]
        scores[order] = score
        # Rebuild with decimal time, separate channels, independent energy
        # calculation and threshold intersections over all possible starts.
        direct = [int((sum((raw[k] for k in order[:j]),Decimal(0))*fs)
                      .to_integral_value(ROUND_HALF_DOWN)) for j in range(5)]
        assert direct==offsets
        def passing(t):
            good = (check>=t).all(1)
            return np.flatnonzero(np.logical_and.reduce([good[j:j+size] for j in direct]))
        v = np.stack([check[j:j+size] for j in direct])
        alt = np.min(v,axis=(0,2)).max()
        second[order] = alt
        assert len(passing(alt)) and not len(passing(np.nextafter(alt,np.inf)))
        assert best in passing(alt)
        np.testing.assert_array_equal(passing(100),np.flatnonzero(trace>=100))
        if order==(0,1,2,3):
            anchor = radius+best
            fixed = trace[fs//2-radius]
            print("scan", i, fs, size, anchor, round(anchor/fs,8),
                  "fixed", round(fixed,6), "origins passing 100", len(passing(100)))
    forward = scores[0,1,2,3]
    reverse = scores[3,2,1,0]
    rank = sum(t>=forward*(1-1e-9) for t in scores.values())
    assert rank == sum(t>=second[0,1,2,3]*(1-1e-9) for t in second.values())
    print("maximum relative score discrepancy",i,fs,
          max(abs(scores[k]/second[k]-1) for k in scores))
    competitor = max(v for k,v in scores.items() if k!=(0,1,2,3))
    print("order",i,fs,"forward reverse best-other margin rank",
          *[round(x,6) for x in (forward,reverse,competitor,forward-competitor)],rank)
    return anchor, bool(forward>=100 and rank==1)


def main(root):
    for name, digest in CHECK.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))
    ref = reference.library(root)
    timed, spectral = [], []
    for i,n,key,tag in CONTROLS+QUERIES:
        row = rows[n]
        assert row["Tag"]==tag and int(row["codaNUM2018"])==key and int(row["nClicks"])>=5
        rate, data = wham.pcm(root/"S07",i)
        control = i in (1258,1260)
        assert rate==(120000 if control else 48000)
        signals = [(rate,data.astype(float))]
        if control:
            signals.append((48000,resample_poly(signals[0][1],2,5,axis=0)))
        for fs, samples in signals:
            origin, ok = scan(i,row,fs,samples)
            shape = None
            if key in ref[0]:
                shape = all(reference.evaluate(i,fs,samples[:,1],origin,row,key,ref))
            else:
                print("missing reference",key)
            if control:
                timed.append(ok and abs(origin-fs//2)<=fs//500)
                spectral.append(shape)
            else:
                print("query",i,"timing",ok,"spectrum",shape)
    print("controls timing and spectrum",timed,spectral)


if __name__=="__main__":
    main(Path(sys.argv[1]))
