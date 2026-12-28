#!/usr/bin/env python3
"""Reads whole hourly recordings. For every whale and every minute it keeps how much comes back at each delay after the click.

    python3 read_hours.py hours.csv SETS [PROCESSES]        -> SETS/<recording>.pkl and .json; what is there already is not read again

1. The file is fetched whole. Its MD5 must be the one the archive gives, its SHA-256 is written down.
2. In pieces of 375 s: every click of 28 dB or more over the noise, and its likeness with the 20 ms after it (../seabed-copy/keep_clicks.py).
3. The clicks of one whale are those with one line of echoes off the sea surface. The likenesses of two clicks at most 3 s apart are multiplied, delay by delay: what is common to them stays (../seabed-copy/whales.py, pairs.py).
4. The way of the ground's echo through the minutes of a whale (../seabed-copy/way.py).
5. own: the same product close to the click itself, 0 to 2.2 ms. So a perfect copy of the click would look.
6. full: the share of the clicks of a minute that reach the end of the recorder's scale. Such a click is cut off, and its echo would seem too strong.
"""
import base64, csv, hashlib, json, os, pathlib, pickle, sys, tempfile, time, traceback
from multiprocessing import get_context
import numpy as np
import gulf
import region, whale as w
from keep_clicks import PIECE, pack
from pairs import NEAR, axis, shares
from way import whale as follow
from whales import chains, minutes

STEP, FULL = 64 << 20, .98                             # bytes in one request; part of the scale from which a click counts as cut off


def fetch(name, size):
    """The whole file, its MD5 as the archive writes it, its SHA-256."""
    b = bytearray(size); m, s = hashlib.md5(), hashlib.sha256()
    for a in range(0, size, STEP): z = min(a + STEP, size); d = FROM_ARCHIVE(name, a, z); b[a:z] = d; m.update(d); s.update(d)
    return b, base64.b64encode(m.digest()).decode(), s.hexdigest()


FROM_ARCHIVE = w.fetch


def cut(name, size, a, b):
    """Sound from second a to second b, to the sample."""
    x, t0 = w.sound(name, size, a, b); i, j = int(round((a - t0) * w.FS)), int(round((b - t0) * w.FS)); return x[max(0, i):j].copy(), t0 + max(0, i) / w.FS


def itself(x, c, rate):
    """Mean product of two clicks at most 3 s apart, in the 2.2 ms after the click, in steps of about .05 ms. The first step begins at the peak."""
    k = round(.05 * rate / 1e3); n = int(2.2 * rate / 1e3) // k * k; t = np.asarray(x["at"]); T = (np.abs(t[:, None] - t[None]) <= NEAR).astype("f4"); np.fill_diagonal(T, 0); y = c[:, :n]; return ((y.conj() * (T @ y)).real.sum(0) / max(T.sum(), 1)).reshape(-1, k).mean(1).astype("f4")


def tops(x, r):
    """The highest value of the sound at every kept click. 1 is the end of the scale."""
    p = np.rint(r["t"] * w.FS).astype(int); return np.abs(x[np.clip(p[:, None] + np.arange(-12, 13), 0, len(x) - 1)]).max(1) if len(p) else np.zeros(0, "f4")


def listen(name, size, data):
    """Every click of the hour, piece by piece; the length of the hour; the time of each click, and how high the sound goes at it."""
    view = memoryview(data); w.fetch = lambda n, a, b: bytes(view[a:b]); w.HEAD.clear(); n = w.length(name); R, H = [], []
    for a in np.arange(0, n - 20, PIECE): x, t0 = cut(name, size, a, min(a + PIECE, n)); r = pack(w, x, True); R.append(dict(r, t0=t0)); H.append((r["t"] + t0, tops(x, r)))
    w.fetch = FROM_ARCHIVE; view.release(); at, top = (np.concatenate(v) for v in zip(*H)); o = np.argsort(at); return R, n, at[o], top[o]


def one_minute(x, rate, at, top):
    """What comes back after the clicks of one whale in one minute, with all that is needed later."""
    c = x["c"]; E, N = shares(x, c, rate); k = np.clip(np.searchsorted(at, np.asarray(x["at"]) - 1e-6), 0, len(top) - 1); return dict(E=E.astype("f4"), N=N.astype("f4"), own=itself(x, c, rate), full=float((top[k] >= FULL).mean()), **{q: x[q] for q in ("pure", "n", "mid", "ms", "way", "loud")})


def hour(j):
    name, size, md5, out = j; t = time.time(); out = pathlib.Path(out); stem = "g_" + name.split("/")[0] + "_" + w.stamp(name); note = dict(recording=stem, deployment=name.split("/")[0], file=name, bytes=size)
    try:
        data, got, sha = fetch(name, size); note.update(md5=got, sha256=sha, md5_right=got == md5); R, n, at, top = listen(name, size, data); del data
        note.update(seconds=round(n, 2), clicks=len(at), loudest=round(float(top.max()), 4) if len(top) else 0., full=int((top >= FULL).sum()))
        with tempfile.TemporaryDirectory(dir=out) as d:
            kept = pathlib.Path(d) / (stem + ".npz"); np.savez(kept, n=len(R), **{f"{q}{i}": v for i, x in enumerate(R) for q, v in x.items()}); del R; X, rate = minutes(kept)
            if os.environ.get("KEEP_CLICKS"): kept.rename(out / kept.name)
        D = axis(rate)[2]; place, depth = region.place(stem + ".npz"), region.depth(stem + ".npz"); W = []
        for i, c in enumerate(chains(X)): M = [one_minute(X[q], rate, at, top) for q in c]; W.append(dict(follow(M, depth, region.mic(place), D), place=place, file=stem, whale=i, rate=rate, M=M))
        pickle.dump(W, open(out / (stem + ".pkl"), "wb")); note.update(minutes=len(X), whales=len(W), followed=sum(q["score"] >= 2 and q["tries"] < 3 for q in W))
    except Exception as e: note.update(error=repr(e)[:300]); traceback.print_exc(); w.fetch = FROM_ARCHIVE
    (out / (stem + ".json")).write_text(json.dumps(note)); return note | dict(took=round(time.time() - t))


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); H = [r for r in csv.DictReader(open(sys.argv[1]))]; todo = [(r["file"], int(r["bytes"]), r["md5"], str(out)) for r in H if not (out / ("g_" + r["deployment"] + "_" + w.stamp(r["file"]) + ".json")).exists()]; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); t = time.time()
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 3, maxtasksperchild=8) as pool:
        for i, n in enumerate(pool.imap_unordered(hour, todo, 1), 1): print(i, "of", len(todo), n["recording"], n.get("error") or f"{n['clicks']} clicks, {n['whales']} whales, {n['followed']} followed, checksum {'right' if n['md5_right'] else 'WRONG'}", n["took"], "s;", round(time.time() - t), "s in all", flush=True)
