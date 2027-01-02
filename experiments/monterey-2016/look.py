"""One row of finds and the sound around it, from 3 MB instead of a day

    python3 look.py DAY SECOND PICTURE.png [SECONDS]

Draws the sound with the finds of both settings, and the rows of equal distances that make a day with whales. The noise levels stand at the same places as in the whole file, so the finds are those of the whole file.
"""

import sys

import numpy as np

import detector as d
import scan


def part(day, a, z):
    """The finds of both settings between two seconds of a day, and the sound"""
    url = scan.URL.format(*day.split("-"))
    at, size = scan.where(scan.fetch(url, 0, 4095))
    found, ears = {}, {}
    for name, k in (("NEW", d.NEW), ("OLD", d.OLD)):
        ear = d.Detector(k)
        block = max(0, int(a * d.RATE / k["hop"] / k["B"]) - 2)  # one block to begin with, one more as a guard
        ear.first = block * k["B"] // k["H"] * k["H"]
        ear.noise = [np.nan] * block
        ears[name] = (ear, block, ear.first * k["hop"])
    first = min(x[2] for x in ears.values())
    last = min(size // 3, int((z + 6) * d.RATE))
    x = scan.samples(scan.fetch(url, at + 3 * first, at + 3 * last - 1))
    for name, (ear, block, start) in ears.items():
        ear.push(x[start - first :])
        s, n, _ = ear.end()
        t = d.begin(s + block * ear.k["B"], ear.k)
        found[name] = t[(t >= a) & (t < z)], (n * ear.k["hop"] / d.RATE)[(t >= a) & (t < z)]
    return found, x, first / d.RATE


def rows(t):
    """The finds that stand in a row of six equal distances or more"""
    q = np.diff(t)
    q = np.round(np.where(q < 0.4, np.nan, q) / 0.25) * 0.25
    inside, i = np.zeros(len(t), bool), 0
    while i < len(q):
        j = i
        while j + 1 < len(q) and q[j + 1] == q[i]:
            j += 1
        if j - i + 1 >= 6 and 0.5 <= q[i] <= 2:
            inside[i : j + 2] = True
        i = j + 1
    return inside


def draw(day, a, z, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    found, x, first = part(day, a, z)
    fig, (top, low) = plt.subplots(2, 1, figsize=(14, 6), sharex=True, height_ratios=(5, 1), layout="constrained")
    top.specgram(x[int((a - first) * d.RATE) : int((z - first) * d.RATE)], NFFT=256, Fs=d.RATE, noverlap=192, cmap="magma", xextent=(a, z), vmin=np.nan)
    top.images[0].set_clim(*np.percentile(top.images[0].get_array(), (30, 99.8)))
    top.set(ylabel="Hz", ylim=(0, 8000), title=f"{day}, from {int(a // 3600):02d}:{int(a % 3600 // 60):02d}:{a % 60:04.1f} UTC")
    for y, (name, label) in enumerate((("NEW", "settings of the other years"), ("OLD", "settings of 2016"))):
        t = found[name][0]
        r = rows(t)
        low.vlines(t[~r], y + 0.1, y + 0.6, color="0.6", lw=1)
        low.vlines(t[r], y + 0.1, y + 0.9, color="tab:red", lw=1.6)
        print(f"{label}: {len(t)} finds, {int(r.sum())} of them in rows")
    low.set(yticks=(0.4, 1.4), yticklabels=("other years", "2016"), ylim=(0, 2), xlabel="seconds of the day. Red: in a row of six equal distances or more")
    fig.savefig(out, dpi=80)


if __name__ == "__main__":
    at = float(sys.argv[2])
    long = float(sys.argv[4]) if len(sys.argv) > 4 else 30
    draw(sys.argv[1], at - 3, at - 3 + long, sys.argv[3])
