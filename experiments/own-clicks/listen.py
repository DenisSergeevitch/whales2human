#!/usr/bin/env python3
"""Every rapid call in stretches of four minutes, read straight from the public sound with ear.py.

    python3 listen.py LIST.csv KEEP PROCESSES        LIST: deployment,file,stretch (test.csv or practice.csv)

KEEP gets one pickle for each stretch: for each call the own clicks as PLACE reads them, with those that holes.py puts in (time t, level db, likeness to the others, colour), the places where a click could lie unseen,
what holes.py found, the detour of the echo off the surface, the same call as VOICE reads it from the same first row of clicks, the same call as second.py goes on after the first nine
clicks, and every arrival around it.
"""
import csv, functools, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np
from scipy.signal import butter

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(1, str(HERE.parent / "gulf-fast-start"))
import ear, holes, pacific, second, whale as gulf, words as W

STEP, FAINT = 240., 20.                           # s, one stretch; dB: calls past the opening of W01 from this loudness on are also read by the voice alone and by second.py
SOFT, BRIGHT = ((6e3, 10e3), (10e3, 16e3)), ((25e3, 40e3), (40e3, 60e3))       # Hz: dolphins have more in the second pair (rule 4 of ../gulf-fast-start/plan.md)


def sea(deployment): return gulf if deployment[:3] == "dep" else pacific


@functools.lru_cache(None)
def files(deployment): w = sea(deployment); return {w.stamp(n): (n, s) for n, s, *_ in w.recordings(deployment)}


HIGH = {w.F4: butter(4, 2500, btype="high", fs=w.F4, output="sos").astype("f4") for w in (gulf, pacific)}


def flat(x, w):
    """thinned to about 50 kHz and high-passed at 2.5 kHz"""
    y = w._thin(np.concatenate([np.zeros(28, "f4"), x, np.zeros(28, "f4")]), w.THIN, w.Q); gulf._high(y, HIGH[w.F4]); y[:200] = 0; return y


def colour(x, at, fs):
    """the louder of two high bands less the louder of two low ones, dB, for the clicks at samples `at` of the raw sound"""
    q = np.clip(np.asarray(at) - 128, 0, len(x) - 512); f = np.fft.rfftfreq(512, 1 / fs); z = np.abs(np.fft.rfft(x[q[:, None] + np.arange(512)] * np.hanning(512).astype("f4"), axis=1)) ** 2
    b = lambda bands: np.maximum(*(10 * np.log10(np.maximum(z[:, (f >= lo) & (f < hi)].sum(1), 1e-20)) for lo, hi in bands)); return b(BRIGHT) - b(SOFT)


def mend(y, fs, t0, s, O):
    """times, levels, hidden places of a row and what holes.py found in it; rows under nine clicks or 20 dB stay as they are"""
    t, db, H = s.t[O], s.db[O], ear.hidden(s, O); return holes.mend(y, fs, t0, s.noise, t, db, H) if len(t) >= W.WAIT and np.median(db[:9]) >= FAINT else (t, db, H, [])


def read(x, t0, w, first=-np.inf, last=np.inf):
    """the calls that begin between first and last in the raw sound x, whose first sample is at t0"""
    y = flat(x, w); s = ear.Sound(y, w.F4, t0); o = []
    for O, D, row in ear.calls(s, ear.PLACE):
        t = s.t[O]
        if not first <= t[0] < last: continue
        t, db, H, notes = mend(y, w.F4, t0, s, O); more = W.opening(np.diff(t)) is not None and np.median(db[:9]) >= FAINT; v, _, h, _ = mend(y, w.F4, t0, s, ear.grow(s, row, ear.VOICE)[0]) if more else (t, db, H, [])
        like = dict(zip(s.t[O], ear.every(s, O, D)[:, 0])); o.append(dict(t=t, db=db, like=np.array([like.get(q, np.nan) for q in t]), colour=colour(x, np.round((t - t0) * w.FS).astype(int), w.FS), hidden=H, holes=notes, echo=D, voice=v, voice_hidden=h, second=second.follow(y, w.F4, t0, t[:9]) if more else t, around=[(float(a), float(b)) for a, b in zip(s.t, s.db) if t[0] - 1 < a < t[-1] + 1.5]))
    return o, s


def one(a):
    d, stem, k, keep = a; w = sea(d); name, size = files(d)[stem]; q = pathlib.Path(keep) / f"{d}_{stem}_{k:02d}.pkl"
    if q.exists(): return q.name, -1
    for tries in range(4):
        try: tot = w.length(name); b = min(tot, STEP * (k + 1)); x, t0 = w.sound(name, size, max(0., STEP * k - 2), min(tot, b + 12)); break
        except Exception as e: err = repr(e)[:150]; time.sleep(1 + 2 * tries)
    else: return q.name, err
    o, _ = read(x, t0, w, STEP * k, b)
    for c in o: c["file"] = q.stem
    h = q.with_name("half_" + q.name); pickle.dump(o, open(h, "wb")); h.replace(q); return q.name, len(o)


def main(table, keep, procs):
    L = [r for r in csv.DictReader(open(table))]; pathlib.Path(keep).mkdir(parents=True, exist_ok=True); [files(d) for d in sorted({r["deployment"] for r in L})]; t = time.time(); n = 0; bad = 0
    with Pool(int(procs)) as pool:
        for i, (name, c) in enumerate(pool.imap_unordered(one, [(r["deployment"], r["file"], int(r["stretch"]), keep) for r in L])):
            if isinstance(c, str): bad += 1; print("failed", name, c, flush=True)
            else: n += max(c, 0)
            if i % 50 == 49: print(i + 1, "of", len(L), n, "calls", round(time.time() - t), "s", flush=True)
    print("finished", len(L), "stretches,", n, "calls,", bad, "failed,", round(time.time() - t), "s")


if __name__ == "__main__": main(*sys.argv[1:4])
