#!/usr/bin/env python3
"""Looked at after the count, no vote: who clicks in the two recordings off Kauai that hold most of the false lines there?

    python3 one_whale.py PICTURE.png > one_whale.txt        reads four pieces of 300 s again (about 200 MB)

1. The list of clicks, and the strongest click in each GAP s of it. If one whale clicks alone, these are its straight clicks, and the gaps between them are even.
2. The lines and the false lines of the finder, with the whole list and with the strongest clicks only.
3. The picture: how loud it is before and after these clicks in half a minute, the median over all of them.
4. How far away is it? The echo off the surface alone tells it only if we know the depth of the whale (the test takes WHALE m). If the third repeat went to the ground first and then to the surface,
   the two delays tell distance and depth together. A guess that can be judged by the speed: no whale swims 5 m/s for minutes. And by one more way that follows from it with nothing left to choose: off the surface, the ground and the surface again.
5. What do the tones say, which know nothing of echoes? High ones less low ones, as in step 3, beside the whales of step 3 that are at most NEAR km away.

The places in the first 30 ms are probably the later pulses of the same click, which every sperm whale's click has: there are several at nearly even steps, and a flat ground would give one. T-3987 heard nothing from the ground here.
"""
import sys
import numpy as np
from scipy.optimize import fsolve
from scipy.signal import butter, find_peaks, sosfiltfilt

PIECES = [("p_kauai_a_05_20170323_045930", 4), ("p_kauai_a_05_20170323_045930", 5), ("p_kauai_a_05_20170323_045930", 6), ("p_kauai_a_05_20170415_084030", 7)]
GAP, FROM, TO, STEP = .35, -100., 400., .5                       # s; ms
SHOWN = 240., 270.                                               # s of the last piece, for the picture
NEAR = 2.                                                        # km, as in the count
WATER, MIC, WHALE = 721., 14.5, 430.                             # m: depth of the water and height of the microphone over the ground here (../rocky-islands/recorders.csv), depth of the whale taken in the test
PULSE, SURFACE, AGAIN = 14.5, 79.5, 300.                         # ms, places in that half minute, read from the printed list: a later pulse, the echo off the surface, and the third repeat


