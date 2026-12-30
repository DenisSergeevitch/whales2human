"""python3 whole_scores.py VERSION4 MENDED: two parts of ../echo-version-4/count4.py counted again after the review of #4607.

1. The same reliability. count4.py sorts the lines by score and, among lines of one score, puts the backed ones first. Its limit could stop inside such a group,
   but the minutes were then counted with the whole group. So the lines let in were less reliable than asked. Here a limit is tried only at the end of a group
   of equal scores, in the count and in every draw.
2. 10,000 draws, as plan.md says. count4.py took 4,000 for this comparison and 2,000 for the range of the rank tie of the distance. All its other ranges had 10,000.

count4.py itself stays as it was locked. "first" is its way, "whole" the way of 1. VERSION4 is ../echo-version-4/new, MENDED the tables of read41.py.
"""
import sys
sys.path.insert(0, "../echo-version-4"); import count4 as c
import numpy as np


def equal(name, M, L, whole, runs):
    """How many minutes of M does each finder find, if the new one's limit is raised until as large a share of its lines is backed as of the old one's?"""
    days = sorted({c.day(r) for r in M} | {c.day(r) for r in L}); at = {d: i for i, d in enumerate(days)}; m = np.array([at[c.day(r)] for r in M]); best, S, D, B = {}, {}, {}, {}
    G = c.group(L, lambda r: (r["finder"], r["recording"]))
    for f in ("old", "new"):
        q = sorted(((float(r["score"]), float(c.backed(r) == "1"), at[c.day(r)]) for r in L if r["finder"] == f and c.backed(r) != "-1"), reverse=True)
        S[f], B[f], D[f] = np.array([x[0] for x in q]), np.array([x[1] for x in q]), np.array([x[2] for x in q])
        fits = lambda u, r: abs(float(u["mid"]) - float(r["mid"])) <= 20 and abs(float(u["ms"]) + float(u["way"]) * (float(r["mid"]) - float(u["mid"])) - 1 - float(r["ms"])) < 4
        best[f] = np.array([max((float(u["score"]) for u in G[f, r["recording"]] if fits(u, r)), default=-np.inf) for r in M])
    ends = np.flatnonzero(np.r_[S["new"][1:] != S["new"][:-1], True]) if whole else np.arange(len(S["new"]))          # where a limit may stand

    def two(n):
        w = n[D["old"]]; goal = (w * B["old"]).sum() / max(w.sum(), 1e-9); every = max(n[m].sum(), 1e-9); a = 100 * (n[m] * np.isfinite(best["old"])).sum() / every
        w = n[D["new"]]; lines, good = np.cumsum(w)[ends], np.cumsum(w * B["new"])[ends]; k = np.flatnonzero((good / np.maximum(lines, 1e-9) >= goal - 1e-12) & (lines >= 20))
        if not len(k): return a, 0., -a, np.nan
        limit = S["new"][ends[k[-1]]]; return a, 100 * (n[m] * (best["new"] >= limit)).sum() / every, 100 * (n[m] * (best["new"] >= limit)).sum() / every - a, limit
    one = np.ones(len(days)); v = two(one); T = np.array([two(n) for n in np.random.default_rng(0).multinomial(len(days), one / len(days), runs)]); q = [(v[i], *np.quantile(T[:, i], (.025, .975))) for i in range(3)]
    k = S["new"] >= v[3]; print(f"  {name}, {'whole' if whole else 'first'}, {runs} draws: old {c.say(q[0])}, new {c.say(q[1])}, difference {c.say(q[2], True)}; limit {v[3]:.2f}, lines let in {k.sum()}, backed {B['new'][k].sum():.0f} = {100 * B['new'][k].mean():.2f} of 100, asked {100 * B['old'].mean():.2f}")
    return T[:, 2]


print("1 THE SAME RELIABILITY, US Atlantic. Minutes of a known whale found, of 100")
for name, F in zip(("version 4", "mended"), sys.argv[1:3]):
    for t, keep in (("places that voted", lambda p: p in c.VOTE), ("Gulf of Maine", lambda p: p not in c.VOTE)):
        M = [r for r in c.table(F, "atlantic-minutes.csv.gz") if float(r["ms"]) >= c.EARLY and keep(c.place(r))]; L = [r for r in c.table(F, "atlantic-lines.csv.gz") if keep(c.place(r))]
        print(f" {name}, {t}: {len(M)} minutes"); equal(name, M, L, False, 4000); a, b = (equal(name, M, L, w, c.RUNS) for w in (False, True)); print(f"  draws in which the whole groups change the difference: {(np.abs(a - b) > 1e-9).sum()} of {c.RUNS}")

print("\n2 DISTANCE, rank tie of the learned distance with the four microphones, range from 10,000 draws of days")
for name, F in zip(("version 4", "mended"), sys.argv[1:3]):
    H = {r["recording"]: float(r["depth"]) for r in c.table(F, "atlantic-recordings.csv.gz") if not r["error"]}
    rows = c.group([r for r in c.table(F, "atlantic-minutes.csv.gz") if float(r["ms"]) >= c.EARLY and c.place(r) in c.DEEP], lambda r: (r["recording"], r["whale"]))
    for f in ("old", "new"):
        R = []
        for (rec, _), v in rows.items():
            q = [(c.alone(float(r[f]), H[rec]), float(r["range"]) / 1e3) for r in v if r[f] and c.alone(float(r[f]), H[rec]) > 0]
            if q: a, b = np.median(q, 0); R.append(dict(recording=rec, learned=c.KM * a ** c.POWER, four=b))
        t = lambda R: c.tie([r["learned"] for r in R], [r["four"] for r in R], np.array([c.place(r) for r in R])); G = list(c.group(R, c.day).values()); g = np.random.default_rng(0)
        T = np.array([t([r for i in g.integers(0, len(G), len(G)) for r in G[i]]) for _ in range(c.RUNS)]); say = lambda x: "{:+.2f} to {:+.2f}".format(*np.quantile(x, (.025, .975)))
        print(f"  {name}, {f} lines, {len(R)} whales: {t(R):+.2f}, first {len(T[:2000])} draws {say(T[:2000])}, all {c.RUNS} {say(T)}")
