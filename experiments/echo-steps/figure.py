#!/usr/bin/env python3
"""The pictures of the result page from the tables beside this program: python3 figure.py new new/counted.csv OUT

steps.png     steps 1 to 4 at each place, with the range over the recordings and the limit of the mark
ground.png    step 5: the two numbers of each hydrophone at a place, those of T-3987 against the new ones
"""
import pathlib, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

FOLDER, COUNTED, OUT = sys.argv[1:4]; sys.argv = [sys.argv[0], FOLDER, COUNTED]
import count_steps as c

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c4c4c4", "axes.linewidth": .8, "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#191919", "savefig.dpi": 170})
BLUE, ORANGE, SOFT, PALE = "#257de0", "#f47230", "#666666", "#c9c9c9"
NAMES = {"PHR A": "Pearl and Hermes A", "PHR B north": "Pearl and Hermes B, north", "PHR B south": "Pearl and Hermes B, south", "Wake east": "Wake, east", "Wake west": "Wake, west", "Ladd": "Ladd Seamount"}
RUNS = 2000


def tidy(a):
    a.grid(color="#ececec", lw=.7); a.set_axisbelow(True)
    for s in ("top", "right"): a.spines[s].set_visible(False)


def values():
    """place -> for each of the four steps: value, lower and upper end, how many recordings, whether the mark is given."""
    R = [r for r in c.table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; L = c.group(c.table("lines"), "recording"); o = {p: {} for p in c.ORDER if p in place.values()}
    whole = {k: (sum(q["sense"] == "1" for q in v), sum(q["sense"] == "-1" for q in v)) for k, v in L.items()}; clean = {k for k, (a, b) in whole.items() if a >= c.LINES and b <= c.TURNED * a}
    for p in o:
        u = [(sum(q[1] for q in h), sum(q[0] for q in h)) for k in place if place[k] == p and (h := c.halves(L[k]))]
        if u: s = c.share(u); o[p]["find"] = 100 * s[0], 100 * s[1], 100 * s[2], len(u), len(u) >= c.FEWEST
        v = [(sum(int(q["new"]) for q in g), len(g)) for k, g in c.group([r for r in c.table("cleaned") if r["recording"] in clean], "recording").items() if place[k] == p]
        if v: s = c.share(v); o[p]["take out"] = 100 * s[0], 100 * s[1], 100 * s[2], len(v), len(v) >= c.FEWEST
    W, X = c.whales_away(clean, place), c.tails_and_wind(clean, place)
    for p in o:
        q = [x for x in W if x[1] == p]; names = sorted({x[0] for x in q}); at = [[i for i, x in enumerate(q) if x[0] == n] for n in names]; d, y = (np.array([x[i] for x in q]) for i in (2, 3)); f = lambda i: (lambda k: c.tie(d[k], y[k], np.zeros(len(k), int)))(np.concatenate([at[j] for j in i]).astype(int))
        if len(q) > 3: o[p]["distance"] = *c.drawn(names, f, runs=RUNS), len(names), len(q) >= 10 and len(names) >= c.FEWEST
        q = [x for x in X if x["place"] == p]; t, w = (np.array([x[k] for x in q]) for k in ("tail", "wind")); g = np.unique([x["dep"] for x in q], return_inverse=True)[1]
        if len(q) > 3: o[p]["waves"] = *c.drawn(q, lambda i: c.tie(t[i], w[i], g[i]), runs=RUNS), len(q), len(q) >= 2 * c.FEWEST
    return o


def steps(o):
    P = list(o); f, A = plt.subplots(1, 4, figsize=(12.6, 1.5 + .42 * len(P)), sharey=True, facecolor="white"); f.subplots_adjust(.165, .16, .985, .80, wspace=.1); y = np.arange(len(P))[::-1]
    LOOK = {"find": ("1  Find", "false lines for 100 lines", (0, 40), 10, -1, (0, 10, 20, 30)), "take out": ("2  Take out", "echo lines gone, of 100", (0, 100), 80, 1, (0, 20, 40, 60, 80)), "distance": ("3  Distance", "far whales and lost high tones,\nrank correlation", (-1, 1), -.25, -1, (-1, -.5, 0, .5)), "waves": ("4  Waves", "length of the tail and wind,\nrank correlation", (-1, 1), .25, 1, (-1, -.5, 0, .5, 1))}
    for a, (k, (title, label, span, limit, way, ticks)) in zip(A, LOOK.items()):
        tidy(a); a.grid(axis="y", visible=False); a.set(xlim=span, ylim=(-.6, len(P) - .4), xlabel=label, xticks=ticks); a.tick_params(axis="y", length=0); a.set_title(title, loc="left", fontsize=11, weight="bold", pad=8); a.axvspan(*((span[0], limit) if way < 0 else (limit, span[1])), color="#eaf2fd", lw=0, zorder=0); a.axvline(limit, color=SOFT, lw=1, ls=(0, (4, 3)), zorder=1)
        for i, p in zip(y, P):
            if k not in o[p]: a.text(np.mean(span), i, "nothing to count", ha="center", va="center", fontsize=8.5, color=SOFT, bbox=dict(fc="white", ec="none", pad=1.5, alpha=.85)); continue
            v, lo, hi, n, given = o[p][k]; colour = PALE if not given else BLUE if way * (v - limit) >= 0 else ORANGE; a.plot(np.clip([lo, hi], *span), [i, i], color=colour, lw=2, solid_capstyle="round", zorder=2); a.plot(np.clip(v, *span), i, "o", ms=9, color=colour, mec="white", mew=1.5, zorder=3, clip_on=False)
    A[0].set_yticks(y, [NAMES.get(p, p) for p in P])
    f.legend([Line2D([], [], marker="o", color=k, ms=9, mec="white", lw=2) for k in (BLUE, ORANGE, PALE)] + [Patch(fc="#d5e5fb")], ["passes", "does not pass", "too little to say", "where a place passes"], loc="upper left", bbox_to_anchor=(.158, 1.0), ncol=4, frameon=False, fontsize=9.5, handletextpad=.6, columnspacing=1.8)
    f.savefig(pathlib.Path(OUT) / "steps.png"); print("steps.png", {p: {k: tuple(round(float(x), 2) for x in v[:3]) for k, v in q.items()} for p, q in o.items()})


def name_them(a, points, words):
    """Write each name beside its point where it hides nothing."""
    a.figure.canvas.draw(); r = a.figure.canvas.get_renderer(); at = a.transData.transform(points); hit = [(x - 7, y - 7, x + 7, y + 7) for x, y in at]; box = a.get_window_extent(r)
    for (x, y), p, word in sorted(zip(at, points, words), key=lambda q: -q[0][1]):
        best = None
        for dx, dy, ha, va in ((8, 0, "left", "center"), (-8, 0, "right", "center"), (0, 8, "center", "bottom"), (0, -8, "center", "top"), (7, 7, "left", "bottom"), (-7, 7, "right", "bottom"), (7, -7, "left", "top"), (-7, -7, "right", "top"), (8, 14, "left", "bottom"), (8, -14, "left", "top"), (-8, 14, "right", "bottom"), (-8, -14, "right", "top")):
            t = a.annotate(word, p, xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=7.5, color=SOFT); b = t.get_window_extent(r); b = b.x0, b.y0, b.x1, b.y1; bad = sum(max(0, min(b[2], h[2]) - max(b[0], h[0])) * max(0, min(b[3], h[3]) - max(b[1], h[1])) for h in hit) + 1e4 * (b[0] < box.x0 or b[2] > box.x1 or b[1] < box.y0 or b[3] > box.y1)
            if best is None or bad < best[0] - 1e-6: best and best[1].remove(); best = bad, t, b
            else: t.remove()
            if bad == 0: break
        hit.append(best[2])


def ground():
    A, B = c.units(c.whales(c.KNOWN)), c.units(c.whales(COUNTED)); K = [u for u in sorted(A) if u in B]; f, X = plt.subplots(1, 2, figsize=(10.4, 4.9), facecolor="white"); f.subplots_adjust(.07, .115, .99, .86, wspace=.19)
    for a, i, title, unit in zip(X, (1, 2), ("What comes back", "The stretch"), ("dB of the click", "share later than .15 ms")):
        v = np.array([(A[u][i], B[u][i]) for u in K]); lo, hi = v.min(), v.max(); m = .08 * (hi - lo); tidy(a); a.plot([lo - m, hi + m], [lo - m, hi + m], color=PALE, lw=1.2, zorder=1); a.set(xlim=(lo - m, hi + m), ylim=(lo - m, hi + m), xlabel=f"T-3987, {unit}", ylabel=f"new recordings, {unit}"); a.set_title(title, loc="left", fontsize=11, weight="bold", pad=8)
        for u, (x, y) in zip(K, v): e = min(A[u][0], B[u][0]) >= c.UNIT; a.plot(x, y, "o", ms=9, color=BLUE if e else "white", mec="white" if e else BLUE, mew=1.4, zorder=3)
        name_them(a, v, [f"{NAMES.get(u[0], u[0]).replace('Pearl and Hermes', 'P&H').replace(',', '')} {u[1]}" for u in K])
    f.legend([Line2D([], [], marker="o", ls="", color=BLUE, ms=9, mec="white"), Line2D([], [], marker="o", ls="", mfc="white", mec=BLUE, mew=1.4, ms=8.5), Line2D([], [], color=PALE, lw=1.5)], ["a hydrophone with three recordings or more on both lists", "fewer, not in the count", "the same twice"], loc="upper left", bbox_to_anchor=(.068, 1.0), ncol=3, frameon=False, fontsize=9.5)
    f.savefig(pathlib.Path(OUT) / "ground.png"); print("ground.png", len(K), "hydrophones")


if __name__ == "__main__": steps(values()); ground()
