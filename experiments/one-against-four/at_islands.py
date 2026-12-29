#!/usr/bin/env python3
"""Version 3 of the remover on the island recordings that versions 1 and 2 have cleaned (../echo-steps/fainter.py): does anything get worse?

    python3 at_islands.py known at_islands_known.csv 3          the 62 clean recordings of the rehearsal there; new: the 117 clean ones of the test
    python3 at_islands.py say at_islands_known.csv at_islands_new.csv

The same 375 s of each recording, the same strange clicks as in fainter.py, laid into the echoes that version 2 cuts. Loud echoes are counted as there: clicks on the list -7 to +3 ms beside the delay of a line, less those at wrong delays. Reads about 40 MB of sound for each recording.
"""
import csv, os, pathlib, sys, time
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; STEPS = HERE.parent / "echo-steps"
sys.path.insert(1, str(STEPS))


def one(j):
    import fainter as f, remover3 as r3
    from whales import echo_of, lines
    rs, rm, w, clean, there = f.tools(); r, x = j[0], f.piece_of(j); z = w.clicks(x); L = [v for v in rs.find(z) if v[1] >= rm.EARLY]; new = lambda x: r3.out_of_hunting(x, w, lines, echo_of, rs.find); chance = lambda z: round(float(np.mean([f.behind(z, L, d).sum() for d in f.ASIDE])), 1); at = f.behind(z, L); _, a, F, _, taken = new(x)
    q = dict(recording=r["recording"], place=r["place"], lines=len(L), clicks=len(z["t"]), gone=sum(not rs.near(v, F) for v in L), at_echo=int(at.sum()), by_chance=chance(z), at_echo_left=int(f.behind(a, L).sum()), by_chance_left=chance(a), elsewhere=int((~at).sum()), elsewhere_lost=int((~at & ~there(a, z["t"])).sum())); cuts = clean(x, "faint")[3]
    for i, (k, v) in enumerate((("loud", rs.LOUDNESS), ("faint", f.DIM)), 1):
        g = np.random.default_rng(int(w.clock(r["file"])) + i); W = []; T = [(u, 0) for u in g.uniform(1, len(x) / w.FS - 1, rs.LAID)]
        for d in cuts:
            if not d["round"]: c = z["t"][(z["t"] >= d["mid"] - 30) & (z["t"] < d["mid"] + 30) & (z["s"] >= f.LOUD)]; lag = d["ms"] + d["way"] * (c - d["mid"]); W += list(zip(c + (lag + d["begins"]) / 1e3, c + (lag + d["ends"]) / 1e3))
        if W: T += [(g.uniform(*W[i]), 1) for i in g.choice(len(W), min(rs.LAID, len(W)), replace=False)]
        keep = []
        for u in sorted(T):
            if 1 < u[0] < len(x) / w.FS - 1 and (not keep or u[0] - keep[-1][0] > .03): keep.append(u)
        T, inside = (np.array(v) for v in zip(*keep)); y = rs.lay(x, T, g.uniform(*v, len(T)), g); h = there(w.clicks(y), T); n = there(new(y)[1], T); q.update({f"{k}_in": int(h[inside == 1].sum()), f"{k}_in_stay": int((h & n)[inside == 1].sum()), f"{k}_any": int(h[inside == 0].sum()), f"{k}_any_stay": int((h & n)[inside == 0].sum())})
    return q


def run(folder, out, processes):
    import fainter as f, read_steps as rs
    os.chdir(STEPS); rs.load(); have = list(csv.DictReader(open(out))) if os.path.exists(out) else []; done = {r["recording"] for r in have}; J = [j for j in f.pieces(folder) if j[0]["recording"] not in done]; t = time.time(); c = None
    with open(out, "a", newline="") as o, get_context("fork").Pool(int(processes), maxtasksperchild=8) as pool:
        for i, q in enumerate(pool.imap_unordered(one, J), 1):
            if c is None: c = csv.DictWriter(o, list(q), lineterminator="\n"); c.writeheader() if not have else None
            c.writerow(q); o.flush(); print(i, "of", len(J), q["recording"], f"{q['gone']} of {q['lines']} lines, {time.time() - t:.0f} s", flush=True)


def say(*files):
    for name in files:
        R = [{k: v if k in ("recording", "place") else float(v) for k, v in r.items()} for r in csv.DictReader(open(name))]; s = lambda k, V=R: sum(r[k] for r in V); calm = [r for r in R if r["by_chance"] <= .1 * r["clicks"]]; left = lambda V: 100 * (s("at_echo_left", V) - s("by_chance_left", V)) / max(s("at_echo", V) - s("by_chance", V), 1)
        print(f"{pathlib.Path(name).name}: {len(R)} recordings. Lines gone {s('gone'):.0f} of {s('lines'):.0f} = {100 * s('gone') / s('lines'):.1f}. Loud echoes left {left(R):.0f} of 100, where few clicks stand there by chance ({len(calm)} recordings) {left(calm):.0f}. Clicks elsewhere lost {100 * s('elsewhere_lost') / s('elsewhere'):.2f} of 100. Strange clicks that stay: " + ", ".join(f"{k.replace('_', ' ')} {100 * s(k + '_stay') / s(k):.1f}" for k in ("loud_in", "faint_in", "loud_any", "faint_any")))


if __name__ == "__main__": say(*sys.argv[2:]) if sys.argv[1] == "say" else run(sys.argv[1], str(pathlib.Path(sys.argv[2]).resolve()), sys.argv[3])
