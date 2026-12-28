#!/usr/bin/env python3
"""The pictures on the page.

    python3 figure.py OUT.png [calls.csv]        top: one practice hour, the depth of several whales at once from one microphone, with their calls (fetches 340 MB)
                                                 middle, with calls.csv: how many callers go down, beside what this test would see if they dived as off Dominica
                                                 bottom: which way callers go whose echo shows them deep, in the second round, beside the tags off Dominica
    python3 figure.py leaving OUT.png around.csv    top: a practice call and a whale that leaves the surface (fetches 280 MB)
                                                 bottom: how often a whale leaves around the call and at other times
"""
import csv, sys, warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.ndimage import gaussian_filter
import whale as w
import score as c

warnings.simplefilter("ignore")
HOUR, FROM, TO, TOP = "20180916_002749", 1920., 2820., 300.         # s, s, ms
INK, GREY, HAIR, BLUE, ORANGE = "#191919", "#666666", "#e3e3e3", "#257de0", "#f47230"
BINS, COLUMN = 4, 2.                                               # steps, s
LEAVING = 1531133228.6, 300., 540.                                  # a practice call, s before and after it


def echoes(name, size):
    """Mean level after the clicks of every 2 s, by delay, less the level around it. A line is a whale."""
    ny, nx = int(TOP / 1e3 * w.FB / BINS), int((TO - FROM) / COLUMN); A, N = np.zeros((ny, nx)), np.zeros((ny, nx))
    for a in np.arange(FROM, TO, 150.):
        x, o = w.sound(name, size, a - 2, a + 152); z = w.clicks(x); t, s = z["t"] + o, z["s"]; q = np.flatnonzero((s >= 20) & (t >= a) & (t < a + 150)); g = s >= 16
        R = w._rows(z["L"], np.round((t[q] - o) * w.FB).astype(int), ny * BINS, np.round((t[g] - o) * w.FB).astype(np.int64), s[g].astype("f8"), 0., 1) - s[q][:, None]; R = R.reshape(len(q), ny, BINS); F = np.isfinite(R); V = np.where(F, R, -99).max(2); base = np.maximum(-34., -s[q])[:, None]; V = np.maximum(V, base) - base
        for i, j in enumerate(((t[q] - FROM) / COLUMN).astype(int)): k = F[i].any(1); A[k, j] += V[i, k]; N[k, j] += 1
    A, N = gaussian_filter(A, (.8, 1.)), gaussian_filter(N, (.8, 1.)); M = np.where(N > .05, A / np.maximum(N, 1e-9), np.nan); M -= np.nanmedian(M[15:], 0); return M / np.maximum(np.nanpercentile(M[25:], 99, 0), 2.)


def main(out, table=None):
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": HAIR})
    name, size = next((n, s) for n, s, _ in w.recordings("dep01_s6") if w.stamp(n) == HOUR); M = echoes(name, size); high = [4.4, 2.0, 3.0][:1 + 2 * bool(table)]; fig, ax = plt.subplots(len(high), 1, figsize=(9, sum(high)), gridspec_kw=dict(height_ratios=high), squeeze=False); a = ax[0, 0]
    ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"]); ramp.set_bad("#ffffff"); a.imshow(M, origin="upper", aspect="auto", extent=[FROM / 60, TO / 60, TOP, 0], cmap=ramp, vmin=.25, vmax=1.3, interpolation="nearest")
    for r in c.load(c.HERE / "practice-calls.csv"):
        if r["file"] == HOUR and FROM < r["start"] < TO and c.readable(r) and c.heard(r): a.plot([r["start"] / 60], [c.delay(r)], "o", mfc="white", mec=ORANGE if r["kind"] == "fast" else INK, ms=9, mew=2)
    a.set_ylim(TOP, 0); a.set_ylabel("echo delay (ms), longer = deeper"); a.set_xlabel("minutes from 00:27 UTC, 16 September 2018, recorder S6")
    a.set_title("One microphone on the bottom shows several whales and the depth of each call", loc="left", fontsize=11, fontweight="bold", color=INK, pad=22)
    for x, colour, text in ((0, ORANGE, "fast call (first five clicks in under 0.5 s)"), (.42, INK, "slower call")): a.plot([x + .01], [1.04], "o", mfc="white", mec=colour, ms=8, mew=2, transform=a.transAxes, clip_on=False); a.text(x + .028, 1.04, text, transform=a.transAxes, va="center", color=GREY, fontsize=9)
    for k in a.spines.values(): k.set_visible(False)
    if table: below(ax[1, 0], table); deep(ax[2, 0])
    fig.tight_layout(); fig.savefig(out, dpi=130, facecolor="white")


def below(a, table):
    R = c.encounters(c.load(table)); J = {r["call"]: r["eye"] for r in csv.DictReader(open(c.HERE / "looks.csv"))}; way = {r["call"]: r["way"] for r in csv.DictReader(open(c.HERE / "ways.csv"))}; V = c.votes(R, J); seen = c.notice(c.HERE / "hearing.csv")
    W = lambda r: way.get(c.key(r), "cannot tell") if c.heard(r) else "no echo"; S = np.mean([seen(r) for (e, k), r in V.items() if k == "fast"])
    for y, k, colour, text in ((1, "fast", ORANGE, "Gulf, fast calls"), (0, "slower", INK, "Gulf, slower calls")): X = [W(r) for (e, q), r in V.items() if q == k]; n = X.count("down"); bar(a, y, n, len(X), *c.limits(n, len(X)), colour, text)
    a.scatter([.91 * S], [2], s=60, facecolor="white", edgecolor=GREY, linewidth=1.8, zorder=3); a.text(-.024, 2, "fast calls, if as off Dominica", ha="right", va="center", color=INK); a.axvline(.91 * S, color=GREY, lw=1.2, ls=(0, (6, 4)), zorder=1); axis(a, 2.6, "callers seen going down, one vote of each kind per encounter, 95% limits", "No fast caller is seen on its way down in the Gulf")


