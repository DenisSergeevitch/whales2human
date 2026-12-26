"""How many whales does our program find with an echo that cannot be one? The echo is sought some seconds too late, all else as published.

    python3 late_echo.py find OUT.csv NAME=tracks.pkl:clicks_dir [...] [--jobs N]     tracks of ../adeon/scan.py
    python3 late_echo.py control TABLE.csv NAME=tracks.pkl:clicks_dir [...]           25 recordings each, every real echo moved 4 s later
    python3 late_echo.py score OUT.csv TABLE.csv                                                    without the audio

Asked by @GusevV1987 on #2559, whose own program finds 141 and 144 such whales beside 465."""
import csv
import pickle
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE)]
import elsewhere as E  # noqa: E402
import lander  # noqa: E402
from echo_check import LEAST, LIMIT, misfit  # noqa: E402

LATE = 0.0, 4.0, 5.5, 7.0                                  # s. 0 has to give the published whales
cand = lander.cand


def late(by):
    """pairs of clicks as lander.cand, but the second one comes `by` seconds later than an echo could"""
    def f(t, az, el, maxlag, daz, mind):
        I, J = cand(t, az, el, by + maxlag, daz, mind)
        if by and len(I):
            k = t[J] - t[I] > by
            I, J = I[k], J[k]
        return I, J
    return f


def one(job):
    name, file, d, cal, depth = job                        # d: the clicks, or the file that holds them
    if isinstance(d, Path):
        with np.load(d) as q:
            d = q["d"]
    rows = []
    for by in LATE:
        lander.cand = late(by)
        true = lander.support, lander.comp
        # the delay counts from `by` on, as if it were a real one
        lander.support = lambda ti, L, *a: true[0](ti, L - by, *a)
        lander.comp = lambda ti, L, *a: true[1](ti, L - by, *a)
        place = lander.locate
        lander.locate = lambda e, L, H: place(e, L - by, H)
        try:
            new, more = lander.whales(d, cal, depth)
        finally:
            lander.support, lander.comp = true
            lander.locate, lander.cand = place, cand
        if not new:
            continue
        az, el = lander.azel(more["direct"], cal["up"])
        where = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}
        for w in new:                                      # echo_check.one for one whale
            m = np.flatnonzero(w["paired"])
            i = np.array([where[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])])
            delay = more["delay"][i] - by
            ok = abs(lander.runmed(misfit(more["direct"][i], more["echo"][i], delay, cal["up"], depth), 15)) <= LIMIT
            if ok.sum() < LEAST:
                continue
            k, t = m[ok], w["t"]
            A = np.interp(t, t[k], lander.runmed(np.degrees(np.unwrap(np.radians(w["raw_az"][k]))), 15))
            e = np.interp(t, t[k], lander.runmed(w["raw_el"][k], 15))
            r, dep = lander.locate(e, np.interp(t, t[k], lander.runmed(delay[ok], 5)), depth)
            p = np.zeros(len(t), bool)
            p[k] = True
            z = E.hunting(dict(w, az=A, r=r, dep=dep, paired=p))
            if z is not None:
                a = np.radians(A[p])
                rows.append([by, name, re.search(r"\d{8}T\d{6}", file).group(), f"{z:.0f}", f"{np.median(r[p]):.0f}", f"{np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())):.1f}", int(ok.sum())])
    return rows


