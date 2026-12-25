"""Recover known acoustic templates on 33 real backgrounds. Never reads labels."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal, ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quiet_detect as a
import quiet_spectral as b

FS, MS = a.FS, a.MS
LENGTH = 3 * FS


def envelope(y):
    z = signal.sosfiltfilt(a.FILTER, y)
    return np.sqrt(np.maximum(0, ndimage.uniform_filter1d(z*z, 32)))


def background(y):
    def fragment(i):
        return y[i:i+LENGTH].astype(float)
    candidates = np.linspace(0, len(y)-LENGTH, 7).astype(int)
    start = min(candidates, key=lambda i: np.mean(np.diff(fragment(i))**2))
    x = fragment(start)
    return x, max(1., np.median(envelope(x))), start


def read(path):
    out = {}
    with path.open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            r["ticks"] = np.rint(np.fromstring(r["times"], sep=" ")*FS).astype(int)
            out.setdefault(r["rec"], []).append(r)
    return out


def pool(paths, first, second):
    # One high-coherence template per source file where both methods agree.
    items = []
    for path in paths:
        rows = first.get(path.stem, [])
        for r in sorted(rows, key=lambda u: -float(u["corr"])):
            t = r["ticks"]
            if len(t) != 5 or t[-1]-t[0] > 1.15*FS:
                continue
            if any(s is not r and s["ticks"][0]<t[-1] and t[0]<s["ticks"][-1] for s in rows):
                continue
            if not any(len(s["ticks"])==5 and max(abs(t-s["ticks"]))<=MS
                       for s in second.get(path.stem, [])):
                continue
            y = a.audio(path)
            offsets = np.arange(-2*MS, 8*MS)
            samples = y[t[:,None]+offsets].astype(float)
            samples -= samples.mean(axis=1, keepdims=True)
            samples *= signal.windows.tukey(len(offsets), .24)
            scale = np.median([envelope(x)[2*MS] for x in samples])
            items.append((path.stem, float(r["ipi"]), t-t[0], offsets, samples/scale))
            break
    return items


def render(item, start):
    _, _, ticks, offsets, samples = item
    z = np.zeros(LENGTH)
    z[start+ticks[:,None]+offsets] = samples
    return z, start+ticks


def recover(y, primary):
    if primary:
        return [(np.rint(r["times"]*FS).astype(int), r["db"]) for r in a.detect(y)[0]]
    return [(t, db) for db, _, t in b.runs(list(b.events(y)))]


def found(t, results):
    return next((db for ticks, db in results if
                 (abs(t[:,None]-ticks).min(axis=1)<=MS).sum()>=4), None)


def select(items, i, name):
    order = items[i % len(items):] + items[:i % len(items)]
    q = next(t for t in order if t[0]!=name)
    for r in order:
        if r[0] in (name, q[0]) or abs(r[1]-q[1])<.25:
            continue
        # Keep the first click close only in the collision variant.
        gaps = q[2][:,None]-r[2]
        if (abs(gaps+5*MS)<20*MS).sum()!=1:
            continue
        for delay in range(20, 181):
            if min(abs(gaps.ravel()-delay*MS))>=20*MS and q[2][-1]>delay*MS:
                return q, r, delay*MS
    raise ValueError(name)


def run(paths, items):
    for i, path in enumerate(paths):
        x, bg, start = background(a.audio(path))
        q, r, delay = select(items, i, path.stem)
        quiet, target = render(q, FS)
        far, separated = render(r, FS+delay)
        close, collision = render(r, FS-5*MS)
        echo, replica = render(q, FS-65*MS)
        for level in (20, 26, 32):
            weak = bg*10**(level/20)
            strong = weak*10**(12/20)
            for mode, y, ref in [
                    ("solo", x+weak*quiet, None),
                    ("spaced", x+weak*quiet+strong*far, separated),
                    ("close", x+weak*quiet+strong*close, collision),
                    ("absent", x+strong*far, separated),
                    ("echo", x+weak*quiet+strong*echo, replica)]:
                for detector in ("A","B"):
                    results = recover(y, detector=="A")
                    m = found(target, results)
                    n = None if ref is None else found(ref, results)
                    yield dict(rec=path.stem, start=start, template=q[0],
                               rival="" if ref is None else q[0] if mode=="echo" else r[0],
                               rival_delay_ticks=None if ref is None else ref[0]-target[0],
                               level=level, mode=mode, detector=detector,
                               weak=int(m is not None), strong=int(n is not None),
                               pair=int(m is not None and n is not None and n-m>=6))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ("root","a","b","out"):
        cli.add_argument(field, type=Path)
    args = cli.parse_args()
    paths = sorted(a.files(args.root, ".WAV"))
    items = pool(paths, read(args.a), read(args.b))
    print("template pool",len(items), flush=True)
    df = pd.DataFrame(run(paths, items))
    assert len(df)==33*3*5*2
    df.to_csv(args.out, index=False)
    print("sources used", df.template.nunique())
    print(df.groupby(["detector","level","mode"])[["weak","strong","pair"]].sum().to_string())
    print(df.groupby(["detector","mode"])[["weak","strong","pair"]].sum().to_string())
    for name, group in df.groupby("detector"):
        check = group.pivot(index=["rec","level"], columns="mode", values="weak")
        for mode in ("spaced", "close"):
            print(name, mode, "lost", sum(check.solo > check[mode]),
                  "gained", sum(check.solo < check[mode]))
