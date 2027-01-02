#!/usr/bin/env python3
"""Draws full-stop.png: how many rows of the same voice stand before and after a row, by the way the row ends. Needs Pillow and NumPy.

    python3 figure.py ROWS.csv PAIRS.csv OUT.png [SEA]

The counting is that of score.py: only rows whose end is sure, every encounter with the same weight for both kinds of end, the low mark from rows minutes apart. 1 is one row of the same voice, heard as clearly as the rows are on the whole.
The dashed line is where 0 would lie with the other low mark, from rows that sound at the same time: the mean over both kinds of end.
The bands are 95% ranges from 2,000 draws of whole encounters. Their arms are not made longer, so they only show how much the lines tremble. They decide nothing."""
import collections, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import score as S
UP, W, H, L, R, TOP, LOW = 3, 1500, 640, 96, 40, 118, 560              # finer drawing; pixels
INK, SOFT, GRID, KIND = "#191919", "#5f5f5f", "#e2e2e2", {"slow": "#d9601a", "pace": "#1f6fd0"}
CUTS = [.6, 3, 6, 10, 15, 20, 30]                                       # s from the row


def lines(rows, pairs, sea):
    """for each kind of end and side: own rows in 10 s, by distance from the row, with the ends of the range"""
    Q = [r for r in S.load(rows)[0] if r["sea"] == sea and r["ended"]]; M = S.marks(pairs, sea); low, other = M["minutes"][0], M["together"][0]; usual = np.sqrt(np.concatenate([r["after"][:, 2] for r in Q])).mean(); G = {k: collections.defaultdict(list) for k in KIND}
    for r in Q:
        if r["kind"] in G: G[r["kind"]][r["place"]].append(r)
    E = [e for e in G["slow"] if e in G["pace"]]; rng = np.random.default_rng(1); T = rng.multinomial(len(E), np.ones(len(E)) / len(E), 2000); w = np.array([len(G["slow"][e]) * len(G["pace"][e]) / (len(G["slow"][e]) + len(G["pace"][e])) for e in E]); o = {}
    for k in KIND:
        for side, room in (("before", "back"), ("after", "room")):
            for a, b in zip(CUTS, CUTS[1:]):
                P = np.zeros((len(E), 3))
                for i, e in enumerate(E):
                    V = [r for r in G[k][e] if r[room] >= min(b, 30.)]
                    if V: P[i] = w[i] * np.array([np.mean([S.own(r, side, low, a, b) for r in V]), np.mean([np.sqrt(r["clear"]) for r in V]), np.mean([S.own(r, side, low, a, b) - S.own(r, side, other, a, b) for r in V])])
                f = lambda M: M[..., 0] / M[..., 1] / usual / (1 - low) * 10 / (b - a); D = f(np.stack([T @ P[:, 0], T @ P[:, 1]], -1)); o[k, side, a, b] = (float(f(P.sum(0))), *np.nanpercentile(D, [2.5, 97.5]), float(f(P.sum(0)[[2, 1]])))
    return o, sum(len(G["slow"][e]) for e in E), sum(len(G["pace"][e]) for e in E), len(E)


def main(rows, pairs, out, sea="gulf"):
    o, n, m, e = lines(rows, pairs, sea); high = max(.6, np.ceil(10 * max(v[2] for v in o.values())) / 10); least = min(0., np.floor(10 * min(v[1] for v in o.values())) / 10)
    im = Image.new("RGB", (W * UP, H * UP), "white"); d = ImageDraw.Draw(im, "RGBA"); text = lambda x, y, s, size=17, fill=INK, anchor="lm": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
    mid, gap = (L + W - R) / 2, 62; X = lambda side, s: mid - gap - s / 30 * (mid - gap - L) if side == "before" else mid + gap + s / 30 * (W - R - mid - gap); Y = lambda v: LOW - (v - least) / (high - least) * (LOW - TOP)
    text(20, 30, "Does the same voice go on after the row?", 26); text(20, 66, "rows of the same voice in 10 s", 16, SOFT)
    step = .2 if high - least <= 1.6 else .5
    for v in np.arange(np.ceil(least / step) * step, high + .01, step): d.line([(L * UP, Y(v) * UP), ((W - R) * UP, Y(v) * UP)], fill=GRID if abs(v) > .01 else SOFT, width=UP); text(L - 12, Y(v), f"{abs(v) if abs(v) < .01 else v:.1f}", 16, SOFT, "rm")
    for side in ("before", "after"):
        for s in (0, 10, 20, 30): text(X(side, s), LOW + 20, "0" if not s else f"{s} s", 16, SOFT, "mm")
    text((L + mid - gap) / 2, LOW + 48, "before the row", 17, INK, "mm"); text((W - R + mid + gap) / 2, LOW + 48, "after the row", 17, INK, "mm"); d.rectangle([(mid - gap + 9) * UP, TOP * UP, (mid + gap - 9) * UP, LOW * UP], fill="#f3f3f3"); text(mid, (TOP + LOW) / 2, "the row", 17, SOFT, "mm")
    for k, c in KIND.items():
        rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        for side in ("before", "after"):
            P = [((a + b) / 2, *o[k, side, a, b][:3]) for a, b in zip(CUTS, CUTS[1:])]
            d.polygon([(X(side, s) * UP, Y(lo) * UP) for s, _, lo, hi in P] + [(X(side, s) * UP, Y(hi) * UP) for s, _, lo, hi in P[::-1]], fill=(*rgb, 38)); d.line([(X(side, s) * UP, Y(v) * UP) for s, v, _, _ in P], fill=c, width=3 * UP, joint="curve")
            for s, v, _, _ in P: d.ellipse([(X(side, s) - 5) * UP, (Y(v) - 5) * UP, (X(side, s) + 5) * UP, (Y(v) + 5) * UP], fill=c, outline="white", width=UP)
    for side in ("before", "after"):
        P = [(X(side, (a + b) / 2), Y((o["slow", side, a, b][3] + o["pace", side, a, b][3]) / 2)) for a, b in zip(CUTS, CUTS[1:])]
        for (x, y), (u, v) in zip(P, P[1:]):
            n_ = max(1, int(np.hypot(u - x, v - y) / 14)); [d.line([((x + (u - x) * i / n_) * UP, (y + (v - y) * i / n_) * UP), ((x + (u - x) * (i + .55) / n_) * UP, (y + (v - y) * (i + .55) / n_) * UP)], fill=INK, width=int(1.6 * UP)) for i in range(n_)]
    text(W - R, Y(o["slow", "after", 20, 30][3]) - 34, "0 by the second mark", 16, INK, "rm")
    for i, (k, name) in enumerate((("slow", f"the row ends slowly ({n})"), ("pace", f"the row ends at full pace ({m})"))): x = W - R - 640 + 300 * i; d.ellipse([(x - 6) * UP, 60 * UP, (x + 6) * UP, 72 * UP], fill=KIND[k]); text(x + 14, 66, name, 17)
    im.resize((W, H), Image.LANCZOS).save(out, optimize=True); print(f"{n} slow ends and {m} at full pace, {e} encounters. Own rows in 10 s, and where 0 would lie by the second mark")
    for (k, side, a, b), v in o.items(): print(f"  {k} {side:6s} {a:g} to {b:g} s: {v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f}), {v[3]:.2f}")


if __name__ == "__main__": main(*sys.argv[1:5])
