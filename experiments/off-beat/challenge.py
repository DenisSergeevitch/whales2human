"""Attempts to break the frozen result, chosen after seeing it. See challenges.md.

    python3 -I experiments/off-beat/challenge.py "$D" [--runs 200] [--procs 2]

1 Which moments we compare with: same activity cluster; moments isolated from the wearer's
  own next start (the comparison that reversed the order in T-740), on real data and in
  planted worlds.
2 A stronger joint shift, planted to match the heard side of the real data, with masking.
3 Ground truth for masking: does a coda known from a second tag go missing on the wearer's
  tag when it starts just after the wearer does?
4 Lags: heard and unheard onsets in finer bins.
5 How hidden a common beat would have to be to look like the real data.
6 Whether the listener starts only when its own beat says it is due.
7 Off-beat labels only where three codas in a row carry the same pulse interval.
8 Early and late onsets apart.
"""
import argparse
import importlib.util
import math
import multiprocessing as mp
from collections import defaultdict
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("simulate", Path(__file__).with_name("simulate.py"))
si = importlib.util.module_from_spec(_s)
_s.loader.exec_module(si)
sc, wj = si.sc, si.sc.wj
COLS = list(range(13))


def isolate(ivs, pr, space=2.0):
    """Keep risk-set members with no start of their own within `space` s after the moment,
    at least `space` s of elapsed time and of remaining follow-up. The case always stays."""
    ev, mem, t, first = pr
    case = np.zeros(len(t), bool)
    case[first] = True
    stop = np.array([ivs[j]["stop"] for j in mem])
    E = np.array([ivs[j]["E"] for j in mem])
    ok = (stop - t >= space) & (t - E >= space)
    keep_event = np.repeat((t[first] - E[first]) >= space, np.diff(np.append(first, len(t))))
    return thin(pr, (case | ok) & keep_event)


def thin(pr, keep):
    ev, mem, t, first = pr
    size = np.diff(np.append(first, len(t)))
    n = np.add.reduceat(keep.astype(int), first)
    keep = keep & np.repeat(n > 1, size)
    n = np.add.reduceat(keep.astype(int), first)
    n = n[n > 0]
    return ev[keep], mem[keep], t[keep], np.concatenate([[0], np.cumsum(n)[:-1]])


def same_cluster(ivs, ctx, pr):
    ev, mem, t, first = pr
    c = np.array([hash((v["tag"], ctx[v["tag"]]["cl"][v["line"]])) for v in ivs])
    return thin(pr, c[ev] == c[mem])


def fitted(ivs, pr, M, O, lo=0.0, exact=True):
    X = sc.design(ivs, pr, M, O, lo=lo)
    dates = [ivs[pr[0][f]]["date"] for f in pr[3]]
    cox = sc.Cox(X, pr[3], dates)
    b = cox.fit(COLS)
    _, J = cox.jackknife(COLS, b, exact)
    q = {n: sc.hr(*sc.contrast(b, J, w)) for n, w in sc.QUANTITIES.items()}
    o, e = sc.expected(X, pr[3])
    return q, o, e, len(dates)


def show(name, r):
    q, o, e, n = r
    f = lambda k: "{:.2f} ({:.2f}-{:.2f})".format(*q[k])
    print(f"{name:30s} starts {n:4d} | heard off {o[1]:3.0f}/{e[1]:6.2f} HR {f('heard off')} | "
          f"unheard off {o[4]:3.0f}/{e[4]:6.2f} HR {f('unheard off')} | "
          f"R {f('R = heard off / unheard off')}", flush=True)


# ------------------------------------------------------------------ planted worlds

def planted(world, h, m, beats, tag, t):
    if world.startswith("beat"):                 # "beat 0.5": half hidden, see simulate.py
        hit = sc.cnt(beats[world][tag], t - 0.5, t + 0.5) > 0
    else:
        hit = sc.cnt(np.sort(m["t"]), t - 1, t if world.startswith("sound") else t + 1) > 0
    return np.where(hit, h, 1.0)


