#!/usr/bin/env python3
"""The picture at the top of the page: the three ways of a click, one call without its echoes, and what a listener gains.

    python3 figure.py top example.csv pacific_pairs.csv whales.csv minutes.csv.gz grounds-whales.csv OUT.png
    python3 figure.py whale CURVES.npz "deployment file whale" minutes.csv.gz whales.csv one_whale.csv      one whale minute by minute as a table (CURVES: what lengths.py keeps of a recording)
    python3 figure.py draw_whale one_whale.csv OUT.png
    python3 figure.py water every_distance.csv OUT.png      every whale with a depth, in the water
"""
import csv, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import judge, who

INK, SOFT, BLUE, ORANGE, GREEN, GREY = "#0b0b0b", "#6b6a63", "#2a78d6", "#eb6834", "#1baf7a", "#c9c8c2"


def sketch(a):
    x = np.linspace(0, 10, 400); a.fill_between(x, 6.6 + .07 * np.sin(5 * x) + .04 * np.sin(11 * x + 1), 0, color="#eef4fb", lw=0); a.plot(x, 6.6 + .07 * np.sin(5 * x) + .04 * np.sin(11 * x + 1), color=BLUE, lw=1.2); a.fill_between(x, 0, .55, color="#e6dcc8", lw=0)
    w, m = (1.6, 3.6), (8.6, 1.45); up = w[0] + (m[0] - w[0]) * (6.6 - w[1]) / ((6.6 - w[1]) + (6.6 - m[1])), 6.6; dn = w[0] + (m[0] - w[0]) * (w[1] - .55) / ((w[1] - .55) + (m[1] - .55)), .55
    for p, c, s in (((w, m), INK, "-"), ((w, up, m), BLUE, "-"), ((w, dn, m), ORANGE, "-")): a.plot(*zip(*p), color=c, lw=2, ls=s)
    a.add_patch(matplotlib.patches.Ellipse((w[0] - .55, w[1]), 1.7, .5, angle=-12, color="#3c4a57")); a.plot([m[0], m[0]], [.55, m[1]], color=SOFT, lw=1); a.plot(*m, "o", color=INK, ms=7)
    a.text(8.75, 1.62, "microphone,\n10 m above\nthe ground", fontsize=9.5, color=INK, va="bottom"); a.text(.35, 4.0, "whale", fontsize=10, color=INK); a.text(6.55, 5.15, "off the surface:\nthe later, the deeper\nand nearer the whale", fontsize=10, color=BLUE, va="center"); a.text(5.1, 2.62, "straight", fontsize=10, color=INK); a.text(1.5, 1.05, "off the ground:\nat most 13 ms later", fontsize=10, color="#b8481c", va="center"); a.set_xlim(0, 10.4); a.set_ylim(0, 7); a.axis("off")


def one_call(a, path):
    """What the microphone hears, and the same without the echoes."""
    head, *rows = open(path).read().splitlines(); x = np.array([r.split(",") for r in rows[1:]], float); n = len(x) // 3; t = x[:3 * n:3, 0] + .5; q = lambda v: np.clip(v[:3 * n].reshape(n, 3).max(1) - 8, 0, 40); before, after = q(x[:, 1]), q(x[:, 2]); lag = float(head.split("the echo ")[1].split(" ms")[0])
    a.fill_between(t, 48, 48 + before, color=INK, lw=0, step="mid"); a.fill_between(t, 0, after, color=BLUE, lw=0, step="mid"); a.fill_between(t, 48, 48 + np.where(before - after > 3, before, 0), color=ORANGE, lw=0, step="mid")
    for y, words in ((48 + 34, "as the microphone hears it: every click twice"), (34, "the same sound, the echoes taken out")): a.text(-60, y, words, fontsize=11, color=INK, va="center")
    a.set_xlim(-60, 900); a.set_ylim(0, 88); a.set_yticks([]); a.set_xlabel(f"ms after the first click. The echo comes {lag:.1f} ms behind each click", color=SOFT, fontsize=9.5); a.tick_params(colors=SOFT, labelsize=9); a.plot([-60, 900], [48, 48], color=GREY, lw=.8)
    for s in a.spines.values(): s.set_visible(False)


def keep_whale(path, name, minutes, whales, out):
    d, f, w = name.split(); z = np.load(path); C, x = z["c" + w], z["x"]; pick = lambda p: [r for r in csv.DictReader(judge.text(p)) if (r["deployment"], r["file"], r["whale"]) == (d, f, w)]; Q, V = pick(minutes), pick(whales); assert len(Q) == len(C)
    with open(out, "w") as g: g.write(f"# {name}, likeness of the sound after a click to the click itself, in units of its scatter; own pulse {V[0]['right1'].split()[0]} ms\nminute,ground_ms," + ",".join(f"{v:.2f}" for v in x) + "\n" + "".join(f"{float(q['minute']):.1f},{q['way_right']}," + ",".join(f"{v:.1f}" for v in c) + "\n" for q, c in zip(Q, C)))


