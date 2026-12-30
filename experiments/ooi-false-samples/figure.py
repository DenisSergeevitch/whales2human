"""The picture of README.md: python3 figure.py HYDBBA302_20220210.nc OUT.png

The file is one of OOI's daily spectrograms: https://ooi-hmb-data.s3.us-west-2.amazonaws.com/hmb/2022/HYDBBA302/HYDBBA302_20220210.nc
"""

import hashlib
import pathlib
import sys

import h5py
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PIN = "8d9beecfd015381e41e23dabe3e724ac648ba051e8d7f9fd9bd721f6767aea52"
INK = "#334155"


def main(name, out):
    if hashlib.sha256(name.read_bytes()).hexdigest() != PIN:
        raise SystemExit("not the file that we read")
    f = h5py.File(name)
    hour = (f["time"][:] - f["time"][0]) / 3600
    hz, level = f["frequency"][:], f["psd"][:]
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#94a3b8", "xtick.color": INK, "ytick.color": INK})
    fig, a = plt.subplots(figsize=(9, 4.6))
    for first, colour, text in ((18, "#c2410c", "18:00 to 19:00, with the headers"), (20, "#1f5fa8", "20:00 to 21:00, without")):
        a.semilogx(hz, np.nanmedian(level[(hour >= first) & (hour < first + 1)], axis=0), color=colour, lw=1.6, label=text)
    a.set(xlim=(10, 32000), xlabel="Hz", ylabel="median level, dB re 1 µPa²/Hz")
    a.set_xticks([10, 100, 1000, 10000], ["10", "100", "1,000", "10,000"])
    a.grid(color="#e2e8f0", lw=0.8)
    a.set_axisbelow(True)
    a.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    for q in (63, 134, 1000, 5000, 20000):
        k = np.argmin(np.abs(hz - q))
        print(q, "Hz:", ", ".join(f"{np.nanmedian(level[(hour >= h) & (hour < h + 1), k]):.1f}" for h in (18, 20)), "dB")


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))
