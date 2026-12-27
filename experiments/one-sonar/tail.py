"""T-1755, found after the fact: the joint hunt of 2021 that carries the excess ends in clicks that both tags list. tail.py EXPERIMENTS CLALL

as is     | moved   the clicks after the long silence are taken from both whales, so both dives end before it
          | sixty   T-1229's own rule, applied blindly: no dive counts whose end lies within 60 s of a shared click
"""
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("rules", os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.py")); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
import numpy as np
from multiprocessing import get_context
cs, ht, s, ph = R.cs, R.ht, R.s, R.ph
READ = {"published": ("cut", "cut", "all", "nine"), "T-1229": ("moment", "whole", "usual", "seven"), "passes": ("kept", "whole", "usual", "seven")}
DATE = "sw21_215"
near = lambda x, y: np.array([np.abs(y - v).min() <= .02 for v in x])


def last(t, end):
    """Where the longest silence of the last five minutes of a dive begins and ends."""
    w = t[(t > end - 300) & (t <= end + .001)]; i = np.argmax(np.diff(w)); return w[i], w[i + 1]


def doubtful():
    """Ends of dives within 60 s of a shared click, by the rule and on the seven dates of T-1229."""
    out = set()
    for date, groups in cs.SHARED_CLICKS.items():
        for g in groups:
            w = {k: cs.Whale(*CLICKS[k]) for k in g}
            for k in g:
                twice = np.concatenate([cs.shared(w[k].t + g[k], w[v].t + g[v]) for v in g if v != k])
                out |= {(k, round(e)) for e in (w[k].end + g[k])[cs.beside(w[k].end + g[k], twice)]}
    return out


def job(a):
    name, how = a; clicks = dict(CLICKS)
    if how == "moved":
        for k, (lo, hi) in CUT.items(): t, z = clicks[k]; keep = (t <= lo) | (t > hi); clicks[k] = t[keep], z[keep]
    flat, deep = R.build(clicks, *READ[name])
    if how == "sixty":
        bad = doubtful(); keep = [not any((k, round(e)) in bad for k, e in zip(w["tags"], w["close"])) for w in deep]
        flat, deep = ([x for x, k in zip(v, keep) if k] for v in (flat, deep))
    ph.DRAWS = 50000
    line = f"{name:10s} {how:6s} {len(flat):3d}"
    for part, f in (("planned", flat), ("planned, dates with buzzes", [w for w in flat if w[0] in s.BUZZES])):
        r = s.Test(f).run(); lo, hi = s.limits(r); line += f" | {part} {r['ratio']:.3f} ({lo:.3f}-{hi:.3f}), p high {r['high']:.4f}"
    for side in ("start", "end"):
        q = ph.test(deep, side, np.random.default_rng(79)); line += f" | {side} {q['ratio']:.3f} ({q['lo']:.3f}-{q['hi']:.3f}), p low {q['low']:.3f} high {q['high']:.3f}"
    return line


if __name__ == "__main__":
    CLICKS = {k: v for k, v in cs.read(sys.argv[2]).items() if any(k in g for gs in ht.NEAR.values() for g in gs)}
    g = ht.NEAR[DATE][0]; a, b = g; w = {k: cs.Whale(*CLICKS[k]) for k in g}; T = {k: CLICKS[k][0] + g[k] for k in g}
    u, v = min(((x, y) for x in w[a].end[w[a].hunt] + g[a] for y in w[b].end[w[b].hunt] + g[b]), key=lambda q: abs(q[0] - q[1]))
    CUT, close = {}, {}
    for k, e in ((a, u), (b, v)):
        lo, hi = last(T[k], e); CUT[k] = lo - g[k] + .001, e - g[k] + .001; close[k] = T[k][(T[k] >= hi) & (T[k] <= e + .001)]
        print(f"{k}: silent {hi - lo:.0f} s, then {len(close[k])} clicks in {e - hi:.0f} s")
    before = T[a][(T[a] > last(T[a], u)[0] - 600) & (T[a] <= last(T[a], u)[0])]
    odd = [near(close[a] - d, T[b]).mean() for d in np.arange(200, 900, 7.3)]
    print(f"the two dives end {abs(u - v):.1f} s apart. Closing clicks of a with one of b within 20 ms: {near(close[a], T[b]).sum()} of {len(close[a])}, of b with one of a: {near(close[b], T[a]).sum()} of {len(close[b])}")
    print(f"the ten minutes before the silence: {near(before, T[b]).mean():.0%} of a's clicks. The closing clicks laid 200 to 900 s earlier: {np.mean(odd):.0%}, at most {max(odd):.0%}\n")
    with get_context("fork").Pool(8) as p: print(*p.map(job, [(n, h) for n in READ for h in ("as is", "moved", "sixty")], 1), sep="\n")