def draw_whale(path, out):
    head, names, *rows = open(path).read().splitlines(); own = float(head.split("own pulse ")[1].split(" ms")[0]); x = np.array(names.split(",")[2:], float); T = np.array([r.split(",") for r in rows], float); C, g, t = T[:, 2:], T[:, 1], np.arange(len(T)); h = 1.9 + .2 * len(T); fig = plt.figure(figsize=(11, h), dpi=110); a = fig.add_axes([.07, .62 / h, .91, .2 * len(T) / h])
    a.imshow(np.clip(C, 0, 8), aspect="auto", extent=[x[0], x[-1], len(C) - .5, -.5], cmap="Blues", vmin=0, vmax=9, interpolation="nearest"); [a.plot(g + s * .28, t, color=ORANGE, lw=1.6) for s in (-1, 1)]; near = abs(own - g[0]) < 1.6; left = own < g[0]
    for p, words, c, first in ((own, "the whale's own pulse\nstays", INK, left), (g[0], "the copy off the ground\nmoves as the whale swims", "#b8481c", not left)): a.text(p + (0 if not near else -.1 if first else .1), -.75, words, ha="center" if not near else "right" if first else "left", va="bottom", fontsize=10, color=c)
    a.set_xlabel("ms after the click", color=SOFT, fontsize=9.5); a.set_ylabel("minute", color=SOFT, fontsize=9.5); a.set_yticks(t[::4], [f"{v:.0f}" for v in T[::4, 0]]); a.tick_params(colors=SOFT, labelsize=9); [s.set_visible(False) for s in a.spines.values()]
    fig.text(.012, 1 - .3 / h, "One whale, minute by minute: what follows its click", fontsize=14, fontweight="bold", color=INK, va="center"); fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(128).save(out)


def calls(a, path):
    P = list(csv.DictReader(open(path))); O = [p for p in P if p["kind"] != "row"]; twice = [p for p in O if p["kind"] == "copy"]; echo = sum(abs(float(p["lag_ms"])) >= 1 for p in twice); n = [echo, len(twice) - echo, len(O) - len(twice)]; left = 0
    for k, c, s in zip(n, (ORANGE, "#f6b48f", GREY), ("a call and its echo", "listed twice", "two whales, or open")): a.barh(0, k - .15, left=left, color=c, height=.5); a.text(left + k / 2, 0, k, ha="center", va="center", fontsize=12, color=INK, fontweight="bold"); a.text(left + k / 2, -.38 if k > 2 else .42, s, ha="center", va="top" if k > 2 else "bottom", fontsize=9.5, color=INK); left += k
    a.axvline(len(O) / 3, color=INK, lw=1, ls=":", ymin=.32, ymax=.68); a.text(len(O) / 3, .62, "a third, the line of the plan", fontsize=8.8, color=SOFT, ha="center", va="bottom"); a.set_xlim(0, len(O)); a.set_ylim(-.95, 1.1); a.axis("off"); return len(O)


def lengths(a, planned, mended):
    """Thick: as planned. Thin: the same with the call finder and the grounds mended."""
    n = []
    for rows, up, thick, face in ((planned, .16, 5, INK), (mended, -.16, 2, "white")):
        day, A, _ = judge.twice(rows); n.append(len(day)); B = [("echo left in", A["raw"], GREY), ("echo of another whale taken out", A["sham"], GREY), ("taken out, plain mud everywhere", A["mud"], "#f6b48f"), ("taken out, sand or rock", (A["sand"] + A["rock"]) / 2, "#f6b48f"), ("taken out, right ground", A["right"], ORANGE)]
        for i, (words, v, c) in enumerate(B):
            m, lo, hi, _ = judge.draws(day, v); y = up - i; a.plot([100 * lo, 100 * hi], [y, y], color=c, lw=thick, solid_capstyle="round", zorder=2); a.plot(100 * m, y, "o", color=INK, mfc=face, ms=5.5, zorder=3); a.text(1.02, y, f"{100 * m:.0f}", transform=a.get_yaxis_transform(), ha="left", va="center", fontsize=9.5, color=INK)
            if up > 0: a.text(-.02, -i, words, transform=a.get_yaxis_transform(), ha="right", va="center", fontsize=9.5, color=INK)
    a.set_ylim(-4.6, .7); a.set_yticks([]); a.set_xlabel("of 100 whales, two readings agree", fontsize=9.5, color=SOFT); a.tick_params(colors=SOFT, labelsize=9); a.set_axisbelow(True); a.grid(axis="x", color="#ececea", lw=.8)
    for s in a.spines.values(): s.set_visible(False)
    return n


