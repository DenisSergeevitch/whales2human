#!/usr/bin/env python3
"""Every sample of the first picture (heights.png), each at the same spot as there, and a reason for each.

    python3 figure_places.py steps.csv second_pulse.csv every_sample.csv places.png > places.txt          needs matplotlib
    The same with steps_mended.csv and second_pulse_mended.csv gives places_mended.txt

A sample is one whale at one step of the angle. Each belongs to exactly one group, by the first that fits:
the whale           second_pulse.py: its own second pulse is there as well (mixed)
perhaps the whale   second_pulse.py: cannot tell
no sign             fewer than two minutes stand out. Not in the first picture either
few minutes         two minutes stand out
in between          three or more stand out, but |up| is below .6: neither upside down nor the right way up
on the line, off    a sure sign. off: on the other side of zero than the line of the place, and more than .05 away from it. Beside rocky islands: upside down beyond 45 degrees
The line of a place is the equation's for a loose bottom, density 1.1 to 1.6 and speed .96 to 1 times that of the water, whichever lies nearest to its samples with a sure sign (mean distance on the scale of the picture).
"""
import csv, sys
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from equation import loose
from figure_sound import BACK, BLUE, GRID, INK, LINE, ORANGE, SOFT, squeeze
from forecast import KEPT, read

BAND, PALE, DENSITY, SPEED = "#f0e6d2", "#b3b1a7", np.arange(1.1, 1.601, .02), np.arange(.96, 1.0001, .0025)
GULF, ROCK, MIXED = ("S3", "S6", "S1", "S3 moved", "S9", "S1 moved", "S9 moved"), ("PHR B", "Saipan", "Kona"), ("Wake", "PHR A", "Kauai", "Tinian")
GROUPS = "on the line", "off the line", "the whale", "perhaps the whale", "in between", "few minutes", "no sign"
key = lambda r: (r["recording"], int(float(r["whale"])), f"{float(r['delay_ms']):.4g}")


def samples(steps, pulses):
    V, out = {key(r): r["verdict"] for r in csv.DictReader(open(pulses))}, []
    for r in read(steps):
        v = V[key(r)]; h = r["height"] / KEPT; drawn = r["turned"] == r["turned"]
        g = "the whale" if v == "mixed" else "perhaps the whale" if v == "cannot tell" else "no sign" if not drawn else "few minutes" if r["clear"] < 3 else "in between" if abs(r["up"]) < .6 else "on the line"
        out.append(dict(place=r["place"], recording=r["recording"], whale=int(r["whale"]), minute=r["minute"], angle=r["angle"], height=h, turned=r["turned"], shown=h * np.cos(np.radians(r["turned"])), signed=np.sign(r["up"]) * h, up=r["up"], minutes_that_stand_out=int(r["clear"]), group=g if drawn or g[0] != "t" and g[0] != "p" else g))
    return out


def line(Q):
    a, y = np.array([q["angle"] for q in Q]), squeeze(np.array([q["signed"] for q in Q])); E = np.array([[np.abs(y - squeeze(loose(a, r, n).real)).mean() for n in SPEED] for r in DENSITY]); i, j = np.unravel_index(np.argmin(E), E.shape); k = np.argwhere(E < 1.1 * E[i, j]); return DENSITY[i], SPEED[j], DENSITY[k[:, 0]], SPEED[k[:, 1]]


