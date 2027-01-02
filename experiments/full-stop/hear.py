#!/usr/bin/env python3
"""Reads the stretches of T-3250 once more with its unchanged program, and keeps for every row when each click comes, how the row ends, and its voice.

    python3 hear.py LIST.csv KEEP PROCESSES        LIST: deployment,file,stretch (stretches.csv of wanted.py, or ../own-clicks/practice.csv)

KEEP is a folder of your own. It gets one pickle for each stretch. No other sound is kept. Rows under five clicks or 18 dB over the noise are left out.
Of the sound it keeps the average click of the odd and of the even clicks of a row (voice.py). For comparison it also makes the voices of T-3086 (../who-calls-next/voice.py).
Many recorders of the Pacific rest inside their files. The seconds at which they rested come from the head of the file (../deep-callers/rests.py)."""
import csv, importlib.util, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "own-clicks")]
import listen, ear, pacific, second, words as W                      # the programs of T-3250


def program(name, path): s = importlib.util.spec_from_file_location(name, HERE.parent / path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


V, OLD, REST = program("voice_new", "full-stop/voice.py"), program("voice_3086", "who-calls-next/voice.py"), program("rests", "deep-callers/rests.py"); REST.w = pacific

LEAST, FAINT = 5, 18.                                                # clicks; dB over the noise
FROM, TO = -44, 400                                                  # samples around a click that T-3086 keeps


def letters(y, t0, t, fs):
    """the voice of T-3086 of the clicks at times t in the thinned sound y that begins at t0: two strings of letters, odd clicks and even clicks"""
    at = np.round((t - t0) * fs).astype(int); at = at[(at + FROM >= 0) & (at + TO <= len(y))]
    return tuple(map(OLD.write, OLD.rows(y[at[:, None] + np.arange(FROM, TO)], fs))) if len(at) >= 4 else None


def rows(x, t0, w, first, last):
    """the rows that begin between first and last in the raw sound x, whose first sample is at t0"""
    y = listen.flat(x, w); s = ear.Sound(y, w.F4, t0); o = []
    for O, D, row in ear.calls(s, ear.PLACE):
        t, db, H, _ = listen.mend(y, w.F4, t0, s, O); level = float(np.median(db[:9]))
        if not first <= t[0] < last or len(t) < LEAST or level < FAINT: continue
        opens = W.opening(np.diff(t)) is not None; word, _, read, _, left = W.judge(t, H) if opens else ("", 0, "", None, None); half = len(t) // 2
        on = int((second.follow(y, w.F4, t0, t[:9]) > t[-1] + .02).sum()) if opens and len(t) >= 9 and level >= listen.FAINT else 0
        o.append(dict(t=np.asarray(t, "f8"), level=level, colour=float(np.median(listen.colour(x, np.round((t[:9] - t0) * w.FS).astype(int), w.FS))), opens=opens, word=word, left=left, goes_on=on, voice=V.pair(y, t0, t, db, w.F4), fs=w.F4, letters=letters(y, t0, t, w.F4),
                      halves=[V.pair(y, t0, t[q], db[q], w.F4) for q in (slice(0, half), slice(len(t) - half, None))] if len(t) >= 16 else None))
    return o


def one(a):
    d, stem, k, keep = a; w = listen.sea(d); q = pathlib.Path(keep) / f"{d}_{stem}_{k:02d}.pkl"; err = ""
    if q.exists(): return q.name, -1
    for tries in range(5):
        try:
            name, size = listen.files(d)[stem]; b = min(w.length(name), listen.STEP * (k + 1))
            if b <= listen.STEP * k: x = None; rests = []; break       # the file ends before this stretch
            rests = REST.rests(REST.pieces(name)).tolist() if w is pacific else []; x, t0 = w.sound(name, size, max(0., listen.STEP * k - 2), min(w.length(name), b + 12)); break
        except Exception as e: err = repr(e)[:150]; time.sleep(1 + 2 * tries)
    else: return q.name, err
    o = rows(x, t0, w, listen.STEP * k, b) if x is not None else []; h = q.with_name("half_" + q.name); pickle.dump(dict(rows=o, end=b, rests=rests), open(h, "wb")); h.replace(q); return q.name, len(o)


if __name__ == "__main__":
    L = list(csv.DictReader(open(sys.argv[1]))); keep = sys.argv[2]; pathlib.Path(keep).mkdir(parents=True, exist_ok=True); [listen.files(d) for d in sorted({r["deployment"] for r in L})]; t = time.time(); n = bad = 0
    with Pool(int(sys.argv[3])) as p:
        for name, c in p.imap_unordered(one, [(r["deployment"], r["file"], int(r["stretch"]), keep) for r in L]):
            if isinstance(c, str): bad += 1; print("failed", name, c, flush=True)
            else: n += max(c, 0)
    print(f"{len(L)} stretches, {n} rows, {bad} failed, {time.time() - t:.0f} s")