def _world(args):
    world, h, seed = args
    G = si.G
    rng = np.random.default_rng([sc.SEED, 11, seed, int(h * 100), len(world)])
    ivs = []
    for i, (v, base) in enumerate(zip(G["ivs"], G["base"])):
        m = G["M"][v["tag"]]
        t = v["E"] + si.GRID
        k = planted(world, h, m, G["beats"], v["tag"], t)
        haz = base * k / G["scale"][world.split(",")[0], h]
        T = np.searchsorted(np.cumsum(haz) * si.DT, rng.exponential())
        w = si.GRID[T] + (rng.random() - 0.5) * si.DT if T < len(si.GRID) else math.inf
        e = v["E"] + w < v["limit"]
        ivs.append(dict(v, event=e, stop=v["E"] + w if e else v["limit"]))
    M = G["M"]
    if "masked" in world:
        M = {}
        for tag, m in G["M"].items():
            s = np.sort([v["stop"] for v in ivs if v["event"] and v["tag"] == tag])
            under = sc.cnt(s, m["t"] - 1, m["t"] - 1e-9) > 0
            M[tag] = dict(m, keep=m["keep"] & ~(under & (rng.random(len(under)) < sc.MASK)))
    pr = sc.pairs(ivs)
    out = []
    for p in (pr, isolate(ivs, pr)):
        q, *_ = fitted(ivs, p, M, G["O"], exact=False)
        out.append((q["heard off"][0], q["unheard off"][0], *q["R = heard off / unheard off"],
                    q["heard on"][0]))
    return world, h, out


def worlds(ivs, M, O, runs, procs, jobs):
    base = si.baseline(ivs)
    names = {w for w, _ in jobs}
    beats = {w: si.latent_beats(M, float(w.split()[1])) for w in names if w.startswith("beat")}
    scale = {}
    for w, h in jobs:
        w = w.split(",")[0]
        x = [planted(w, h, M[v["tag"]], beats, v["tag"], v["E"] + si.GRID[:120]).mean()
             for v in ivs]
        scale[w, h] = float(np.mean(x))
    si.G.update(ivs=ivs, M=M, O=O, base=[base[v["key"]] for v in ivs], beats=beats, scale=scale)
    with mp.get_context("fork").Pool(procs) as pool:
        return pool.map(_world, [(w, h, s) for w, h in jobs for s in range(runs)], chunksize=4)


def ordered_worlds(res, jobs, runs):
    print(f"\nPlanted worlds, {runs} runs each. Joint shift here spans 1 s on both sides, so that "
          "its heard side is as strong as the real one.")
    print(f"{'world':26s}{'comparison':>12s}{'heard off':>11s}{'unheard off':>13s}{'R':>7s}"
          f"{'  R 90% range':>14s}{'  share R low > 1':>18s}{'  > 1.43':>9s}")
    for w, h in jobs:
        for k, n in enumerate(("frozen", "isolated")):
            a = np.array([r[2][k][:5] for r in res if r[0] == w])
            print(f"{w:26s}{n:>12s}{np.median(a[:, 0]):11.2f}{np.median(a[:, 1]):13.2f}"
                  f"{np.median(a[:, 2]):7.2f}{np.quantile(a[:, 2], .05):8.2f}-"
                  f"{np.quantile(a[:, 2], .95):.2f}{(a[:, 3] > 1).mean():18.2f}"
                  f"{(a[:, 3] > 1 / (1 - sc.MASK)).mean():9.2f}")


def beat_worlds(res, jobs, runs, real):
    print(f"\nHow hidden would the beat have to be? {runs} runs each. 'Beat 1' is exactly what "
          "A's last two\nintervals project, 'beat 0' is A's actual start. h is the planted "
          f"hazard ratio. Real on/off {real[0]:.2f}, heard off {real[1]:.2f}.")
    print(f"{'world':10s}{'h':>5s}{'heard on':>10s}{'heard off':>11s}{'on/off':>8s}"
          f"{'  90% range':>12s}{'  share on/off <= real and heard off >= real':>45s}")
    for w, h in jobs:
        a = np.array([[*r[2][0][:1], *r[2][0][5:]] for r in res if r[0] == w and r[1] == h])
        r = a[:, 1] / a[:, 0]
        print(f"{w:10s}{h:5.1f}{np.median(a[:, 1]):10.2f}{np.median(a[:, 0]):11.2f}"
              f"{np.median(r):8.2f}{np.quantile(r, .05):7.2f}-{np.quantile(r, .95):.2f}"
              f"{((r <= real[0]) & (a[:, 0] >= real[1])).mean():45.3f}")