def far(a, minutes):
    X = judge.tones(minutes, 4, 2); d, y = np.array([x[1] for x in X]), np.array([x[2] for x in X]); o = np.argsort(d); a.scatter(d, y, s=15, color=BLUE, edgecolor="white", lw=.4); a.plot(d[o], judge.middle(y, d)[o], color=INK, lw=1.4)
    a.set_xscale("log"); t = [.2, .5, 1, 2, 5, 10]; a.set_xticks(t, [f"{v:g}" for v in t]); a.minorticks_off(); a.set_xlabel("km away, from the surface echo", fontsize=9.5, color=SOFT); a.set_ylabel("high tones left, dB", fontsize=9.5, color=SOFT); a.tick_params(colors=SOFT, labelsize=9); a.grid(color="#ececea", lw=.8); a.set_axisbelow(True)
    for e in a.spines.values(): e.set_visible(False)
    return len(d)


def water(path, out):
    """Every whale that both echoes give a place, with a ring where its tones speak against that place (from draw_distance.py)."""
    R = [r for r in csv.DictReader(open(path)) if r["depth_both"]]; d, z, y, off = (np.array([float(r[k]) for r in R]) for k in ("km_both", "depth_both", "tones_db", "off_line_both_db")); o = np.argsort(-y); fig, a = plt.subplots(figsize=(12, 7.4), dpi=110); fig.subplots_adjust(left=.07, right=.99, top=.845, bottom=.17)
    s = a.scatter(d[o], z[o], c=np.clip(y[o], -24, -4), cmap=matplotlib.colors.LinearSegmentedColormap.from_list("one", ["#b7d3f6", "#3987e5", "#0d366b"]), s=34, edgecolor="white", lw=.5, zorder=3); N = []
    for k, c, words in ((off < -6, ORANGE, "tones of a whale much farther away"), (off > 6, "#e34948", "tones of a whale much nearer")): a.scatter(d[k], z[k], s=95, facecolor="none", edgecolor=c, lw=1.8, zorder=4); N.append((int(k.sum()), c, words))
    a.set_xscale("log"); t = [.1, .2, .5, 1, 2, 5, 10]; a.set_xticks(t, [f"{v:g}" for v in t]); a.minorticks_off(); a.invert_yaxis(); a.set_xlabel("km from the microphone, from both echoes", color=SOFT); a.set_ylabel("m deep, from both echoes", color=SOFT); a.tick_params(colors=SOFT); a.grid(color="#ececea", lw=.8); a.set_axisbelow(True); [e.set_visible(False) for e in a.spines.values()]
    b = fig.colorbar(s, ax=a, pad=.015, shrink=.85); b.outline.set_visible(False); b.set_label("high tones left, dB", color=SOFT); b.ax.tick_params(colors=SOFT, labelsize=9); fig.text(.012, .962, f"The test: how deep is the whale? All {len(R)} whales with both echoes", fontsize=14, fontweight="bold", color=INK, va="center"); fig.text(.012, .912, "Each dot is one whale. A dark one has kept its high tones, a pale one has lost them on a long way. A ring: the tones do not fit the place by more than 6 dB.", fontsize=10.2, color=INK, va="center")
    for i, (n, c, words) in enumerate(N): fig.text(.075 + .33 * i, .045, "\u25cb", fontsize=15, color=c, va="center", fontweight="bold"); fig.text(.093 + .33 * i, .045, f"{n} whales: {words}", fontsize=10, color=INK, va="center")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(256).save(out); print(len(R), "whales", [(n, w) for n, _, w in N])


def top(example, pairs, whales, minutes, mended, out):
    M, V, W = (list(csv.DictReader(judge.text(f))) for f in (minutes, whales, mended)); fig = plt.figure(figsize=(14, 9.6), dpi=110); sketch(fig.add_axes([.02, .50, .47, .42])); one_call(fig.add_axes([.54, .545, .44, .385]), example)
    n = calls(fig.add_axes([.02, .06, .27, .31]), pairs); both = lengths(fig.add_axes([.485, .10, .16, .255]), V, W); k = far(fig.add_axes([.725, .10, .26, .27]), M)
    for x, y, words in ((.02, .965, "Every click arrives three times"), (.54, .965, "One call, before and after"), (.02, .40, f"Who is calling? {n} pairs of overlapping calls"), (.32, .40, "How long is the whale?"), (.72, .40, f"How far away is it? {k} whales")): fig.text(x, y, words, fontsize=13, fontweight="bold", color=INK)
    fig.text(.32, .378, "Thick: as planned, {} whales. Thin: finder and grounds mended, {}".format(*both), fontsize=9.5, color=SOFT)
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(256).save(out)


if __name__ == "__main__": dict(top=top, whale=keep_whale, draw_whale=draw_whale, water=water)[sys.argv[1]](*sys.argv[2:])
