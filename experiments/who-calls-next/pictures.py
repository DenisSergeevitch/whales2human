#!/usr/bin/env python3
"""The four pictures of the page.

    python3 pictures.py calls.csv voices.csv alone.csv looks.csv [dswp-2014-2016-retagged-maor-2025.csv]      after beside.py and same_weight.py

next-calls.png   every next call after .6 to 10 s
encounters.png   the step of every encounter, and with source S19A of SOURCES.md that of every tag off Dominica
evening.png      the ten minutes with the most calls, a row for each voice
steps.png        the table on top of the page and the check, read from same_weight.txt
"""
import csv, datetime, pathlib, re, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import next as nx, voice

INK, SOFT, GRID, BASE, BLUE, ORANGE, GREY = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0", "#f47230", "#a9a9a9"
WHILE, SAME = 600., .5                                   # s; two groups of calls are one voice if their calls have on average half of the likeness of two halves
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": BASE, "xtick.color": SOFT, "ytick.color": SOFT, "axes.labelcolor": SOFT})


def save(fig, name): fig.savefig(name, dpi=170, facecolor="white"); plt.close(fig); Image.open(name).convert("RGB").quantize(128).save(name); print(name)


def plain(ax, *keep): [s.set_visible(k in keep) for k, s in ax.spines.items()]; ax.tick_params(length=0, labelsize=10); ax.set_axisbelow(True)


def next_calls(C, A, r):
    """Every next call as a dot: the pause before it and how alike the two calls are. A dot is as big as the halves of its two calls are alike, for so much it weighs in the mean."""
    k = C.next & C.near((.6, 10.)); count = r["w"][C.of] > 0; low, high = -.62, 1.32; y = np.clip(C.like / np.maximum(C.top, .05), low + .03, high - .03); g = np.random.default_rng(0); D = g.integers(0, C.n, (2000, C.n)); keeps = A.keeps(); o = r["ratio"]["later"][0]
    fig, ax = plt.subplots(figsize=(10.4, 6.5)); fig.subplots_adjust(.05, .1, .785, .85); ax.set_xscale("log"); ax.set_xlim(.58, 10.3); ax.set_ylim(low, high); ax.axvline(2.5, color=BASE, lw=1.2)
    for q, c in ((k & ~count, GREY), (k & count, BLUE)): ax.scatter(C.quiet[q], y[q], s=3 + 38 * C.top[q] ** 1.5, color=c, alpha=.5, lw=0, zorder=3)
    for j, p in enumerate(nx.PAUSES[:5]):
        q = C.next & C.near(p); a, b = np.bincount(C.of[q], C.like[q], C.n), np.bincount(C.of[q], C.top[q], C.n); m, l = a.sum() / b.sum(), nx.limits(a[D].sum(1) / np.maximum(b[D].sum(1), 1e-9)); s = .31 if p[1] <= 2.5 else .67; there = o + s * (keeps[j] - o)
        ax.fill_between(p, *l, color=INK, alpha=.13, lw=0, zorder=2); ax.plot(p, (keeps[j],) * 2, color=INK, lw=1.5, ls=(0, (4, 2)), zorder=4); ax.plot(p, (there,) * 2, color=ORANGE, lw=3.2, solid_capstyle="butt", zorder=5); ax.plot(p, (m, m), color=INK, lw=3.2, solid_capstyle="butt", zorder=5)
    ax.plot((.6, 10), (o, o), color=INK, lw=1.5, ls=(0, (1, 1.6)), zorder=4)
    for h, at, t, c, z in ((keeps[4], .86, "One whale that clicks\nalone keeps so much", INK, (0, (2, 1))), (there, .655, "Here the mean would lie\nif it went as off Dominica", ORANGE, "-"), (m, .455, "Mean of the dots, in grey\nits limits", INK, "-"), (o, .255, "Calls 1 to 5 minutes\napart", INK, (0, (1, 1)))): ax.plot((10.35, 10.75, 11.1), (h, at, at), color=c, lw=1.6, ls=z, clip_on=False); ax.text(11.4, at, t, color=INK, fontsize=9.8, va="center", linespacing=1.3)
    ax.set_xticks((.6, 1, 1.5, 2.5, 4, 6, 10)); ax.set_xticklabels(("0.6 s", "1", "1.5", "2.5", "4", "6", "10 s")); ax.minorticks_off(); ax.set_yticks((0, .5, 1)); ax.set_yticklabels(("0", ".5", "1")); ax.grid(axis="y", color=GRID, lw=.8); plain(ax, "bottom"); ax.set_xlabel("pause between the two calls", fontsize=10.5); ax.text(1.22, high + .02, "short pauses", ha="center", fontsize=10.5, color=SOFT); ax.text(5, high + .02, "long pauses", ha="center", fontsize=10.5, color=SOFT)
    fig.text(.02, .955, "Off Dominica the mean would rise after 2.5 s. In the Pacific it does not", fontsize=14, fontweight="bold", color=INK); fig.text(.02, .912, f"Each dot is a call and the one that follows it, {int((k & count).sum())} blue ones that count and {int((k & ~count).sum())} grey ones. The higher, the more alike: 1 = as two halves of one call", fontsize=9.8, color=SOFT); save(fig, "next-calls.png")