def around(y, T, fs, to=TO):
    """Loudness in dB over the noise from FROM to TO ms around the moments T, the median over them."""
    n = int(STEP * fs / 1e3); e = y[:len(y) // n * n].reshape(-1, n).mean(1); e = np.convolve(e, (.5, .5), "same"); lag = np.arange(int(FROM / STEP), int(to / STEP) + 1); i = (np.round(np.asarray(T) * 1e3 / STEP).astype(int)[:, None] + lag).clip(0, len(e) - 1)
    return lag * STEP, 10 * np.log10(np.median(e[i], 0) / np.median(e))


def courses(y, T, fs):
    """For 30 s every 20 s: delay of the echo off the surface (the loudest place 35 to 160 ms after the click) and of the third repeat (60 ms after that or more, the place that stands highest over the 20 ms around it), then the whale twice:
    distance and depth from both delays, and the distance from the first alone with the depth of the test. Last the delay of the fourth way, and how high the third and the fourth stand over the 20 ms around them (highest place within 8 ms)."""
    u = WATER - MIC; o = []
    for a in np.arange(0, T[-1] - 10, 20.):
        k = T[(T >= a) & (T < a + 30)]
        if len(k) < 10: continue
        ms, dB = around(y, k, fs, 700.); over = dB - np.convolve(dB, np.ones(41) / 41, "same"); q = (ms > 35) & (ms < 160); one = ms[q][np.argmax(dB[q])]; q = (ms > one + 60) & (ms < TO - 10); two = ms[q][np.argmax(over[q])]
        slant = lambda h, v: np.hypot(h, v); f = lambda v: (slant(v[0], u + v[1]) - slant(v[0], u - v[1]) - 1.5 * one, slant(v[0], 2 * WATER + u - v[1]) - slant(v[0], u - v[1]) - 1.5 * two); h, d = fsolve(f, (3000, 300)); r = slant(h, u - d); three = (slant(h, 2 * WATER + u + d) - r) / 1.5; high = lambda v: over[np.abs(ms - v) <= 8].max(); o.append((a + 15, one, two, r, d, (4 * u * WHALE - (1.5 * one) ** 2) / (3 * one), three, high(two), high(three)))
    return np.array(o)


def tones():
    """High tones less low ones of the lines of the last piece, and of the whales of step 3, out of the tables."""
    import csv, gzip, subprocess
    name, piece = PIECES[-1]; M = [r for r in csv.DictReader(gzip.open("new/minutes.csv.gz", "rt")) if r["recording"] == name]; y = np.mean([float(r["band4"]) - float(r["band2"]) for r in M])
    code = "import sys; sys.argv = ['', 'new']; import count_steps as c; P = {r['recording']: r['place'] for r in c.table('recordings')}; L = c.table('lines'); n = lambda k, s: sum(r['recording'] == k and r['sense'] == s for r in L)\nfor x in c.whales_away({k for k in {r['recording'] for r in L} if n(k, '1') >= c.LINES and n(k, '-1') <= c.TURNED * n(k, '1')}, P): print(x[2], x[3])"
    W = np.array([[float(v) for v in l.split()] for l in subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.splitlines()]); k = W[:, 0] <= NEAR
    print(f"   its tones of 25 to 40 kHz stand {y:.1f} dB beside those of 10 to 16 ({len(M)} minutes). Of the {k.sum()} whales of step 3 within {NEAR:.0f} km {(W[k, 1] <= y).sum()} is as dull or duller, of the {(~k).sum()} beyond {(W[~k, 1] <= y).sum()}, the nearest other one {np.sort(W[~k & (W[:, 1] <= y), 0])[0]:.1f} km away")


def main(out):
    import fainter as f, read_steps as rs, whale as w
    rs.load(); R = {r["recording"]: r for r in f.table("new", "recordings")}; band = butter(4, (3000, 12000), "bandpass", fs=w.FS, output="sos")
    print("recording and piece                | clicks listed, the strongest in each .35 s, gaps between these in s (quarter, half, three quarters) | lines, false: the whole list | the strongest only")
    for name, piece in PIECES:
        x = f.piece_of((R[name], piece)); z = w.clicks(x); t, s = z["t"], z["s"]; T = []
        for i in np.argsort(-s, kind="stable"):
            if all(abs(t[i] - u) > GAP for u in T): T.append(t[i])
        T = np.sort(T); k = np.isin(t, T); only = dict(L=z["L"], t=t[k], s=s[k]); g = np.percentile(np.diff(T), (25, 50, 75))
        print(f"   {name[2:]} {piece} | {len(t):5d} {len(T):5d}   {g[0]:.2f} {g[1]:.2f} {g[2]:.2f} | {len(rs.find(z)):3d} {len(rs.find(z, -1)):3d} | {len(rs.find(only)):3d} {len(rs.find(only, -1)):3d}", flush=True)
    y = sosfiltfilt(band, x.astype("f8")) ** 2; ms, dB = around(y, T[(T >= SHOWN[0]) & (T < SHOWN[1])], w.FS); p = find_peaks(dB, height=8, prominence=3)[0]
    B = [(round(a), round(b, 1)) for a, b, *_ in rs.find(z, -1) if abs(a - np.mean(SHOWN)) <= 15]
    print(f"\nThe last piece, {SHOWN[0]:.0f} to {SHOWN[1]:.0f} s, {((T >= SHOWN[0]) & (T < SHOWN[1])).sum()} of the strongest clicks: loudest places in ms after the click (dB over the noise): " + ", ".join(f"{ms[i]:.1f} ({dB[i]:.0f})" for i in p))
    print("False lines there (s, ms): " + ", ".join(f"{a} {b}" for a, b in B) + f". From the pulse at {PULSE} to the echo at {SURFACE} it is {SURFACE - PULSE:.0f} ms")
    c = courses(y, T, w.FS); v = lambda i: np.polyfit(c[:, 0], c[:, i], 1)[0]; print(f"\nHow far away? {len(c)} times 30 s of the last piece, first and last: echo off the surface {c[0, 1]:.1f} and {c[-1, 1]:.1f} ms, third repeat {c[0, 2]:.1f} and {c[-1, 2]:.1f} ms")
    print(f"   if the third went to the ground first and then to the surface: {c[0, 3] / 1e3:.1f} and {c[-1, 3] / 1e3:.1f} km away, {c[0, 4]:.0f} and {c[-1, 4]:.0f} m deep, so {abs(v(3)):.1f} m/s nearer and {abs(v(4)):.1f} m/s deeper\n   by the echo off the surface alone, {WHALE:.0f} m deep: {c[0, 5] / 1e3:.1f} and {c[-1, 5] / 1e3:.1f} km away, so {abs(v(5)):.0f} m/s nearer")
    print(f"   against it: the same way would give one more repeat, off the surface, the ground and the surface again, {c[0, 6]:.0f} to {c[-1, 6]:.0f} ms after the click. There the highest place stands {np.median(c[:, 8]):.1f} dB over its surroundings (median), the third repeat {np.median(c[:, 7]):.1f} dB")
    tones()
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10}); BLUE, ORANGE, INK, SOFT = "#257de0", "#f47230", "#191919", "#666666"; fig, ax = plt.subplots(figsize=(8.6, 3.9)); ax.plot(ms, dB, color=BLUE, lw=1.4); ax.set(xlim=(-60, 360), ylim=(-1, 42), xlabel="time after the straight click (ms)", ylabel="loudness over the noise (dB)")
    top = lambda v: dB[np.abs(ms - v) <= 1.5].max()
    for v, name, side, up in ((0, "straight", -5, 0), (PULSE, "its later pulses", 4, .5), (SURFACE, "off the surface", 6, 0), (SURFACE + 15, "with its pulses, too", 8, .5), (AGAIN, "ground, then surface?", -5, .5)): ax.text(v + side, top(v) + up, name, ha="right" if side < 0 else "left", color=INK)
    ax.annotate("", (PULSE, 35.5), xytext=(SURFACE, 35.5), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.4)); ax.text(SURFACE + 8, 34.6, f"{SURFACE - PULSE:.0f} ms: before the echo there is always another peak.\nWith time turned round that makes a line, and we count it as false", color=INK, va="center")
    for v in (PULSE, SURFACE): ax.plot([v, v], [top(v) + (3 if v == PULSE else .8), 36.5], color=ORANGE, lw=.8, ls=":")
    ax.set_title("One loud whale off Kauai, 15 April 2017: every click comes back several times", loc="left", color=INK, fontsize=11); ax.spines[["top", "right"]].set_visible(False); ax.grid(alpha=.25); ax.tick_params(colors=SOFT); fig.tight_layout(); fig.savefig(out, dpi=170)


if __name__ == "__main__": main(sys.argv[1])
