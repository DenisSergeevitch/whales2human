"""T-1106. Does stereo coherence transfer between positions of a weak train?"""
from collections import Counter
import csv
from decimal import Decimal as D, ROUND_HALF_DOWN
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FS = 120000
# Primary and neighbour codaNUM2018 from the T-789 calibration table.
CAL = {1212:(4939,4962), 1217:(4944,4968), 1266:(4993,5005),
       1301:(5028,5053), 1359:(5086,5114), 1366:(5093,5116),
       1401:(5128,5147), 1403:(5130,5149), 1405:(5132,5120)}
TARGETS = {"A":(6980,6971), "B":(7270,7257)}


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S19A")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {int(row["codaNUM2018"]):row for row in csv.DictReader(f)}


def expected(rows, keys):
    a, b = [rows[k] for k in keys]
    assert (a["Tag"], a["REC"]) == (b["Tag"], b["REC"])
    def ticks(r):
        t = D(r["TsTo"])-D(a["TsTo"])
        out = []
        for j in range(int(r["nClicks"])):
            if j:
                t += D(r[f"ICI{j}"])
            out.append(int((t*FS).to_integral_value(ROUND_HALF_DOWN)))
        return np.array(out)
    return ticks(a), ticks(b)


def starts(x):
    sos = butter(4, [2000,30000], fs=FS, btype="bandpass", output="sos")
    p = uniform_filter1d(sosfiltfilt(sos, x, axis=0)**2, 24, axis=0)
    possible = (maximum_filter1d(p, 37, axis=0) >= 100*np.median(p, axis=0)).all(axis=1)
    possible[:18] = possible[-18:] = False
    return possible


def shifts(c, n, protected):
    all_pos = (c+np.arange(1000)[:, None]*n//1000)%n
    edge = (all_pos >= 48) & (all_pos < n-48)
    away = abs(all_pos[:, :, None]-protected) >= 120
    return all_pos, edge.all(axis=1) & away.all(axis=(1, 2))


def evaluate(x, primary, centers):
    positions, ok = shifts(centers, len(x), primary)
    assert ok[0] and min(centers) >= 48 and max(centers) < len(x)-48
    v = x[positions[ok, :, None]+np.arange(-48, 49)]
    v -= v.mean(axis=2, keepdims=True)
    denom = np.linalg.norm(v, axis=2, keepdims=True)
    v /= np.where(denom > 0, denom, 1.)
    profiles = np.stack([(v[:, :, max(0,-k):97-max(0,k), 0] *
                          v[:, :, max(0,k):97-max(0,-k), 1]).sum(axis=2)
                         for k in range(-12,13)], axis=2)
    discover = profiles[:, 1::2].mean(axis=1)
    held = profiles[:, ::2].mean(axis=1)
    lag = abs(discover).argmax(axis=1)
    direction = np.where(discover[np.arange(len(lag)), lag] < 0, -1, 1)
    score = held[np.arange(len(lag)), lag]*direction
    rank = (1+sum(score[1:] >= score[0]))/len(score)
    gain = score[0]-np.median(score[1:])
    passed = len(score) >= 901 and rank <= .01 and gain >= .15
    return (int(lag[0])-12, int(direction[0]), len(score)-1,
            *(round(float(z), 7) for z in (score[0], rank, gain)), bool(passed))


def insert(x, origin, reference):
    destination, allowed = shifts(reference[1:5], len(x), np.r_[origin, reference])
    k = int(np.flatnonzero(allowed[250:])[0]+250)
    trial = x.copy()
    for t, u in zip(reference[1:5], destination[k]):
        patch = x[t-48:t+49]
        patch = patch-patch.mean(axis=0)
        before = x[u-48:u+49]
        ratio = np.linalg.norm(before-before.mean(axis=0))/np.linalg.norm(patch)
        trial[u-48:u+49] += min(.5, 2*ratio)*patch
    return trial, destination[k], k


def main(wav, retag, directory):
    archive = run_path(str(directory/"recipient/clips.py"))
    archive["check"](wav)
    group = {i:k for k, files in archive["components"](wav).items() for i in files}
    rows = load(retag)
    total = Counter()
    for clip in (1368, 1369, 1392, 1404, *CAL):
        fs, raw = archive["pcm"](wav, clip)
        assert fs == FS and raw.shape[1] == 2
        x = raw.astype(float)
        if clip in CAL:
            origin, ref = [FS//2+t for t in expected(rows, CAL[clip])]
            changed, dest, shift = insert(x, origin, ref)
            for label, v in (("blank", x), ("inserted", changed)):
                result = evaluate(v, origin, dest)
                print(label, clip, group[clip], shift, *result)
                total[label] += int(result[-1])
            continue
        possible = starts(x)
        for label, keys in TARGETS.items():
            origin, ref = expected(rows, keys)
            template = origin if label == "A" else origin[[0,2,4,5,6]]
            hits = np.flatnonzero(possible)
            for offset in template[1:]:
                hits = hits[hits+offset < len(x)]
                hits = hits[possible[hits+offset]]
            total[label] += len(hits)
            if not len(hits) or clip == 1404:
                print("skip", clip, group[clip], label, len(hits))
                continue
            base = hits[(len(hits)-1)//2]
            result = evaluate(x, origin+base, ref[1:5]+base)
            print("test", clip, group[clip], label, len(hits), base, *result)
            total["positive"] += int(result[-1])
    assert (total["A"], total["B"]) == (904,1254)
    assert len({group[k] for k in CAL}) == 9
    assert not {group[k] for k in CAL} & {group[k] for k in (1368, 1369, 1392)}
    print("totals", dict(total))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent)
