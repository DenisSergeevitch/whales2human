#!/usr/bin/env python3
"""The picture of the page: every deep caller, every hunting whale beside them, every caller of the second count, every whale that leaves the surface in the third.

    python3 figure.py GULF OUT.png        in the folder of work.py, after every_call.py. GULF is ../gulf-fast-start
"""
import csv, pathlib, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import move as m, second as q
from score import key

INK, SOFT, GRID = "#0b0b0b", "#6b6a63", "#ececea"
COLOUR = {"up": "#2a78d6", "level": "#9a988f", "down": "#eb6834"}
HERE = pathlib.Path(__file__).resolve().parent


def pack(x, wide, high, most):
    """Places for dots of one value beside each other: as many columns as keep the pile below its height, the dots of a pile centred."""
    x = np.asarray(x, float); a, b = x.copy(), np.zeros(len(x))
    for v in np.unique(np.round(x, 1)):
        i = np.flatnonzero(np.round(x, 1) == v); k = next((k for k in range(1, 9) if np.ceil(len(i) / k) * high <= 2 * most), 8); c, r = np.arange(len(i)) % k, np.arange(len(i)) // k; n = np.bincount(r)[r]; a[i] = v + (c - (n - 1) / 2) * wide; b[i] = (r - r.max() / 2) * high
    return a, b


def deep(path, name):
    """Way and speed of all whales with an echo after 100 ms or more whose way is beyond doubt."""
    return [dict(call=r["name"], way=r["way"], speed=float(r["level_speed"] if r["way"] == "level" else r["speed"])) for r in csv.DictReader(open(pathlib.Path(path) / name)) if r["turned"] == "0" and float(r["ms"]) >= m.DEEP and r["way"] in COLOUR]


def row(ax, y, D, name, said, size, most=.42, out=(), ring=()):
    D = sorted(D, key=lambda d: (d["speed"], d["call"] in out, d["call"] in ring)); box = ax.get_position(); one = (size ** .5 + 1.1) / 72; w, h = ax.figure.get_size_inches(); X, h = pack([d["speed"] for d in D], one * np.ptp(ax.get_xlim()) / (box.width * w), one * np.ptp(ax.get_ylim()) / (box.height * h), most)
    for d, a, b in zip(D, X, h + y):
        if d["call"] in out: ax.scatter(a, b, s=size, marker="x", color=COLOUR[d["way"]], lw=1.4, zorder=4)
        else: ax.scatter(a, b, s=size, color=COLOUR[d["way"]], edgecolor=INK if d["call"] in ring else "white", lw=1.4 if d["call"] in ring else .4, zorder=4 if d["call"] in ring else 3)
    ax.text(-2.78, y, name, ha="right", va="center", fontsize=10.5, color=INK, linespacing=1.35); ax.text(2.78, y, said, ha="left", va="center", fontsize=10.5, color=INK, linespacing=1.35)


def plain(ax, title, pad): ax.set_yticks([]); ax.tick_params(colors=SOFT, labelsize=9.5, length=0); ax.set_title(title, loc="left", x=-.29, fontsize=12.5, fontweight="bold", color=INK, pad=pad); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]


def dress(ax, title, low, high):
    plain(ax, title, 26); ax.set_xlim(-2.7, 2.7); ax.set_ylim(low, high); ax.set_xticks([-2, -1, 0, 1, 2], ["2 ms sooner", "1", "0", "1", "2 ms later"]); ax.axvspan(-.25, .25, color="#f4f3f0", lw=0, zorder=0); ax.grid(axis="x", color=GRID, lw=.8)
    for a, t, w in ((-1.5, "comes up", "up"), (0, "level", "level"), (1.5, "goes down", "down")): ax.text(a, high, t, ha="center", va="bottom", fontsize=10.5, color=COLOUR[w] if w != "level" else SOFT, fontweight="bold")


def share(D): k = sum(d["way"] in m.MOVES for d in D); return f"{k} of {len(D)} on the move ({k / len(D):.0%})"


def dark(path, name): return sum(r["turned"] == "0" and float(r["ms"]) >= m.DEEP and r["way"] not in COLOUR for r in csv.DictReader(open(pathlib.Path(path) / name)))


