#!/usr/bin/env python3
"""Every whale that was read twice, once with its echo left in and once with it taken out, with a reason for each that does not lie on the line.

    python3 draw_lengths.py whales.csv OUT.png "title" [every_whale.csv]
"""
import collections, csv, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

SAME, NEAR, CLEAR, FEW = .15, .35, 1., 3          # ms: two readings agree; ms: a reading lies on the copy off the ground; the best peak stands less than this above the next one; minutes of the shorter part
INK, SOFT = "#0b0b0b", "#6b6a63"
GROUPS = [("agree", "the two readings agree", "#2a78d6"), ("echo", "one reading lies on the echo off the ground", "#e34948"), ("double", "one reading is double the other, or half as much again", "#1baf7a"), ("flat", "no clear winner: two peaks about as high", "#eda100"), ("few", "one part has 3 minutes or fewer", "#4a3aa7"), ("open", "not explained", "#0b0b0b")]


def reason(r, way):
    """Group of a whale under one way of reading: raw (echo left in) or right (taken out, the ground known)."""
    (a, ha, na), (b, hb, nb) = ([float(v) for v in r[way + e].split()] for e in "12"); e = [float(r["echo" + k]) if r["echo" + k] else np.nan for k in "12"]
    if abs(a - b) <= SAME: return "agree"
    if abs(a - e[0]) <= NEAR or abs(b - e[1]) <= NEAR: return "echo"
    lo, hi = sorted((a, b))
    if min(abs(hi - 2 * lo), abs(hi - 1.5 * lo)) <= 2 * SAME: return "double"
    if min(ha - na, hb - nb) < CLEAR: return "flat"
    return "few" if int(r["minutes"]) < 2 * FEW + 3 else "open"


def main(path, out, title, table=None):
    R = list(csv.DictReader(open(path))); S = {w: [reason(r, w) for r in R] for w in ("raw", "right")}; n = len(R)
    if table:
        with open(table, "w", newline="") as f:
            W = csv.writer(f, lineterminator="\n"); W.writerow("deployment file whale first_minute last_minute minutes first_ms_echo_in second_ms_echo_in group_echo_in first_ms_echo_out second_ms_echo_out group_echo_out copy_first_ms copy_second_ms".split()); W.writerows([*(r[k] for k in "deployment file whale first last minutes".split()), *(r["raw" + e].split()[0] for e in "12"), a, *(r["right" + e].split()[0] for e in "12"), b, r["echo1"], r["echo2"]] for r, a, b in zip(R, S["raw"], S["right"]))
    fig, ax = plt.subplots(1, 2, figsize=(13, 8.4), dpi=110, sharey=True)
    for a, w, head in ((ax[0], "raw", "Echo left in"), (ax[1], "right", "Echo taken out, the ground known")):
        x, y = np.array([[float(r[w + e].split()[0]) for e in "12"] for r in R]).T; s = np.array(S[w]); a.fill_between([1.5, 8.6], [1.35, 8.45], [1.65, 8.75], color="#dbe8f8", lw=0, zorder=0)
        for g, name, c in GROUPS[::-1]: k = s == g; a.scatter(x[k], y[k], s=30, color=c, edgecolor="white", lw=.6, zorder=3 if g == "agree" else 4)
        a.set_xlim(1.5, 8.6); a.set_ylim(1.5, 8.6); a.set_aspect("equal"); a.set_title(f"{head}: {100 * np.mean(s == 'agree'):.0f} of 100 whales agree", loc="left", fontsize=12, fontweight="bold", color=INK); a.set_xlabel("ms, read from the first minutes of the whale", color=SOFT); a.grid(color="#ececea", lw=.8); a.set_axisbelow(True); a.tick_params(colors=SOFT, labelsize=9)
        for k in ("top", "right", "left", "bottom"): a.spines[k].set_visible(False)
    ax[0].set_ylabel("ms, read from its last minutes", color=SOFT); C = {w: collections.Counter(S[w]) for w in S}
    fig.subplots_adjust(left=.06, right=.985, top=.865, bottom=.235, wspace=.05); fig.text(.012, .962, title, fontsize=14, fontweight="bold", color=INK, va="center"); fig.text(.012, .925, "Each dot is one whale, read twice. On the blue line both readings give the same length. Whales do not grow within the hour, so every dot off the line is a wrong reading.", fontsize=10.2, color=INK, va="center")
    fig.text(.60, .150, "echo left in", fontsize=9.5, color=SOFT, ha="right"); fig.text(.70, .150, "taken out", fontsize=9.5, color=SOFT, ha="right")
    for i, (g, name, c) in enumerate(GROUPS): y = .127 - .0215 * i; fig.text(.075, y, "●", fontsize=11, color=c, va="center"); fig.text(.092, y, name, fontsize=10, color=INK, va="center"); fig.text(.60, y, C["raw"][g], fontsize=10, color=INK, ha="right", va="center"); fig.text(.70, y, C["right"][g], fontsize=10, color=INK, ha="right", va="center")
    fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(128).save(out)
    print(n, "whales read twice\necho left in:", dict(C["raw"]), "\necho taken out:", dict(C["right"])); t = collections.Counter(("agree" if a == "agree" else "not", "agree" if b == "agree" else "not") for a, b in zip(S["raw"], S["right"])); print("agree both ways", t["agree", "agree"], "| only with the echo taken out", t["not", "agree"], "| only with it left in", t["agree", "not"], "| neither", t["not", "not"])


if __name__ == "__main__": main(*sys.argv[1:])