def encounters(r, table):
    """The step of every encounter that counts, and of every tag off Dominica."""
    E = [e for e in csv.DictReader(open("encounters.csv")) if e["why"].startswith("counts")]; E.sort(key=lambda e: (e["place"], e["begin_utc"]), reverse=True); T, total = [], None
    if table:
        import dominica as d
        tag, q, s = d.pairs(d.load(table), 1, np.random.default_rng(0)); u = sorted(set(tag)); X = np.array([[(((q >= x) & (q < y) & (tag == t)).sum(), s[(q >= x) & (q < y) & (tag == t)].sum()) for x, y in (d.SHORT, d.LONG)] for t in u], float); D = X[np.random.default_rng(0).integers(0, len(u), (10000, len(u)))].sum(1); f = lambda v: 100 * (v[..., 1, 1] / v[..., 1, 0] - v[..., 0, 1] / v[..., 0, 0]); total = f(X.sum(0)), nx.limits(f(D)); T = [(t, float(f(x)), int(x[0, 0]), int(x[1, 0]), min(5, x[0, 0] * x[1, 0] / x[:, 0].sum())) for t, x in zip(u, X) if x[:, 0].min() > 0]
    P = [(f"{e['place']}, {datetime.date.fromisoformat(e['begin_utc'][:10]):%-d %b %Y}", 100 * float(e["step"]) if e["step"] else None, int(e["short_pairs"]), int(e["long_pairs"]), float(e["weight"])) for e in E]; edge = 10 * np.ceil(max(abs(x[1]) for x in P + T if x[1] is not None) / 10) + 8
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 8.2), gridspec_kw=dict(wspace=.72)); fig.subplots_adjust(.235, .06, .925, .84)
    for ax, rows, head, (m, l) in ((axes[0], P, "Pacific, callers known by voice", (100 * r["step"][0], [100 * v for v in nx.limits(r["step"][1:])])), (axes[1], T[::-1], "Dominica, callers labelled by people", total or (0, 0))):
        if not rows: ax.axis("off"); continue
        ax.set_xlim(-edge, edge); ax.set_ylim(-1.9, len(rows) - .3); ax.axvline(0, color=INK, lw=1.1, zorder=1); ax.axvline(36, color=ORANGE, lw=1.8, zorder=1); ax.text(edge + 24, len(rows) - .1, "pairs", ha="center", va="bottom", fontsize=9, color=SOFT)
        for i, (name, x, a, b, w) in enumerate(rows):
            ax.axhline(i, color=GRID, lw=.7, zorder=0); ax.text(-edge - 6, i, name, ha="right", va="center", fontsize=9, color=INK); ax.text(edge + 22, i, f"{a} /", ha="right", va="center", fontsize=8.5, color=SOFT); ax.text(edge + 26, i, f"{b}", ha="left", va="center", fontsize=8.5, color=SOFT)
            if x is None: ax.text(-edge / 2, i, "cannot be read", ha="center", va="center", fontsize=8.5, color=SOFT, bbox=dict(fc="white", ec="none", pad=1.5))
            else: ax.scatter(x, i, s=18 + 42 * w, color=BLUE, edgecolor="white", lw=1, zorder=3)
        ax.axhline(-.6, color=BASE, lw=.8); ax.plot(l, (-1.2, -1.2), color=INK, lw=2.6, solid_capstyle="butt", zorder=4); ax.scatter(m, -1.2, marker="D", s=62, color=INK, edgecolor="white", lw=1, zorder=5); ax.text(-edge - 6, -1.2, "all together", ha="right", va="center", fontsize=9.5, fontweight="bold", color=INK)
        ax.set_yticks([]); ax.set_xticks((-100, -50, 0, 50, 100)); ax.set_xticklabels(("−100", "−50", "0", "+50", "+100")); plain(ax); ax.set_title(head, loc="left", fontsize=11.5, fontweight="bold", color=INK, pad=20)
    fig.text(.02, .957, "Off Dominica nearly all tags lie right of 0. In the Pacific the encounters lie on both sides", fontsize=14, fontweight="bold", color=INK); fig.text(.02, .903, "Each dot: how much more often the same whale calls next after a long pause than after a short one, in points of 100. Bigger dots weigh more.\nThe orange line is the step off Dominica, +36. Pairs: next calls after short / long pauses", fontsize=10, color=SOFT, linespacing=1.4); save(fig, "encounters.png")


