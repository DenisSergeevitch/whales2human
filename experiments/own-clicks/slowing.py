#!/usr/bin/env python3
"""Do the calls break off, or do they slow down? And do long rows make the wrong forecasts? Asked after the count, by @sergey-nechaev in the review of 26 December 2026. No verdict hangs on it.

    python3 slowing.py calls.csv others.csv               every sure forecast of the test, for both readers
    python3 slowing.py source S01.csv                     the calls off Dominica on which W01 was found
    python3 slowing.py picture calls.csv S01.csv OUT.png  the last five gaps of every call

The wide gap is the first one of 100 ms, from the gap that ends at click nine on. How the call went before it: the gap just before the wide one, in times of the middle of the three gaps before that.
"""
import csv, sys
import numpy as np
import count, words as W

EVEN, SLOWING = 1.1, 1.3                          # below EVEN: even until the wide gap; from SLOWING on: slowing already
SEAS = dict(gulf="Gulf of Mexico", pacific="Pacific Islands")
ms = lambda text: np.array([float(x) for x in text.split()]) / 1e3


def wide(g): return next((i for i in range(W.WAIT - 2, len(g)) if g[i] >= W.LONG), None)


def last(g): k = wide(g); return 1e3 * np.asarray(g)[k - 4:k + 1]                    # ms


def before(g): x = last(g); return x[3] / np.median(x[:3])


def tell(G, ends=None):
    """G: gaps of every call with a forecast. ends: does it end within two clicks?"""
    L = np.array([last(g) for g in G]); x = np.array([before(g) for g in G]); h = np.array([len(g) - wide(g) - 1 <= 2 for g in G]) if ends is None else np.array(ends)
    print("      last five gaps up to the wide one, middle of each: " + " ".join(f"{v:.0f}" for v in np.median(L, 0)) + " ms")
    print(f"      each of the last four longer than the one before it: {(np.diff(L[:, 1:]) > 0).all(1).sum()} of {len(L)}")
    print("      right, by the way before the wide gap: " + ", ".join(f"{name} {h[m].sum()} of {m.sum()}" for name, m in (("even", x < EVEN), ("in between", (x >= EVEN) & (x < SLOWING)), ("slowing already", x >= SLOWING))))
    return x, h


def main(calls, others):
    R = count.table(calls, others)
    for way, col in (("place", "g"), ("second", "g2")):
        print(f"\n{count.WAYS[way]}")
        for sea in SEAS:
            Q = [r for r in R if r["sea"] == sea and r[way] in ("right", "wrong")]; right = [r[way] == "right" for r in Q]; print(f"   {SEAS[sea]}: {sum(right)} of {len(Q)} sure forecasts right"); x, h = tell([r[col] for r in Q], right)
            E = {}
            for r, a, b in zip(Q, x, h): t = E.setdefault(r["encounter"], np.zeros(4)); t += (b and a >= SLOWING, a >= SLOWING, b and a < EVEN, a < EVEN)
            E = np.array(list(E.values())); d = lambda t: t[0] / t[1] - t[2] / t[3]; g = np.random.default_rng(1); a, b = np.nanpercentile([d(E[g.integers(0, len(E), len(E))].sum(0)) for _ in range(2000)], (2.5, 97.5)); print(f"      slowing already less even: {d(E.sum(0)):+.3f} ({a:+.3f} to {b:+.3f}), whole encounters drawn again")
            long = np.array([len(r[col]) + 1 > count.LONGEST for r in Q]); print(f"      rows of more than {count.LONGEST} clicks: right {h[long].sum()} of {long.sum()}; of {count.LONGEST} clicks or less: {h[~long].sum()} of {(~long).sum()}")
            q = [(r["encounter"], r[col], r["pace"]) for r in R if r["sea"] == sea]
            for name, z, most in (("as planned", q, count.LONGEST), (f"with rows of {count.LONGEST} clicks or less on both sides", [c for c in q if len(c[1]) + 1 <= count.LONGEST], count.LONGEST), ("with rows of any length on both sides", q, 10 ** 6)):
                T = count.counting(z, most); gain = [t[1] - t[2] for t in T]; a, b = count.limits(gain, [t[0] for t in T]); print(f"      rule 1 {name}: right {sum(t[1] for t in T)} of {len(T)}, calls that had not slowed at that click let expect {sum(t[2] for t in T):.1f}, more by {np.mean(gain):+.3f} ({a:+.3f} to {b:+.3f})")


def dominica(path):
    import made_up
    return [np.array(g) for g in made_up.times(path) if wide(g) is not None]


def source(path): G = dominica(path); print(f"Off Dominica: {sum(len(g) - wide(g) - 1 <= 2 for g in G)} of {len(G)} forecasts right"); tell(G)


def picture(calls, path, out):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from figure import BLUE, INK, GRID
    P = [("Off Dominica, where W01 was found", dominica(path))] + [(SEAS[sea], [ms(r["gaps_ms"]) for r in csv.DictReader(open(calls)) if r["sea"] == sea and r["place"] in ("right", "wrong")]) for sea in SEAS]
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True); fig.subplots_adjust(.05, .09, .985, .86, wspace=.06)
    for a, (name, G) in zip(ax, P):
        L = np.array([last(g) for g in G]); a.axhline(100, color="#888883", lw=1, ls=(0, (4, 3)), zorder=1); m = np.median(L, 0)
        for x in L: a.plot(range(5), np.clip(x, 15, 600), color=BLUE, lw=.7, alpha=.35 if len(L) < 100 else .13, zorder=2)
        a.plot(range(5), m, "o-", color=INK, lw=2, ms=5, mec="white", mew=1, zorder=5)
        for i, v in enumerate(m): a.annotate(f"{v:.0f}", (i, v), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10.5, fontweight="bold", color=INK, zorder=6, bbox=dict(boxstyle="round,pad=.12", fc="white", ec="none", alpha=.8))
        a.set_yscale("log"); a.set_ylim(15, 620); a.set_yticks([25, 50, 100, 200, 400]); a.set_yticklabels(["25", "50", "100", "200", "400"]); a.minorticks_off(); a.set_xlim(-.3, 4.3); a.set_xticks(range(5)); a.set_xticklabels(["4 before", "3 before", "2 before", "1 before", "wide gap"]); a.tick_params(length=0); [a.spines[s].set_visible(False) for s in ("top", "right")]
        a.set_title(f"{name}, {len(L)} calls", loc="left", fontsize=11, fontweight="bold", pad=10); a.grid(axis="y", color=GRID, lw=.6); a.set_axisbelow(True)
    ax[0].set_ylabel("length of the gap, ms"); fig.savefig(out, dpi=150); plt.close(fig)


if __name__ == "__main__": source(sys.argv[2]) if sys.argv[1] == "source" else picture(*sys.argv[2:]) if sys.argv[1] == "picture" else main(*sys.argv[1:])
