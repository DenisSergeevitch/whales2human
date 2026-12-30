"""Rebuild the predicted misses directly from powers. No detector or scoring imports.

Take clean common peak times and clip boundaries as given. Check the threshold
explanation at every position, including cases where no peak was lost.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import csv

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
F = 16000
S = butter(4, [2000, 7600], btype="bandpass", fs=F, output="sos")


def read(folder, stem):
    with (folder / (stem+".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def load(name, folder, pcm):
    loc, = [s.split()[1] for s in (HERE/"clips.sha256").read_text().splitlines() if name in s]
    if pcm:
        data = (folder/loc).read_bytes()
    else:
        import soundfile as sf
        start, = [int(r["start"]) for stem in ("selection", "held")
                  for r in read(HERE.parent/"six-in-mixtures", stem) if r["recording"] == name]
        path = folder / loc.replace(".pcm", ".flac")
        x, rate = sf.read(path, start=(start-4)*F, frames=126*F, dtype="int32")
        assert rate == F
        data = x.astype("<i4").view("u1").reshape(-1, 4)[:, 1:].copy().tobytes()
    assert sha256(data).hexdigest()+"  "+loc in (HERE/"clips.sha256").read_text().splitlines()
    b = np.zeros((len(data)//3, 4), "u1")
    b[:, 1:] = np.frombuffer(data, "u1").reshape(-1, 3)
    return b.view("<i4").reshape(-1, 4).astype("f4") / np.float32(2**31)


def power(x):
    p = np.zeros(len(x))
    for channel in x.T:
        p += sosfilt(S, channel).astype("f4").astype(float)**2
    # Each second contains 2000 eight-sample blocks, the first centred at its boundary.
    cells = np.pad(p[:-4], (4, 0)).reshape(126, 2000, 8).mean(axis=2)
    return p, np.median(cells, axis=1)


def proof(folder, results, pcm):
    anchors = read(results, "anchors")
    obs = {(r["host"], int(r["s"]), r["rule"], r["band"], int(r["sample"]))
           for r in read(results, "losses")}
    predicted = set()
    trials = Counter()
    bands = [("early", 0, 4000), ("late", 12000, F), ("next", F, 2*F),
             ("second", 2*F, 3*F), ("third", 3*F, 4*F)]
    ramp = np.hanning(159)[:80]
    window = np.r_[ramp, np.ones(6240), ramp[::-1]]
    for i, item in enumerate(anchors):
        k = item["host"]
        partner = anchors[i ^ 1]
        assert partner["pair"] == item["pair"]
        x, y = load(k, folder, pcm), load(partner["host"], folder, pcm)
        times = np.array(list(map(int, item["samples"].split())), dtype=int)
        p0, n0 = power(x)
        gain = (np.median(n0[4:-2])/np.median(power(y)[1][4:-2]))**0.5
        for phase in range(6):
            z = x.copy()
            seconds = range(3+phase, 117, 6)
            for s in seconds:
                cut = slice((s+4)*F+4800, (s+4)*F+11200)
                z[cut] += (y[cut]*window[:, None]*gain).astype("f4")
            p, nf = power(z)
            for s in seconds:
                for label, left, right in bands:
                    use = times[(s*F+left <= times) & (times < s*F+right)]
                    trials[k, label] += len(use)
                    for t in use:
                        sec = 4+t//F
                        loc = slice(t+4*F-4, t+4*F+4)
                        assert np.array_equal(x[loc], z[loc])
                        assert np.isclose(p[loc].mean(), p0[loc].mean(), rtol=1e-6, atol=0)
                        for rule, floor in (("current", nf[sec]), ("last", nf[sec-1]),
                                            ("three", sorted(nf[sec-3:sec])[1])):
                            if 10*np.log10(p[loc].mean()/floor) <= 11.8:
                                predicted.add((k, s, rule, label, t))
    assert all(int(r["n"]) == trials[r["host"], r["band"]] for r in read(results, "counts"))
    print("Opportunities per rule", sum(trials.values()))
    print("Predicted, observed, disagreements", len(predicted), len(obs), len(predicted ^ obs))
    for case in sorted(predicted ^ obs)[:10]:
        print("unexplained" if case in obs else "predicted only", case)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("folder", type=Path)
    a.add_argument("results", nargs="?", type=Path, default=HERE)
    a.add_argument("--pcm", action="store_true")
    args = a.parse_args()
    proof(args.folder, args.results, args.pcm)