def evening(C):
    """The ten minutes with the most calls. Calls are put together by average likeness, group by group, until no two groups have half of the likeness of two halves."""
    n = np.array([((C.at == C.at[i]) & (C.start >= t) & (C.start < t + WHILE)).sum() for i, t in enumerate(C.start)]); a = int(np.argmax(n)); t = C.start[a]; k = np.flatnonzero((C.at == C.at[a]) & (C.start >= t) & (C.start < t + WHILE)); I, J = (x.ravel() for x in np.meshgrid(k, k, indexing="ij")); q = (voice.alike(C.O, C.E, I, J) / np.maximum(np.sqrt(C.half[I] * C.half[J]), .2)).reshape(len(k), len(k)); np.fill_diagonal(q, 1); c = fcluster(linkage(squareform(np.clip(1 - q, 0, 2), checks=False), "average"), 1 - SAME, "distance"); names = sorted(set(c), key=lambda v: (-(c == v).sum(), np.flatnonzero(c == v)[0])); row = np.array([names.index(v) for v in c]); m = (C.start[k] - t) / 60; end = np.array([C.R[i]["t"][-1] for i in k]); pause = C.start[k][1:] - end[:-1]; T = datetime.datetime.fromtimestamp(t, datetime.timezone.utc)
    fig, ax = plt.subplots(figsize=(11.6, 5.8)); fig.subplots_adjust(.115, .1, .985, .8); ax.set_xlim(-.15, 10.15); ax.set_ylim(len(names) - .4, -2.6); ax.axhline(-.75, color=BASE, lw=.8)
    for i in range(len(names)): ax.axhline(i, color=GRID, lw=.8, zorder=0); ax.text(-.25, i, f"voice {i + 1}", ha="right", va="center", fontsize=10, color=INK)
    ax.text(-.25, -1.6, "all calls", ha="right", va="center", fontsize=10, color=INK); ax.scatter(m, np.full(len(m), -1.6), s=46, color=SOFT, edgecolor="white", lw=.8, zorder=3); quick = np.r_[False, (pause >= nx.SHORT[0]) & (pause < nx.SHORT[1])]; before = np.r_[0, row[:-1]]; s, same = quick.sum(), (quick & (before == row)).sum()
    for i in np.flatnonzero(quick): ax.plot(m[i - 1:i + 1], row[i - 1:i + 1], color=ORANGE, lw=1.6, zorder=2)
    ax.scatter(m[~quick], row[~quick], s=64, color=BLUE, edgecolor="white", lw=.9, zorder=3); ax.scatter(m[quick], row[quick], s=64, color=ORANGE, edgecolor="white", lw=.9, zorder=4); ax.set_yticks([]); ax.set_xticks(range(0, 11, 2)); ax.set_xticklabels([f"{(T + datetime.timedelta(minutes=x)):%H:%M}" for x in range(0, 11, 2)]); plain(ax, "bottom"); ax.set_xlabel(f"{T:%-d %B %Y}, UTC", fontsize=10.5)
    fig.text(.02, .935, f"Ten minutes at Pearl and Hermes Reef: {len(k)} calls, {len(names)} voices", fontsize=14, fontweight="bold", color=INK); fig.text(.02, .85, f"On top all calls as the microphone hears them, below the same calls by voice. Orange: a call that came .6 to 2.5 s after the last one, {s} in all, {same} of them\nin the same voice as the last one. A name holds for these ten minutes, not for days. A whale that turned may have two rows", fontsize=10, color=SOFT, linespacing=1.4); save(fig, "evening.png"); return len(k), len(names), s, same


