#!/usr/bin/env python3
"""A caller of the Gulf of Mexico looked at again: 1,920 s of 20190117_041506, "down" on the page of T-2871, level to the maintainer who compared our table with the sound.

    python3 gulf_again.py [picture.png]        reads 93 s of one recording from the archive and prints the scores of all lines through its echo, by the rules of ../gulf-fast-start

The picture: how loud it is so many thousandths of a second after a click, in steps of 5 s around the call. Whatever comes back at one delay stands out.
"""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "gulf-fast-start"))
import direction as d
import whale as w
from score import delay, key, load

CALL, PLACE, SPAN = "20190117_041506@1920.0210", "dep02_s3", 45.


def main(picture=None):
    r = next(r for r in load(str(pathlib.Path(d.__file__).with_name("whole.csv"))) if key(r) == CALL); name, size = next((n, s) for n, s, _ in w.recordings(PLACE) if w.stamp(n) == r["file"])
    mid = r["start"] + np.mean(np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])]) / 1e3; x, t0 = w.sound(name, size, mid - SPAN - 1, mid + SPAN + 1.5); z = w.clicks(x); t, s = z["t"], z["s"].astype("f8"); mid -= t0; ms = delay(r)
    q = np.flatnonzero((np.abs(t - mid) <= SPAN) & (s >= r["level"] - d.NEAR_DB)); n = int((ms + 2.6 * SPAN) / 1e3 / d.WIDTH) + 4; R = d.values(z["L"], t[q], s[q], t, s, n, 1); near = [int(round((ms + e) / 1e3 / d.WIDTH)) for e in (-3, 3)]
    def best(k, speeds):
        o = []
        for v in speeds:
            d.SPEEDS = np.array([v]); o.append(d.lines(R[k], t[q[k]] - mid, near)[0])
        return o
    V = np.round(np.arange(-.6, .61, .1), 1); print(f"{name}\n{len(q)} clicks within {SPAN:.0f} s of the call, own echo {ms:.1f} ms after a click. Score of the best line, by its speed in ms a second (6 is needed):")
    print("   " + "  ".join(f"{v:+.1f}: {b:.1f}" for v, b in zip(V, best(np.arange(len(q)), V))))
    W = d.WIDTH * 1e3; B = np.arange(-45, 46, 5.); lo, hi = int((ms - 22) / W), int((ms + 22) / W); M = np.full((hi - lo, len(B) - 1), np.nan); print("Where the echo stands, in steps of 5 s (loudest delay from 132 to 176 ms, and how far it stands out):")
    for i in range(len(B) - 1):
        k = (t[q] - mid >= B[i]) & (t[q] - mid < B[i + 1])
        if k.sum() >= 2: M[:, i] = np.nanmean(R[k][:, lo:hi], 0) * np.sqrt(k.sum()); a = np.convolve(np.nan_to_num(M[:, i]), np.ones(3) / 3, "same"); print(f"   {B[i]:+4.0f} s  {k.sum():3d} clicks  {(lo + np.argmax(a)) * W:6.1f} ms  {a.max() / np.nanstd(a):.1f}")
    if picture:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, a = plt.subplots(figsize=(9, 5.4)); a.imshow(np.nan_to_num(M), origin="lower", aspect="auto", extent=(-45, 45, lo * W, hi * W), cmap="Blues", vmin=0); a.plot([-45, 45], [ms - .3 * 45, ms + .3 * 45], color="#eb6834", lw=1.6, label="our line: 0.3 ms later every second"); a.plot([-45, 45], [ms, ms], color="#6b6a63", lw=1.2, ls=":", label="level"); a.plot(0, ms, "o", color="#0b0b0b", ms=7, ls="", label="the call and its echo")
        a.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5, borderaxespad=.2); a.set_xlabel("seconds from the call"); a.set_ylabel("thousandths of a second after a click"); a.set_title("One caller of the Gulf, looked at again: one whale on its way down, or two?", loc="left", fontsize=11.5, pad=26)
        [a.spines[k].set_visible(False) for k in ("top", "right")]; fig.tight_layout(); fig.savefig(picture, dpi=110)


if __name__ == "__main__": main(*sys.argv[1:2])