if __name__ == "__main__":
    A = samples(*sys.argv[1:3]); plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12}); f, X = plt.subplots(5, 2, figsize=(10.4, 19.6), dpi=125, sharex=True, sharey=True); f.patch.set_facecolor(BACK); MUD = {}
    print("the line of each place, from its samples with a sure sign\n\nplace      density over water    speed over water          turns over at, speed for a density of 1.25 | height over the line's (median)")
    for ax, P in zip(X.flat, [(p,) for p in GULF] + [ROCK, MIXED]):
        Q = [d for d in A if d["place"] in P]; S = [d for d in Q if d["group"] == "on the line"]
        if P[0] in GULF:
            r, n, dr, dn = line(S); turn = np.degrees(np.arcsin(min(1, np.sqrt((1 / n ** 2 - 1) / (r ** 2 - 1))))); MUD[P[0]] = r, n
        else: firm = max(MUD, key=lambda p: MUD[p][0]); r, n = MUD[firm]
        at = lambda a: loose(np.atleast_1d(float(a)), r, n).real[0]
        for d in S:
            if (d["signed"] < 0 and d["angle"] > 45) if P == ROCK else (np.sign(at(d["angle"])) != np.sign(d["signed"]) and abs(d["signed"] - at(d["angle"])) > .05): d["group"] = "off the line"
        if P[0] in GULF: same = [abs(d["signed"] / at(d["angle"])) for d in S if np.sign(at(d["angle"])) == np.sign(d["signed"])]; print(f"{P[0]:9s} {r:.2f} ({dr.min():.2f} to {dr.max():.2f})   {n:.4f} ({dn.min():.4f} to {dn.max():.4f}) {turn:12.1f} {1 / np.sqrt(1 + np.sin(np.radians(turn)) ** 2 * (1.25 ** 2 - 1)):.3f} | {np.median(same):.2f}")
        for d in Q: d["line"] = float(abs(loose(np.array([d["angle"]]), r, n)[0])) if P[0] in GULF else np.nan; d["side"] = np.sign(at(d["angle"])) == np.sign(d["shown"])
        ax.set_facecolor(BACK); [ax.spines[s].set_visible(False) for s in ax.spines]; ax.tick_params(colors=SOFT, length=0, labelbottom=P[0] in ("S9 moved", "PHR B", "Wake")); ax.axhline(0, color=LINE, lw=1.2); at_10 = [np.degrees(np.arcsin(x * .75 / 10)) for x in (2.4, 3.8)]
        if P != ROCK: ax.axvspan(*at_10, color=BAND, lw=0, zorder=0)
        a = np.arange(2, 88.1, .25); y = loose(a, r, n).real; ax.plot(a, squeeze(y), color=BLUE, lw=2.6, alpha=.85); ax.text(*((86.5, squeeze(y[-1]) - .045) if P[0] in GULF else (6.5, -.8)), "mud" if P[0] in GULF else f"the firmest mud, {firm}", color=BLUE, fontweight="bold", ha="right" if P[0] in GULF else "left", va="top" if P[0] in GULF else "center")
        for g, kw in ((("in between", "few minutes"), dict(marker="o", mfc=PALE, mec=BACK, mew=.6, ms=6.5)), (("the whale", "perhaps the whale"), dict(marker="o", mfc="none", mec=SOFT, mew=1.3, ms=7.5)), (("on the line",), dict(marker="o", mfc=INK, mec=BACK, mew=.8, ms=7.5, alpha=.82)), (("off the line",), dict(marker="D", mfc=ORANGE, mec=BACK, mew=.8, ms=8.5))):
            q = [d for d in Q if d["group"] in g and d["shown"] == d["shown"]]; ax.plot([d["angle"] for d in q], squeeze(np.array([d["shown"] for d in q])), ls="none", **kw)
        N = {g: sum(d["group"] == g and d["shown"] == d["shown"] for d in Q) for g in GROUPS}; ax.set_title({ROCK: "Pearl and Hermes B, Saipan, Kona", MIXED: "Wake, Pearl and Hermes A, Kauai, Tinian"}.get(P, f"Gulf, {P[0]}"), loc="left", fontsize=13, fontweight="bold", color=INK, pad=25)
        ax.text(0, 1.03, f"{sum(N.values())} samples: {N['on the line']} {'as rock' if P == ROCK else 'on the line'}, {N['off the line']} off, {N['the whale'] + N['perhaps the whale']} whale, {N['in between'] + N['few minutes']} no clear sign", transform=ax.transAxes, color=SOFT, fontsize=10.8)
        k = np.array([-.8, -.4, -.2, -.05, 0, .05, .2, .4, .8]); ax.set_yticks(squeeze(k)); ax.set_yticklabels([f"{abs(v):g}" for v in k]); ax.set_ylim(squeeze(-1.), squeeze(1.)); ax.set_xlim(0, 88); ax.grid(axis="y", color=GRID, lw=.7); ax.set_axisbelow(True); [ax.text(87.5, y, t, color=SOFT, ha="right", va="center", fontsize=10.5) for y, t in ((.8, "right way up"), (-.8, "upside down"))]
    print("\nevery sample and its group\n\nplace         " + "".join(f"{g:>19s}" for g in GROUPS) + "   all   in the first picture")
    for name, P in [(p, (p,)) for p in GULF + ROCK + MIXED] + [("all Gulf", GULF), ("all islands", ROCK + MIXED)]: Q = [d for d in A if d["place"] in P]; print(f"{name:14s}" + "".join(f"{sum(d['group'] == g for d in Q):19d}" for g in GROUPS) + f"{len(Q):6d}{sum(d['shown'] == d['shown'] for d in Q):8d}")
    print("\nGulf: does the result hang on the choice of samples? By the sign as it is in the first picture, however weak\n" + " " * 60 + "flat, upside down   steep, right way up   both   p by turning whole recordings over")
    rng = np.random.default_rng(1); D = [d for d in A if d["place"] in GULF and d["shown"] == d["shown"]]
    for name, g in (("all samples, none left out", GROUPS), ("without those that are or may be the whale", ("on the line", "off the line", "in between", "few minutes")), ("only a sure sign", ("on the line", "off the line")), ("only those without a clear sign", ("in between", "few minutes")), ("only those that are or may be the whale", ("the whale", "perhaps the whale"))):
        Q = [d for d in D if d["group"] in g]; F, T = [d["shown"] < 0 for d in Q if d["angle"] < 12], [d["shown"] > 0 for d in Q if d["angle"] >= 22]; k = [d for d in Q if d["angle"] < 12 or d["angle"] >= 22]; rec = np.unique([d["recording"] for d in k], return_inverse=True)[1]; s = np.bincount(rec, [1 if (d["shown"] < 0) == (d["angle"] < 12) else -1 for d in k]); p = ((rng.choice([1, -1], (100000, len(s))) @ s >= s.sum()).sum() + 1) / 100001
        print(f"{name:60s}{sum(F):6d} of {len(F):3d}{sum(T):16d} of {len(T):3d}{sum(F) + sum(T):11d} of {len(k):3d}   {p:.5f}")
    print("\nGulf: were samples left out because they speak against the line? Then most of them would lie on the other side of zero\n" + " " * 34 + "on the side of their line")
    for name, g in (("a sure sign", GROUPS[:2]), ("the whale", GROUPS[2:3]), ("perhaps the whale", GROUPS[3:4]), ("in between", GROUPS[4:5]), ("few minutes", GROUPS[5:6]), ("all left out", GROUPS[2:6]), ("all", GROUPS)): Q = [d["side"] for d in D if d["group"] in g]; print(f"{name:34s}{sum(Q):6d} of {len(Q):3d}, {np.mean(Q):.0%}")
    print("\nGulf: height over that of the line of the place, median, for all samples. The height needs no sign")
    for g in GROUPS: Q = [np.log(d["height"] / max(d["line"], .02)) for d in A if d["place"] in GULF and d["group"] == g and d["height"] > 0]; print(f"{g:20s}{len(Q):5d} samples {np.exp(np.median(Q)):6.2f}, half of them {np.exp(np.quantile(Q, .25)):.2f} to {np.exp(np.quantile(Q, .75)):.2f}")
    with open(sys.argv[3], "w", newline="") as g: o = csv.DictWriter(g, [k for k in A[0] if k != "signed"], extrasaction="ignore"); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, (float, np.floating)) else v for k, v in d.items()}) for d in A]
    for ax in X[:, 0]: ax.set_ylabel("height of the copy / click", color=SOFT)
    for ax in (X[3, 1], X[4, 0]): ax.set_xlabel("angle at which the sound meets the bottom, degrees", color=SOFT)
    X[4, 1].set_visible(False); H = [plt.Line2D([], [], ls="none", marker="o", mfc=INK, mec=BACK, ms=9), plt.Line2D([], [], ls="none", marker="D", mfc=ORANGE, mec=BACK, ms=9), plt.Line2D([], [], ls="none", marker="o", mfc="none", mec=SOFT, mew=1.4, ms=9), plt.Line2D([], [], ls="none", marker="o", mfc=PALE, mec=BACK, ms=9), plt.Rectangle((0, 0), 1, 1, fc=BAND, ec="none")]
    f.legend(H, ["sea floor, as its line says", "off the line, not explained", "is or may be the whale's own second pulse", "no clear sign: neither up nor down", "where that second pulse mostly falls"], loc="upper left", bbox_to_anchor=(.055, .999), ncol=2, frameon=False, fontsize=12, labelcolor=INK, handletextpad=.5, columnspacing=2.4); f.tight_layout(h_pad=1.8, w_pad=1.6, rect=(0, 0, 1, .952)); f.savefig(sys.argv[4], facecolor=BACK)
