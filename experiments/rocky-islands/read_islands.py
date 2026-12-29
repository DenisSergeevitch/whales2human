#!/usr/bin/env python3
"""Reads whole recordings of the Pacific. What is kept of every whale and every minute is the same as in ../two-numbers/read_hours.py, and so are the steps.

    python3 read_islands.py hours.csv SETS [PROCESSES]        -> SETS/<recording>.pkl and .json; what is there already is not read again
    KEEP_CLICKS=1 python3 read_islands.py ...                 keeps the clicks as well (.npz, about 50 MB each), for laid_in_here.py
    LEAST=5 python3 read_islands.py ...                       the count with five minutes, which stands beside

Two things differ.
1. A recording is 30 pieces of 75 s put together, and most of these recorders rested between some of them. The sound shows no gap. Only the head of the file knows when each piece began (../deep-callers/rests.py).
   Here no sound is read across a rest, and every time is the true time since the start of the recording. So a whale is not followed across a rest as if there were none.
2. A whale needs three minutes, not five. The minutes lie half over each other, so that is two minutes of its clicks and not three. Set before the count, see the last note in plan.md and short_whales.py. Longer whales stay the same.
"""
import calendar, csv, json, os, pathlib, pickle, sys, tempfile, time, traceback
from multiprocessing import get_context
import numpy as np
import islands
import read_hours as rh, region, whale as w
from keep_clicks import PIECE, pack
from pairs import axis
from way import whale as follow
from whales import chains, minutes

LEAST = int(os.environ.get("LEAST", 3))          # minutes of a whale


def pieces(name):
    """Second in the file and UTC of the start of each piece, and last the second at which the file ends."""
    b = w.fetch(name, 0, 8000); i = b.index(b"harp") + 8; o, p = [], 0
    for k in range(i + 56, i + 56 + 32 * int.from_bytes(b[i + 36:i + 38], "little"), 32): y, mo, d, h, m, s = b[k:k + 6]; o.append((p / 2 / w.FS, calendar.timegm((2000 + y, mo, d, h, m, s)) + int.from_bytes(b[k + 6:k + 8], "little") / 1e3)); p += int.from_bytes(b[k + 12:k + 16], "little")
    return o + [(p / 2 / w.FS, np.nan)]


def runs(name):
    """Every stretch of sound without a rest: first and last second in the file, and what to add for the true time since the start of the recording."""
    P = pieces(name); o = []
    for (a, t), (b, _) in zip(P[:-1], P[1:]):
        late = t - P[0][1] - a
        if o and abs(late - o[-1][2]) < .05: o[-1][1] = b
        else: o.append([a, b, late])
    return o


def listen(name, size, data):
    """Every click, piece by piece and never across a rest; seconds of sound; rests; the time of each click, and how high the sound goes at it."""
    view = memoryview(data); far = w.fetch; w.fetch = lambda n, a, b: bytes(view[a:b]); w.HEAD.clear(); R, H = [], []
    try:
        n = w.length(name); S = runs(name)
        for a, b, late in S:
            for s in np.arange(a, min(b, n) - 20, PIECE): x, t0 = rh.cut(name, size, s, min(s + PIECE, b, n)); r = pack(w, x, True); R.append(dict(r, t0=t0 + late)); H.append((r["t"] + t0 + late, rh.tops(x, r)))
    finally: w.fetch = far; view.release()
    at, top = (np.concatenate(v) for v in zip(*H)); o = np.argsort(at); return R, n, len(S) - 1, at[o], top[o]


def one(j):
    dep, name, size, md5, out = j; t = time.time(); out = pathlib.Path(out); stem = f"p_{dep}_{w.stamp(name)}"; note = dict(recording=stem, deployment=dep, file=name, bytes=size)
    try:
        data, got, sha = rh.fetch(name, size); note.update(md5=got, sha256=sha, md5_right=got == md5); R, n, rests, at, top = listen(name, size, data); del data
        note.update(seconds=round(n, 2), rests=rests, clicks=len(at), loudest=round(float(top.max()), 4) if len(top) else 0., full=int((top >= rh.FULL).sum()))
        with tempfile.TemporaryDirectory(dir=out) as d: kept = pathlib.Path(d) / (stem + ".npz"); np.savez(kept, n=len(R), **{f"{q}{i}": v for i, x in enumerate(R) for q, v in x.items()}); del R; X, rate = minutes(kept); os.environ.get("KEEP_CLICKS") and kept.rename(out / kept.name)
        D = axis(rate)[2]; place, depth = region.place(stem + ".npz"), region.depth(stem + ".npz"); W = []
        for i, c in enumerate(chains(X, least=LEAST)): M = [rh.one_minute(X[q], rate, at, top) for q in c]; W.append(dict(follow(M, depth, region.mic(place), D), place=place, file=stem, whale=i, rate=rate, M=M))
        pickle.dump(W, open(out / (stem + ".pkl"), "wb")); note.update(minutes=len(X), whales=len(W), followed=sum(q["score"] >= 2 and q["tries"] < 3 for q in W))
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc()
    (out / (stem + ".json")).write_text(json.dumps(note)); return note | dict(took=round(time.time() - t))


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); todo = [(r["deployment"], r["file"], int(r["bytes"]), r["md5"], str(out)) for r in csv.DictReader(open(sys.argv[1])) if not (out / f"p_{r['deployment']}_{w.stamp(r['file'])}.json").exists()]; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); t = time.time()
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 3, maxtasksperchild=8) as pool:
        for i, n in enumerate(pool.imap_unordered(one, todo, 1), 1): print(i, "of", len(todo), n["recording"], n.get("error") or f"{n['rests']} rests, {n['clicks']} clicks, {n['whales']} whales, {n['followed']} followed, checksum {'right' if n['md5_right'] else 'WRONG'}", n["took"], "s;", round(time.time() - t), "s in all", flush=True)
