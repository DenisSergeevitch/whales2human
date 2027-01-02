"""Independent check of clock counts using power blocks from the unshifted waveform."""
from pathlib import Path
import argparse
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import F, load, power, read


def verify(folder, out, pcm):
    times = read(out, "clock-anchors")
    tab = read(out, "clock")
    total = 0
    window = np.ones(6400)
    window[:80] = np.hanning(159)[:80]
    window[-80:] = window[:80][::-1]
    for i, host in enumerate(times):
        k = host["host"]
        x = load(k, folder, pcm)
        y = load(times[i ^ 1]["host"], folder, pcm)
        g = np.sqrt(np.median(power(x)[1][4:-2])/np.median(power(y)[1][4:-2]))
        ticks = np.array(list(map(int, host["samples"].split())))
        lost = np.zeros((2, 3), int)
        n = 0
        for phase in range(6):
            z = x.copy()
            indices = []
            for s in range(3 + ((phase-3) % 6), 117, 6):
                l = (s+4)*F+4800
                z[l:l+6400] += (window[:, None]*g*y[l:l+6400]).astype("f4")
                dt = ticks-s*F
                indices.extend(ticks[((dt >= -8000) & (dt < 4000)) | ((dt >= 12000) & (dt < 64000))])
            p, nf = power(z)
            # Integrate the same samples with boundaries at half seconds. No padding.
            shifted = np.median(p[7996:-8004].reshape(125, 2000, 8).mean(axis=2), axis=1)
            n += len(indices)
            for t in indices:
                peak = p[t+4*F-4:t+4*F+4].mean()
                for j, floor in enumerate((nf, shifted)):
                    m = 4 + (t - j*8000)//F
                    v = np.array([floor[m], floor[m-1], np.median(floor[m-3:m])])
                    lost[j] += 10*np.log10(peak/v) <= 11.8
                    # Locator of the illustrative WIL8 counterexample in the report.
                    if k == "20190114T013454Z" and phase == 2 and t == 1225733:
                        print("WIL8", j*0.5, "s shift, Three dB", round(10*np.log10(peak/v[2]), 4))
        expected = [r for r in tab if r["host"] == k]
        assert len(expected) == 6 and all(n == int(r["n"]) for r in expected)
        assert lost.ravel().tolist() == [int(r["lost"]) for r in expected], (k, lost)
        total += n
    print("Clock check: all 144 file/rule/clock totals agree for", total, "opportunities per rule")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("out", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--pcm", action="store_true")
    a = p.parse_args()
    verify(a.folder, a.out, a.pcm)