def bar(a, y, k, n, lo, hi, colour, text): a.plot([lo, hi], [y, y], color=colour, lw=2, solid_capstyle="round"); a.scatter([k / n], [y], s=60, color=colour, edgecolor="white", linewidth=1.5, zorder=3, clip_on=False); a.text(-.024, y, f"{text}: {k} of {n}", ha="right", va="center", color=INK)


def axis(a, top, label, title):
    a.set_xlim(0, 1); a.set_ylim(-.6, top); a.set_yticks([]); a.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}"); a.set_xlabel(label); a.set_title(title, loc="left", fontsize=11, fontweight="bold", color=INK)
    for k in ("left", "right", "top"): a.spines[k].set_visible(False)


def deep(a):
    """Callers whose echo shows them deep and whose way is known, in the new sound of the second round (second.py), beside the counts of T-1947 on the tags off Dominica."""
    import second as q
    eye = q.words()[0]; D = [r for r in q.deep(q.calls()) if eye[c.key(r)] == "call"]; big = q.Counter(r["encounter"] for r in D).most_common(1)[0][0]
    for low, C, name in ((2, D, "Gulf, {} calls"), (0, [r for r in D if r["encounter"] != big], f"less encounter {big + 1}, {{}}")):
        N, share, _ = q.shares(C)
        for y, k, colour, x in ((low + 1, "fast", ORANGE, share[0]), (low, "slower", INK, share[1])): bar(a, y, N[k]["down"], sum(N[k].values()), x[0], x[3], colour, name.format(k))
    for y, x, colour, text in ((5, .98, ORANGE, "Dominica, fast calls: 98% of 281"), (4, .17, INK, "Dominica, slower calls: 17% of 574")): a.scatter([x], [y], s=60, facecolor="white", edgecolor=colour, linewidth=1.8, zorder=3); a.text(-.024, y, text, ha="right", va="center", color=INK)
    axis(a, 5.6, "share that goes down among callers whose echo shows them deep, 95% limits", "No difference detected between fast and slower callers, unlike off Dominica")


def leaving(out, table):
    import leaving as l
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": HAIR}); fig, (a, b) = plt.subplots(2, 1, figsize=(9, 7), gridspec_kw=dict(height_ratios=[4.2, 2.8]))
    A, N = l.table(l.span("dep01_s6", *LEAVING), LEAVING[1] + LEAVING[2]); M = gaussian_filter((A / np.maximum(N, 1)).T, (1., 1.)); ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"])
    a.imshow(M, origin="upper", aspect="auto", extent=[-LEAVING[1] / 60, LEAVING[2] / 60, l.FAR, 0], cmap=ramp, vmin=.05, vmax=np.percentile(M[25:], 99.7), interpolation="nearest"); a.set_ylim(450, 0); a.axvline(0, color=ORANGE, lw=1.6)
    a.text(.08, 440, "fast call", color=INK, va="bottom"); a.text(3.0, 78, "a whale leaves the surface and goes down", color=INK, ha="left"); a.text(2.55, 348, "others come up", color=INK, ha="left"); a.set_ylabel("echo delay (ms), longer = deeper"); a.set_xlabel("minutes from a call on 9 July 2018, recorder S6 (practice)"); a.set_title("One microphone hears whales leave the surface and come back", loc="left", fontsize=11, fontweight="bold", color=INK)
    T = list(csv.DictReader(open(table))); x = np.array(c.SHIFTS) / 60 - 1; heard = np.array([sum(r["windows"][i] == "1" for r in T) for i in range(len(x))]); hits = np.array([sum(r["windows"][i] == "1" and c.leaves(r["at"], s) for r in T) for i, s in enumerate(c.SHIFTS)])
    for i, u in enumerate(x):
        lo, hi = c.limits(int(hits[i]), int(heard[i])); colour = BLUE if c.SHIFTS[i] == 0 else "#a3a3a3"; b.plot([u, u], [lo, hi], color=colour, lw=2, solid_capstyle="round", alpha=1 if colour == BLUE else .5); b.scatter([u], [hits[i] / max(1, heard[i])], s=55, color=colour, edgecolor="white", linewidth=1.2, zorder=3)
    m = len(x) // 2; top = .28 if len(T) >= 20 else .95; b.plot([x[m]] * 2, [c.limits(int(hits[m]), int(heard[m]))[1], top - .012], color=BLUE, lw=.8); b.text(x[m], top, f"around the call: {hits[m]} of {heard[m]} encounters", ha="center", va="bottom", color=INK); b.axhline((hits.sum() - hits[m]) / max(1, heard.sum() - heard[m]), color=GREY, lw=1.2, ls=(0, (6, 4)), zorder=1)
    b.set_ylim(0, 1 if len(T) < 20 else .31); b.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}"); b.set_xlabel("minutes from the call, in windows of six minutes, 95% limits. Dashed: mean of the other windows"); b.set_title("How often a whale leaves the surface", loc="left", fontsize=11, fontweight="bold", color=INK); b.grid(axis="y", color=HAIR, lw=.8); b.set_axisbelow(True)
    for k in [*a.spines.values(), b.spines["right"], b.spines["top"], b.spines["left"]]: k.set_visible(False)
    fig.tight_layout(); fig.savefig(out, dpi=130, facecolor="white")


if __name__ == "__main__": leaving(*sys.argv[2:4]) if sys.argv[1] == "leaving" else main(*sys.argv[1:3])