# ------------------------------------------------------------------ masking from two tags

def two_tags(rows, tdate):
    """Does a coda recorded on tag b go missing on tag a when it starts next to a start of
    a's wearer? Clock: a line through codas matched by count and every gap within 2 ms. A coda
    that a credits to its own wearer (same count, gaps within 10 ms, start within 50 ms) is set
    aside: it cannot be another whale's call that a missed. Found = any non-wearer row on a
    starting within 50 ms. First column: b's own wearer only. Second: every coda on b."""
    by = defaultdict(list)
    for r in rows:
        by[r["tag"]].append(r)
    total = [defaultdict(lambda: [0, 0]) for _ in range(2)]
    claimed = [0, 0]
    print("\nCodas on tag b looked for on tag a, by when they start against a's wearer")
    for a in sorted(by):
        for b in sorted(by):
            if a == b or not tdate[a] or tdate[a] != tdate[b]:
                continue
            A, B = by[a], by[b]
            off = [(sc.sec(y["start"]), sc.sec(x["start"]) - sc.sec(y["start"]))
                   for x in A for y in B if x["n"] >= 4 and wj.same_gaps(x, y)]
            if not off:
                continue
            best = max(off, key=lambda o: sum(abs(x[1] - o[1]) < 0.25 for x in off))[1]
            near = np.array([x for x in off if abs(x[1] - best) < 0.25])
            if len(near) < 20:                       # too few to trust the clock
                continue
            clock = np.polyfit(near[:, 0], near[:, 1], 1)
            own = [r for r in A if r["focal"] == 1]
            starts = np.array([sc.sec(r["start"]) for r in own])
            rest = np.array([sc.sec(r["start"]) for r in A if r["focal"] != 1])
            cov = [(sc.sec(c[0]), sc.sec(c[1])) for c in wj.clusters(A)]
            res = [defaultdict(lambda: [0, 0]) for _ in range(2)]
            for r in B:
                t = sc.sec(r["start"])
                t += np.polyval(clock, t)
                if not any(x <= t <= y for x, y in cov):
                    continue
                same = [w for w, x in zip(own, starts) if abs(x - t) < 0.05 and w["n"] == r["n"]
                        and all(abs(p - q) < 0.01 * wj.U for p, q in zip(w["gaps"], r["gaps"]))]
                if same:
                    claimed[r["focal"] == 1] += 1
                    continue
                d = t - starts
                k = ("after" if ((d > 0) & (d <= 1)).any() else
                     "before" if ((d <= 0) & (d >= -1)).any() else "clear")
                for z in ([0, 1] if r["focal"] == 1 else [1]):
                    for x in (res[z], total[z]):
                        x[k][0] += bool((np.abs(rest - t) < 0.05).any())
                        x[k][1] += 1
            f = lambda x: ", ".join(f"{k} {x[k][0]}/{x[k][1]}" for k in ("before", "after", "clear"))
            print(f"  {b} on {a} ({len(near)} matches, clock within "
                  f"{1000 * np.abs(near[:, 1] - np.polyval(clock, near[:, 0])).max():.0f} ms): "
                  f"{f(res[0])} | {f(res[1])}")
    print(f"  all: {f(total[0])} | {f(total[1])}")
    print(f"  set aside because both tags credit the same coda to their own wearer: {claimed[1]}; "
          f"credited to a's wearer and to another voice on b: {claimed[0]}")


# ------------------------------------------------------------------ lags

def lags(ivs, pr, M):
    edges = [0, .1, .2, .3, .4, .5, .75, 1, 1.5, 2, 3]
    print("\nStarts with an off-beat (all) onset at each lag, observed over expected at equal "
          "own time")
    ev, mem, t, first = pr
    size = np.diff(np.append(first, len(t)))
    tag = np.array([ivs[j]["tag"] for j in mem])
    for a, b in zip(edges[:-1], edges[1:]):
        cells = []
        for side in (-1, 1):
            for off in (True, False):
                x = np.zeros(len(t))
                for g in set(tag):
                    w = tag == g
                    m = M[g]
                    s = np.sort(m["t"][(m["lab"] == sc.OFF) | (not off)])
                    u = t[w]
                    x[w] = (sc.cnt(s, u - b, u - a) if side < 0 else sc.cnt(s, u + a, u + b)) > 0
                e = (np.add.reduceat(x, first) / size).sum()
                cells.append(f"{x[first].sum():3.0f}/{e:6.2f} = {x[first].sum() / e:4.2f}")
        print(f"  {a:4.2f}-{b:4.2f} s | heard off {cells[0]}  all {cells[1]} | "
              f"unheard off {cells[2]}  all {cells[3]}")


