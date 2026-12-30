"""A look after the count: does the echo off the surface fall with the click itself? The one leaves the whale upward, the other downward or level. If a whale only pointed down when it clicks
fast, the click would lose little or nothing at the recorder and the echo much. If it clicks softer, both lose alike (or if it turns sideways, that this cannot tell)

    python3 echoes.py pairs OUT CLICKS echoes.csv.gz      from what ../whale-minutes/listen.py keeps: for each half minute that counts the middle level of the clicks with an echo and of their echoes, and
                                                  how many degrees above the horizon the two come in (down, up)
    python3 echoes.py slope                        both against pace, as in the first reading

The first step needs scipy and numba too, and takes some minutes"""

import glob
import gzip
import multiprocessing
import sys

import numpy as np
import pandas as pd
import softer as S

KEY = ["recorder", "recording", "whale"]
PAIRS = 8  # clicks with an echo in a half minute


def one(job):
    import listen
    import place

    path, recorder, recording, tracks = job
    cal = listen.array(recorder, recording)
    d = place.clicks(path)
    at, power = d[:, 0].astype(float), d[:, 1].astype(float) + d[:, 5]
    height = lambda u: np.degrees(np.arcsin(np.clip(u @ cal["up"], -1, 1)))
    found = [(t.astype(float), delay, height(a), height(b)) for t, a, b, delay in place.echoes(d, cal)] if len(d) else []
    if not found:
        return []
    t, delay, down, up = (np.concatenate([f[i] for f in found]) for i in range(4))
    t, i = np.unique(t, return_index=True)
    near = lambda x: np.clip(np.searchsorted(at, x - 0.002), 0, len(at) - 1)
    own, echo, down, up = power[near(t)], power[near(t + delay[i])], down[i], up[i]
    rows = []
    for whale, clicks, halves in tracks:
        k = np.isin(np.round(t, 3), np.round(clicks, 3))
        for h in halves:
            q = k & (t >= clicks[0] + h * S.HALF) & (t < clicks[0] + (h + 1) * S.HALF)
            if q.sum() >= PAIRS:
                rows.append((recorder, recording, whale, h, q.sum(), np.median(own[q]), np.median(echo[q]), np.median(own[q] - echo[q]), np.median(down[q]), np.median(up[q])))
    return rows


def pairs(out, target):
    sys.path[:0] = [str(S.HERE.parent / "whale-minutes"), str(S.HERE.parent / "adeon"), str(S.HERE.parent / "start-stop")]
    t = S.counted(pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str}))
    t = t[(t.recorder != S.TRIAL) & np.isfinite(t.gap)]
    jobs = []
    for recorder, r in t.groupby("recorder"):
        c = pd.read_parquet(f"{out[1]}/{recorder}.parquet", columns=["recording", "second", "whale"]).astype({"recording": str})
        own = {k: d.second.to_numpy(float) for k, d in c[c.whale >= 0].merge(r[["recording", "whale"]].drop_duplicates()).groupby(["recording", "whale"])}
        for recording, k in r.groupby("recording"):
            jobs.append((glob.glob(f"{out[0]}/{recorder}/*.{recording}.npz")[0], recorder, recording, [(w, own[recording, w], q.half.tolist()) for w, q in k.groupby("whale")]))
    with multiprocessing.Pool(6) as pool:
        rows = [x for y in pool.imap(one, jobs, chunksize=4) for x in y]
    e = pd.DataFrame(rows, columns=[*KEY, "half", "pairs", "click", "echo", "less", "down", "up"]).round(2)
    with gzip.GzipFile(target, "wb", mtime=0) as g:
        g.write(e.to_csv(index=False).encode())
    print(len(e), "half minutes of", e.groupby(KEY).ngroups, "tracks")


def slope():
    rng = np.random.default_rng(1)
    e = pd.read_csv(S.HERE / "echoes.csv.gz", dtype={"recorder": str})
    t = S.counted(pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str})).merge(e, on=[*KEY, "half"])
    w = S.whales()[[*KEY, "height", "depth"]]
    for name, keep in (("within 10 degrees of the horizon", w.height.abs() <= 10), ("higher", w.height > 10), ("200 m deep or more, all heights", w.depth >= 200)):
        print(name)
        q = t.merge(w[keep][KEY])
        for column, what in (("click", "the click"), ("echo", "its echo off the surface"), ("less", "the click less its echo")):
            S.tell(what, S.tracks(q.assign(level=q[column])), rng)


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    pairs(rest[:2], rest[2]) if step == "pairs" and len(rest) == 3 else slope() if step == "slope" and not rest else sys.exit(__doc__)