def steps():
    """The share of the same whale after short and after long pauses in every collection, as same_weight.txt gives them. Below it the check: the same pairs off Hawaii, both ways."""
    n = r"([-+]?\d+)"; lim = rf"\({n} to {n}\)"; T = pathlib.Path("same_weight.txt").read_text().split("\n\n")[1:]; of = lambda name, way: next([float(v) for v in m] for part in T if part.startswith(name) for m in re.findall(rf"^   {way} .* in {n}% {lim} after short pauses and in {n}% {lim} after long ones, step {n} {lim}", part, re.M))
    known = "Off Hawaii, by {}, likely calls, the pairs of the check"; R = [("Dominica", "labels given by people", "Dominica, by the labels, whole tags"), ("Recorders of the Pacific", "by voice: the test", "Recorders of the Pacific, by voice"), ("Gulf of Mexico", "by voice, sound we knew", "Gulf of Mexico, by voice"), ("Off Hawaii", "by direction, 8 encounters", "Off Hawaii, by direction, likely calls, all pairs"), ("By direction", "the callers are known", known.format("direction")), ("By voice", "19 points more, 15 were allowed", known.format("voice"))]
    fig, ax = plt.subplots(figsize=(10.4, 6.1)); fig.subplots_adjust(.25, .1, .73, .83); ax.set_xlim(0, 112); at = (0, 1, 2, 3, 5, 6); ax.set_ylim(6.6, -.75); ax.set_xticks(range(0, 101, 25)); ax.set_xticklabels([f"{v}%" for v in range(0, 101, 25)]); ax.set_yticks([]); ax.grid(axis="x", color=GRID, lw=.8); plain(ax); told = lambda s, s0, s1: (f"{s:+.0f}", " to ".join("0" if v == 0 else f"{v:+.0f}" for v in (s0, s1)))
    for y, (where, how, name) in zip(at, R):
        check = y > 4; a, a0, a1, b, b0, b1, *s = of(name, "pairs" if check else "test"); bold = "bold" if "test" in how else "normal"; ax.plot((a, b), (y, y), color=BASE, lw=5, solid_capstyle="butt", zorder=2); [ax.plot((max(0, u), min(112, v)), (y + d, y + d), color=c, lw=1.3, alpha=.75, zorder=3) for u, v, d, c in ((a0, a1, .2, ORANGE), (b0, b1, .3, BLUE))]; ax.scatter((a, b), (y, y), s=95, color=(ORANGE, BLUE), zorder=4, edgecolor="white", lw=1.5)
        ax.text(-3, y - .13, where, ha="right", va="center", fontsize=11, color=INK, fontweight=bold); ax.text(-3, y + .2, how, ha="right", va="center", fontsize=9.3, color=SOFT)
        for x, v, first in ((115, of(name, "pairs")[6:] if check else s, True), (139, None if check else of(name, "pairs")[6:], False)):
            if v: big, small = told(*v); ax.text(x, y - .13, big, va="center", fontsize=12, color=INK if first else SOFT, fontweight="bold" if first else "normal"); ax.text(x, y + .2, small, va="center", fontsize=9.3, color=SOFT)
    a, b = of(R[0][2], "test")[:4:3]; ax.text(a, -.38, "short pause", ha="center", color=INK, fontsize=9.8); ax.text(b, -.38, "long pause", ha="center", color=INK, fontsize=9.8); ax.text(115, -.62, "step, points", color=SOFT, fontsize=9.3); ax.text(139, -.62, "every pair\nthe same", color=SOFT, fontsize=9.3, va="center"); ax.set_xlabel("how often the same whale calls next", fontsize=10.5)
    ax.plot((-48, 160), (3.75, 3.75), color=GRID, lw=1.2, clip_on=False); ax.text(-48, 4.2, "The check: 286 pairs off Hawaii counted both ways, every pair the same", fontsize=11, color=INK, va="center", bbox=dict(facecolor="white", edgecolor="none", pad=2))
    fig.text(.02, .945, "The rule shows off Dominica, not at the recorders. Off Hawaii it is open", fontsize=14, fontweight="bold", color=INK); fig.text(.02, .895, "Dominica's rule: orange (after .6 to 2.5 s) far to the left of blue (after 2.5 to 10 s). Thin lines: 95% limits", fontsize=10.2, color=SOFT); save(fig, "steps.png")


if __name__ == "__main__":
    a = sys.argv[1:]; words = nx.tables(a[3]); C = nx.Calls(a[0], a[1], None, nx.no_vote(words)); A = nx.Alone(a[2], nx.voters(words)); r = nx.step(C, A); next_calls(C, A, r); encounters(r, a[4] if a[4:] else None); print(*evening(C)); steps()