# ------------------------------------------------------------------ the listener's own beat

def own_beat(ivs, pr, M, O):
    """Does the listener start after an off-beat onset only when it was due to start anyway?"""
    X = sc.design(ivs, pr, M, O)
    first = pr[3]
    due, none = X[:, 10] > 0, X[:, 11] > 0
    off = X[:, sc.HF].copy()
    Y = np.column_stack([X, off * none, off * due])     # base column: a known beat, not due
    cox = sc.Cox(Y, first, [ivs[pr[0][f]]["date"] for f in first])
    b = cox.fit(list(range(15)))
    _, J = cox.jackknife(list(range(15)), b)
    print("\nHeard off-beat onset, by the listener's own beat")
    size = np.diff(np.append(first, len(X)))
    for n, w, sel in (("listener not due", {sc.HF: 1}, ~due & ~none),
                      ("listener due", {sc.HF: 1, 14: 1}, due),
                      ("no own period", {sc.HF: 1, 13: 1}, none)):
        o = (off * sel)[first].sum()
        e = (np.add.reduceat(off * sel, first) / size).sum()
        print(f"  {n:18s} starts {sel[first].sum():4d}, after an off-beat onset {o:3.0f} against "
              f"{e:6.2f}, HR " + "{:.2f} ({:.2f}-{:.2f})".format(*sc.hr(*sc.contrast(b, J, w))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--only", choices=("tags", "beats", "callers"), help="one challenge alone")
    a = ap.parse_args()
    rows, tdate, flagged = sc.load(a.root)
    sc.add_roles(a.root, rows)
    if a.only == "tags":
        return two_tags(rows, tdate)
    if a.only == "callers":
        return callers(rows, tdate, flagged)
    is_other = lambda r: r["focal"] == 0
    ivs, ctx, M, O = sc.prepare(rows, tdate, flagged, sc.wearer, is_other)
    pr = sc.pairs(ivs)
    if a.only == "beats":
        return beats(ivs, pr, M, O, a)
    show("frozen comparison", fitted(ivs, pr, M, O))
    show("same activity cluster", fitted(ivs, same_cluster(ivs, ctx, pr), M, O))
    iso = isolate(ivs, pr)
    show("isolated moments", fitted(ivs, iso, M, O))
    show("isolated, 0.2-1 s", fitted(ivs, iso, M, O, lo=0.2))
    two_tags(rows, tdate)
    lags(ivs, pr, M)
    own_beat(ivs, pr, M, O)
    callers(rows, tdate, flagged)
    jobs = [("sound", 2.5), ("joint shift", 2.5), ("joint shift, 30% masked", 2.5)]
    ordered_worlds(worlds(ivs, M, O, a.runs, a.procs, jobs), jobs, a.runs)
    beats(ivs, pr, M, O, a)


def callers(rows, tdate, flagged):
    print("\nIs the off-beat label about one animal, and does it matter which way it missed?")
    for n, how in (("same pulse interval three times", dict(steady=True)),
                   ("early onsets only", dict(side=-1)), ("late onsets only", dict(side=1))):
        sc.line(n, sc.arm(rows, tdate, flagged, sc.wearer, lambda r: r["focal"] == 0, **how))


def beats(ivs, pr, M, O, a):
    jobs = [(f"beat {m}", h) for m in ("1", "0.75", "0.5", "0.25", "0") for h in (2.5, 5.0)]
    q = fitted(ivs, pr, M, O)[0]
    beat_worlds(worlds(ivs, M, O, a.runs // 2, a.procs, jobs), jobs, a.runs // 2,
                (q["heard on / heard off"][0], q["heard off"][0]))


if __name__ == "__main__":
    main()