def leaving(ax):
    """Minutes from the call of every whale that leaves the surface, in the encounters whose sound around the call is whole."""
    W = {r["call"] for r in q.rows("after.csv") if r["turned"] == "" and float(r["moment"]) == 0 and r["whole"] == "1"}; T = sorted((float(r["s_after_call"]) / 60, r["call"]) for r in q.rows("departures.csv") if r["call"] in W); after = [c for t, c in T if 0 < t <= 15]; most = max(set(after), key=after.count); done = []
    ax.axvspan(0, 15, color="#eaf1fb", lw=0, zorder=0); ax.axvline(0, color=INK, lw=1.2, zorder=1)
    for t, c in T: y = next(y for y in (0, .3, -.3, .6, -.6) if all(abs(t - a) > 1.7 or y != b for a, b in done)); done.append((t, y)); now = 0 < t <= 15; ax.scatter(t, y, s=62, color=COLOUR["down" if now else "level"], edgecolor=INK if now and c == most else "white", lw=1.4 if now and c == most else .5, zorder=3)
    plain(ax, "3. Do whales leave the surface after a call?", 26); ax.set_xlim(-62, 62); ax.set_ylim(-.8, .8); ax.set_xticks([-60, -45, -30, -15, 0, 15, 30, 45, 60]); ax.set_xlabel("minutes from the call", color=SOFT, fontsize=10, labelpad=6); ax.text(0, .83, "a whale calls", ha="center", va="bottom", fontsize=10.5, color=INK, fontweight="bold")
    ax.text(-63.8, 0, f"Pacific\n{len(W)} encounters", ha="right", va="center", fontsize=10.5, color=INK, linespacing=1.35); ax.text(63.8, 0, f"{len(after)} leave in the quarter hour after\nthe call, 3.2 were forecast\n{after.count(most)} of them in one encounter (rings)\nGulf: 26, 12.6 were forecast", ha="left", va="center", fontsize=10.5, color=INK, linespacing=1.35); return f"{len(after)} of {len(T)} departures in the quarter hour"


def main(gulf, out):
    R = q.calls(); eye, _ = q.words(); no = {k for k, w in eye.items() if w == "not"}; ring = {key(r) for r in m.votes(R, eye)}
    fig, (a, b, c) = plt.subplots(3, 1, figsize=(12.6, 13.2), dpi=115, gridspec_kw=dict(height_ratios=[2.5, 1.25, .62])); fig.subplots_adjust(left=.175, right=.735, top=.9, bottom=.045, hspace=.36)
    G, g = deep(gulf, "sure-callers.csv"), deep(gulf, "sure-hunting.csv"); P, p = deep(HERE, "sure-callers.csv"), deep(HERE, "sure-hunting.csv"); good = [d for d in P if d["call"] not in no]; more = lambda path, name: f"\n{dark(path, name)} more: way not beyond doubt"; dress(a, "1. Whales at least 75 m deep: which way do they go?", -.5, 3.5); dress(b, "2. Does a fast call mark the way down?", -.55, 1.55)
    row(a, 3, G, "Gulf of Mexico\nwhales that call", share(G) + more(gulf, "sure-callers.csv"), 55); row(a, 2, g, "Gulf of Mexico\nwhales that hunt", share(g) + more(gulf, "sure-hunting.csv"), 7)
    row(a, 1, P, "Pacific\nwhales that call", share(good) + f"\nwith the {len(P) - len(good)} crosses {share(P)[:8]}" + more(HERE, "sure-callers.csv"), 55, out=no, ring=ring); row(a, 0, p, "Pacific\nwhales that hunt", share(p) + more(HERE, "sure-hunting.csv"), 7)
    v = {r["call"]: r for r in q.rows("whole-ways.csv")}; C = [r for r in m.fast_or_not(R) if eye.get(key(r)) == "call"]
    for y, kind, name in ((1, "fast", "Pacific\nfast calls"), (0, "slower", "Pacific\nslower calls")):
        D = [dict(call=key(r), way=r["way"], speed=float(v[key(r)]["speed"])) for r in C if r["kind"] == kind]; k = sum(d["way"] == "down" for d in D); row(b, y, D, name, f"{k} of {len(D)} go down ({k / len(D):.0%})\noff Dominica {'98%' if kind == 'fast' else '17%'}", 21, .4)
    b.set_xlabel("how the echo moves from second to second: later means deeper", color=SOFT, fontsize=10, labelpad=6); said = leaving(c)
    fig.text(.012, .982, "Each dot is one call or, in the rows of whales that hunt, one train of clicks. In the last picture it is one whale that leaves.", fontsize=11, color=INK, va="center"); fig.text(.012, .964, "In the first picture black rings are the calls that vote, one from each encounter, and crosses are struck out in the blind look.", fontsize=11, color=INK, va="center")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(96).save(out); print(out, share(G), share(g), share(good), share(P), share(p), said, sep="; ")


if __name__ == "__main__": main(*sys.argv[1:])