def find(out, *sources):
    jobs, n = [], 4
    if "--jobs" in sources:
        k = sources.index("--jobs")
        n, sources = int(sources[k + 1]), sources[:k]
    for s in sources:
        name, q = s.split("=")
        tracks, clicks = q.split(":")
        x = pickle.load(open(tracks, "rb"))
        jobs += [(name, f, Path(clicks) / (f.split("/")[-1].replace(".flac", "") + ".npz"), x["cal"], x["depth"]) for f in sorted(x["files"])]
    with Pool(n) as pool, open(out, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(["late", "deployment", "file", "depth", "range", "bearing", "clicks"])
        for r in pool.imap(one, jobs, chunksize=2):
            o.writerows(r)
            f.flush()


def control(table, *sources):
    """would a steady echo at the wrong time be found at all? Move the real ones"""
    pub = E.load(table)
    before, after = 0, dict.fromkeys(LATE, 0)
    for s in sources:
        name, q = s.split("=")
        tracks, clicks = q.split(":")
        x = pickle.load(open(tracks, "rb"))
        cal = x["cal"]
        files = {f[len(name):] for f in sorted(set(pub.file[pub.dep == name]))[:25]}
        for f in sorted(x["files"]):
            if re.search(r"\d{8}T\d{6}", f).group() not in files:
                continue
            with np.load(Path(clicks) / (f.split("/")[-1].replace(".flac", "") + ".npz")) as z:
                d = z["d"]
            _, more = lander.whales(d, cal, x["depth"])
            echo = {tuple(np.round(v, 6)) for v in more["echo"]}
            u = d[:, 2:5].astype(float) @ cal["T"].T       # directions as lander.directions has them
            u /= np.linalg.norm(u, axis=1)[:, None]
            moved = d.copy()
            moved[[tuple(np.round(v, 6)) in echo for v in u], 0] += LATE[1]
            moved = moved[np.argsort(moved[:, 0], kind="stable")]
            before += sum(r[0] == 0 for r in one((name, f, d, cal, x["depth"])))
            for r in one((name, f, moved, cal, x["depth"])):
                after[r[0]] += 1
    print(f"{before} whales as they are. Echoes moved by {LATE[1]} s: " + ", ".join(f"{n} found at {by} s" for by, n in after.items()))


def score(found, table):
    R = defaultdict(list)
    for r in csv.DictReader(open(found)):
        R[float(r["late"])].append((r["deployment"], r["file"], float(r["depth"]), float(r["range"]), float(r["bearing"])))
    pub = E.load(table)
    names = list(dict.fromkeys(pub.dep))
    key = lambda q: q[0] + q[1]
    print("echo sought late by; whales found; " + ", ".join(names) + "; in recordings")
    for by in LATE:
        v = [q for q in R[by] if q[0] in names]
        print(f"   {by:3.1f} s: {len(v):5d}; " + ", ".join(str(sum(q[0] == n for q in v)) for n in names) + f"; {len({key(q) for q in v})}")
    same = {(q[0], q[1], round(q[2]), round(q[3])) for q in R[0.0]}
    print(f"published whales found again at 0 s: {sum((a, b[len(a):], round(z), round(r)) in same for a, b, z, r in zip(pub.dep, pub.file, pub.z, pub.r))} of {len(pub.z)}")
    bad = defaultdict(int)
    for by, v in R.items():
        if by:
            for q in v:
                bad[key(q)] += 1
    crowd = np.array([sum(pub.file == f) for f in pub.file])
    hit = np.array([bad.get(f, 0) for f in pub.file])
    for lo, hi in ((1, 1), (2, 2), (3, 4), (5, 99)):
        k = (crowd >= lo) & (crowd <= hi)
        if k.any():
            files = set(pub.file[k])
            print(f"   {lo} to {hi} whales in the recording: {k.sum()} published, false ones for each run {sum(bad.get(f, 0) for f in files) / (len(LATE) - 1):.1f}")
    a, b = pub.plain(), None
    b = pub.strangers(a)
    print("published, plain                    ", E.text(pub.alike(a)))
    print("published, less strangers           ", E.text(pub.alike(b)))
    keep = hit == 0
    print(f"without the {len(set(pub.file[~keep]))} recordings with a false whale", E.text(pub.alike(a, keep)), "| less strangers", E.text(pub.alike(b, keep)))
    F = [q for by, v in R.items() if by for q in v if q[0] in names]
    if len(F) > 20:
        for by in LATE[1:]:                                # each run by itself: do false whales of one recording agree in depth?
            v = [q for q in R[by] if q[0] in names]
            try:
                W = E.Whales(v)
                print(f"false whales, {by:3.1f} s late, plain      ", E.text(W.alike(W.plain())))
            except (ValueError, np.linalg.LinAlgError):
                print(f"false whales, {by:3.1f} s late: no pairs")


if __name__ == "__main__":
    {"find": find, "control": control, "score": score}[sys.argv[1]](*sys.argv[2:])
