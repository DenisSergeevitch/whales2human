#!/usr/bin/env python3
"""Where is the whale? The judge: arrival times at all microphones, no echo.

The tracker is not ours. It is the one that @abarsegov published in T-1254 (../adeon/bahamas.py), taken unchanged.

    tracks(times)                the whales of its main(): rows of time s, x, y, z m (down is minus), and m between the places by odd and by even clicks
    tracks(times, microphones)   the same for the four microphones and ten minutes of the practice
"""
import importlib.util, itertools, pathlib
import numpy as np

FILE = pathlib.Path(__file__).resolve().parent.parent / "adeon" / "bahamas.py"
_s = importlib.util.spec_from_file_location("theirs", FILE); theirs = importlib.util.module_from_spec(_s); _s.loader.exec_module(theirs)


def clicks(x):
    """clicks() of ../adeon/bahamas.py for sound in the memory."""
    s = theirs.signal; fs = 48000; y = s.sosfiltfilt(s.butter(4, [3000, 15000], "band", fs=fs, output="sos"), x.astype(np.float32)); e = s.sosfiltfilt(s.butter(2, 400, fs=fs, output="sos"), y ** 2); n = len(e) // fs
    noise = np.repeat(np.median(e[:n * fs].reshape(n, fs), 1), fs); noise = np.r_[noise, np.full(len(e) - len(noise), noise[-1])]; return s.find_peaks(10 * np.log10(np.maximum(e, 1e-9) / np.maximum(noise, 1e-9)), height=10, distance=int(.02 * fs))[0] / fs


def tracks(times, microphones=None, long=1200):
    if microphones is not None:                      # practice: other microphones, other water, ten minutes
        long = 600; ns = dict(__name__="practice"); exec(compile(FILE.read_text().replace("1200 - WINDOW", f"{long} - WINDOW"), str(FILE), "exec"), ns); ns["PLACE"] = microphones; ns["PAIRS"] = list(itertools.combinations(range(len(microphones)), 2))
        lo, hi = microphones.min(0), microphones.max(0); g = np.stack(np.meshgrid(np.arange(lo[0] - 3000, hi[0] + 3001, 100), np.arange(lo[1] - 3000, hi[1] + 3001, 100), np.array([-400, -800, -1200]), indexing="ij"), -1).reshape(-1, 3).astype(float); points, delay = g, np.linalg.norm(g[:, None] - microphones[None], axis=2) / ns["GRID_SPEED"]
    else: ns = vars(theirs); points, delay = theirs.grid()
    rng, chance = np.random.default_rng(0), []
    for _ in range(4): slid = [np.sort((t + s) % long) for t, s in zip(times, rng.uniform(30, long - 100, len(times)))]; chance += [s for s, _ in ns["chains"](ns["peaks"](slid, points, delay), 3)]
    found = ns["chains"](ns["peaks"](times, points, delay), 8 if microphones is None else 1); print("best chain of places by chance", round(max(chance)), "chains found", [round(s) for s, _ in found]); return ns["join"]([ns["segment"](times, p) for s, p in found if s >= 2 * max(chance)])
