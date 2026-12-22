"""How often does each reading of plan.md appear when the truth is planted?

    python3 -I experiments/off-beat/simulate.py "$D" [--runs 200] [--procs 2]

Keeps every real mark of the callers and every interval's start and limit. Redraws only when
the wearer starts next, from the tag's own waiting times, multiplied by the planted effect.
Reports counts of readings. Never prints a statistic of the real starts. The rotation p is
replaced by the date jackknife interval, which the reading already requires.
"""
import argparse
import importlib.util
import math
import multiprocessing as mp
from collections import Counter
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
sc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sc)

DT, HR = 0.05, 2.5
GRID = np.arange(DT / 2, 60, DT)
G = {}


def baseline(ivs):
    """Smoothed waiting-time hazard per tag, shrunk to the pooled one for small tags."""
    def haz(vs):
        w = np.array([v["stop"] - v["E"] for v in vs])
        e = np.array([v["event"] for v in vs])
        edges = np.arange(0, 60 + 0.5, 0.5)
        d = np.histogram(w[e], edges)[0]
        n = np.array([(w > a).sum() for a in edges[:-1]])
        return d, n
    D, N = haz(ivs)
    pool = (D + 0.5) / (N * 0.5 + 5)
    out = {}
    for k in {v["key"] for v in ivs}:
        d, n = haz([v for v in ivs if v["key"] == k])
        out[k] = np.interp(GRID, np.arange(0.25, 60, 0.5), (d + 10 * pool * 0.5) / (0.5 * (n + 10)))
    return out


def latent_beats(M, mix):
    """A caller's hidden beat: its actual start moved back towards what its rhythm projected.
    mix 1 is the projection itself, mix 0 the actual start. Starts without a beat keep theirs."""
    out = {}
    for tag, m in M.items():
        t, b = [], {}
        for x, l in zip(m["bt"], m["bline"]):
            b.setdefault(l, []).append(x)
        prev = {}
        order = np.argsort(m["t"], kind="stable")
        for i in order:
            s, role = m["t"][i], m["role"][i]
            cand = b.get(prev.get(role), [])
            if m["lab"][i] != sc.NEW and cand:
                c = min(cand, key=lambda x: abs(x - s))
                t.append(s + mix * (c - s))
            prev[role] = m["line"][i]
        out[tag] = np.sort(t)
    return out


def multiplier(world, v, m, beats):
    t = v["E"] + GRID
    if world == "no link":
        return np.ones(len(t))
    if world == "sound":
        hit = sc.cnt(np.sort(m["t"]), t - 1, t) > 0
    elif world == "sound, late (0.2-1 s)":
        hit = sc.cnt(np.sort(m["t"]), t - 1, t - 0.2) > 0
    elif world.startswith("joint shift"):
        hit = sc.cnt(np.sort(m["t"]), t - 0.5, t + 0.5) > 0
    elif world == "beat, as projected":
        hit = sc.cnt(np.sort(m["bt"]), t - 0.5, t + 0.5) > 0
    else:
        hit = sc.cnt(beats[v["tag"]], t - 0.5, t + 0.5) > 0
    return np.where(hit, HR, 1.0)


WORLDS = ["no link", "sound", "sound, late (0.2-1 s)", "beat, as projected",
          "beat, half hidden", "joint shift", "joint shift, 30% masked"]


def run(args):
    world, seed = args
    rng = np.random.default_rng([sc.SEED, 7, WORLDS.index(world), seed])
    ivs = []
    for v, base in zip(G["ivs"], G["base"]):
        h = base * G["mult"][world][len(ivs)] / G["norm"][world]
        T = np.searchsorted(np.cumsum(h) * DT, rng.exponential())
        w = GRID[T] + (rng.random() - 0.5) * DT if T < len(GRID) else math.inf
        ev = v["E"] + w < v["limit"]
        ivs.append(dict(v, event=ev, stop=v["E"] + w if ev else v["limit"]))
    pr = sc.pairs(ivs)
    M = G["M"]
    if world.endswith("masked"):          # the wearer's own coda hides some of A's onsets
        M = {}
        for tag, m in G["M"].items():
            s = np.sort([v["stop"] for v in ivs if v["event"] and v["tag"] == tag])
            under = sc.cnt(s, m["t"] - 1, m["t"] - 1e-9) > 0
            M[tag] = dict(m, keep=m["keep"] & ~(under & (rng.random(len(under)) < sc.MASK)))
    X = sc.design(ivs, pr, M, G["O"])
    dates = [ivs[pr[0][f]]["date"] for f in pr[3]]
    cox, cols = sc.Cox(X, pr[3], dates), list(range(13))
    beta = cox.fit(cols)
    _, jack = cox.jackknife(cols, beta, exact=False)
    q = {n: sc.hr(*sc.contrast(beta, jack, w)) for n, w in sc.QUANTITIES.items()}
    big = np.array([ivs[pr[0][f]]["tag"] for f in pr[3]]) != "sw061b"
    nb = math.exp(cox.fit(cols, big, beta)[sc.HF])
    _, e = sc.expected(X, pr[3])
    return world, sc.reading(q, 0.0, nb, e[sc.HF]), q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    rows, tdate, flagged = sc.load(a.root)
    sc.add_roles(a.root, rows)
    ivs, ctx, M, O = sc.prepare(rows, tdate, flagged, sc.wearer, lambda r: r["focal"] == 0)
    base = baseline(ivs)
    beats = latent_beats(M, 0.5)
    mult = {w: [multiplier(w, v, M[v["tag"]], beats) for v in ivs] for w in WORLDS}
    G.update(ivs=ivs, M=M, O=O, base=[base[v["key"]] for v in ivs], mult=mult,
             norm={w: float(np.mean([x[:120].mean() for x in mult[w]])) for w in WORLDS})
    jobs = [(w, s) for w in WORLDS for s in range(a.runs)]
    with mp.get_context("fork").Pool(a.procs) as pool:
        res = pool.map(run, jobs, chunksize=4)
    names = ["follows the sound", "follows the sound, masking open",
             "moves with A, direction open", "beat only", "inconclusive"]
    print(f"{a.runs} runs per world, planted hazard ratio {HR}. Share of runs with each reading:")
    print(f"{'world':24s}" + "".join(f"{n[-18:]:>20s}" for n in names)
          + "   median HR off   median R   R 90% range")
    for w in WORLDS:
        r = [x for x in res if x[0] == w]
        c = Counter(x[1] for x in r)
        off = np.array([x[2]["heard off"][0] for x in r])
        R = np.array([x[2]["R = heard off / unheard off"][0] for x in r])
        print(f"{w:24s}" + "".join(f"{c[n] / len(r):20.3f}" for n in names)
              + f"{np.median(off):16.2f}{np.median(R):11.2f}   "
              f"{np.quantile(R, .05):.2f}-{np.quantile(R, .95):.2f}")


if __name__ == "__main__":
    main()
