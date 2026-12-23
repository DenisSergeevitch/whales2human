"""Render coded, label-free waveform plots for the blind IPI adjudication (Part 2 of audio-ipi-plan.md).

Each case image shows up to four clicks of one coda (highest SNR first):
band-passed waveform, envelope and every envelope peak with its time in ms
relative to the click's anchor, plus the click-averaged envelope
autocorrelation with its local maxima. No table value, audio estimate, focal
flag or source is drawn. Needs matplotlib (not used by the replay).

    python -I experiments/audio_ipi_cases.py --cases cases.csv --s04 "$D/S04" --s07 "$D/S07" \
        --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --out "$O/cases"

cases.csv: columns case,key (key as in audio_ipi.py views.csv).
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_ipi as ai  # noqa: E402


def draw(v, x, fs, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import find_peaks, hilbert, sosfiltfilt

    cues = [(i, ai.click(x, fs, t)) for i, t in enumerate(v["clicks"])]
    cues = [(i, c) for i, c in cues if c is not None]
    cues.sort(key=lambda ic: -ic[1]["snr_db"])
    show = cues[:4]
    fig, axes = plt.subplots(len(show) + 1, 1, figsize=(11, 2.1 * (len(show) + 1)), dpi=90)
    for ax, (i, c) in zip(axes, show):
        P = int(round(ai.CFG["pad"] * fs))
        ci = int(round(c["time"] * fs))
        lo, hi = ci - P, ci + P
        seg = sosfiltfilt(ai.bandpass(fs), x[max(lo, 0):hi])
        env = np.abs(hilbert(seg))
        t = (np.arange(len(seg)) + max(lo, 0) - ci) / fs * 1000
        m = (t >= -6) & (t <= 14)
        top = env[m].max()
        ax.plot(t[m], seg[m] / top, color="0.75", lw=0.6)
        ax.plot(t[m], env[m] / top, color="k", lw=0.9)
        e = env[m] / top
        noise = np.median(env[(t >= -14) & (t <= -7)]) / top if np.any((t >= -14) & (t <= -7)) else 0
        idx, _ = find_peaks(e, height=max(0.04, 3 * noise), distance=max(1, int(0.0004 * fs)))
        for k in idx:
            pos, val = ai.parabolic(e, int(k))
            tt = t[m][0] + pos / fs * 1000
            ax.annotate(f"{tt:.2f}", (tt, val), textcoords="offset points", xytext=(0, 3), ha="center",
                        fontsize=7, color="tab:red")
            ax.plot([tt], [val], "v", color="tab:red", ms=3)
        ax.set_xlim(-6, 14)
        ax.set_ylim(-1.05, 1.25)
        ax.set_xticks(np.arange(-6, 14.01, 1))
        ax.set_xticks(np.arange(-6, 14.01, 0.25), minor=True)
        ax.grid(which="major", color="0.6", lw=0.5)
        ax.grid(which="minor", color="0.88", lw=0.3)
        ax.tick_params(labelsize=7)
        ax.set_ylabel(f"click {i + 1}\nSNR {c['snr_db']:.0f} dB" + ("\nCLIPPED" if c["clipped"] else ""), fontsize=7)
    ax = axes[-1]
    good = [c for _, c in cues if c["snr_db"] >= ai.CFG["min_snr_db"]] or [c for _, c in cues]
    rbar = np.mean([c["ac"] for c in good], axis=0)
    lag = np.arange(len(rbar)) / fs * 1000
    ax.plot(lag, rbar, color="tab:blue", lw=1)
    for k in range(int(0.0009 * fs), len(rbar) - 1):
        if rbar[k] > rbar[k - 1] and rbar[k] >= rbar[k + 1] and rbar[k] >= 0.08:
            pos, val = ai.parabolic(rbar, k)
            ax.annotate(f"{pos / fs * 1000:.2f}", (pos / fs * 1000, val), textcoords="offset points",
                        xytext=(0, 3), ha="center", fontsize=7, color="tab:blue")
    ax.set_xlim(0, 8)
    ax.set_ylim(min(0, rbar[int(0.0009 * fs):].min()) - 0.05, 1.05)
    ax.set_xticks(np.arange(0, 8.01, 0.5))
    ax.grid(color="0.85", lw=0.4)
    ax.tick_params(labelsize=7)
    ax.set_ylabel("mean envelope\nautocorrelation", fontsize=7)
    ax.set_xlabel("ms (clicks: relative to the largest peak; bottom: lag)", fontsize=7)
    fig.suptitle(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cases", required=True)
    ap.add_argument("--s04", required=True)
    ap.add_argument("--s07", required=True)
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--s07-map")
    a = ap.parse_args()
    import soundfile as sf
    with open(a.cases, newline="") as f:
        cases = list(csv.DictReader(f))
    views = {v["key"]: v for v in ai.load_views(a.s04, a.s07, a.s19a, a.s07_map)}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    cache = {}
    for c in cases:
        v = views[c["key"]]
        if v["file"] not in cache:
            x, fs = sf.read(v["file"], always_2d=True)
            cache = {v["file"]: (x[:, 0].astype(np.float64), fs)}
        x, fs = cache[v["file"]]
        draw(v, x, fs, Path(a.out) / f"case_{int(c['case']):03d}.png", f"case {int(c['case']):03d}")


if __name__ == "__main__":
    main()
