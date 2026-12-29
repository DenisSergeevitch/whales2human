"""Recount using published wide peaks and narrow cuts made by FFT convolution."""
from itertools import combinations
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
from scipy.signal import fftconvolve
import soundfile as sf


def narrow_cuts(times, x, taps):
    # Construct local upsampled snippets directly, with at least 90 low-rate
    # samples of context on each side. The symmetric kernel reaches only 80.
    pieces = []
    for t in times:
        start = round(t*16000)-32
        before = 90 + start%2
        origin = 25*((start-before)//2)
        p = x[origin:origin+7500]
        assert len(p) == 7500
        up = np.zeros(15000)
        up[::2] = 2*p
        filt = fftconvolve(up, taps, mode="same")
        pieces.append(filt[25*before::25][:384])
    return np.r_[np.concatenate(pieces), 0.], (384*np.arange(len(pieces))+32)/16000


def verify(folder):
    run = run_path(str(Path(__file__).with_name("check.py")))
    expected = {"Atlantic": [[40, 32, 27], [24, 15, 10]],
                "Pacific": [[24, 5, 6], [4, 2, 3]]}
    for engine, ocean, path, rows in run["inputs"](folder):
        counts = np.zeros((2, 3), int)
        for block, (a, b, _, sr) in enumerate(engine["parse_harp_blocks"](path)):
            truth = [r for r in rows if int(r["block_idx"]) == block]
            if not truth:
                continue
            truth.sort(key=lambda r: int(r["track_idx"]))
            x = sf.read(path, start=round(a*sr), stop=round(b*sr), dtype="float32")[0]
            t, z = engine["detect_clicks"](x, sr)
            tr = engine["find_echo_tracks"](t, z, len(x)/sr, float(truth[0]["z_h_m"]))
            assert len(tr) == len(truth)
            flags, spans = [], []
            for item, labels in zip(tr, truth):
                di, ei = t[item["di"]], t[item["ei"]]
                spans.append([di[0], di[-1]])
                n = len(di)//2
                times = [di[:n], ei[:n], ei[n:], di[n:]]
                wide = [float(labels[k+"_alt_ms"]) for k in ("d1", "e1", "e2", "d2")]
                narrow = []
                for u in times:
                    buf, ix = narrow_cuts(u, x, run["TAPS"])
                    value = engine["coherent_ipi"](ix, buf, 16000, (2000, 7400))[0]
                    narrow.append(round(value, 3))
                flags.append(np.array([wide, narrow]))
            del x
            for i, f in enumerate(flags):
                for j, g in enumerate(flags):
                    if i != j:
                        if abs(float(truth[i]["med_ici_s"])-float(truth[j]["med_ici_s"])) > .15:
                            continue
                        lo, hi = np.array([spans[i], spans[j]]).T
                        if min(hi)-max(lo) < 10:
                            continue
                    hits = (np.abs(f[:, :2]-g[:, 2:]) <= .15000001).sum(axis=1)
                    counts[int(i != j)] += np.r_[2, hits]
        assert counts.tolist() == expected[ocean], counts
        print(ocean, "own and alternatives, trials / wide / resampled", counts.tolist())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    verify(Path(sys.argv[1]))
