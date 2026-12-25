#!/usr/bin/env python3
"""The two pictures of the page.

    python3 figure.py cases every-case.csv clock-every-case.csv OUT.png      every case of the test, one dot each
    python3 figure.py example every-case.csv near.csv OUT.png                what is compared, in the case whose score is the middle one
"""
import csv, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import whose as W

INK, SOFT, BLUE, ORANGE, GREEN, GRID, BAND = "#0b0b0b", "#6b6a63", "#2a78d6", "#eb6834", "#1baf7a", "#ececea", "#f1f0ec"
MONTH, LOW, HIGH = dict(zip(("07", "09", "10"), ("July", "Sept", "Oct"))), -3.6, 9.8


def name(e): p = e.split("-"); return f"{int(p[2])} {MONTH[p[1]]}" + (", second" if e == "2017-09-18-292" else "")


def save(fig, out, colours): fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(colours).save(out)


def dots(a, R, colour, title, words):
    """One row for each encounter, the biggest on top. Up and down inside a row means nothing."""
    E = sorted({r["encounter"] for r in R}, key=lambda e: (-sum(r["encounter"] == e for r in R), e)); lot = np.random.default_rng(3); top = 0.
    for e in E:
        Q = [r for r in R if r["encounter"] == e]; high = max(.62, min(2.4, len(Q) / 26)); y = top + high / 2; good = sum(float(r["score"]) > 0 for r in Q)
        for r in Q: a.plot(float(r["score"]), y + lot.uniform(-.4, .4) * high, "o", ms=5.4, color=colour(r), mec="white", mew=.6, zorder=3, clip_on=False)
        a.text(LOW - .15, y, name(e), ha="right", va="center", fontsize=10, color=INK); a.text(HIGH + .25, y, f"{good} of {len(Q)}", ha="left", va="center", fontsize=10, color=INK); top += high + .26
        if e != E[-1]: a.axhline(top - .13, color=GRID, lw=1, zorder=1)
    a.axvspan(-.5, .5, color=BAND, lw=0, zorder=0); a.axvline(0, color=INK, lw=1.2, zorder=2); a.set_xlim(LOW, HIGH); a.set_ylim(top - .1, -.1); a.set_yticks([]); a.set_xticks(range(-2, 9, 2)); a.tick_params(colors=SOFT, labelsize=9.5, length=0); [s.set_visible(False) for s in a.spines.values()]
    t = a.get_xaxis_transform(); a.text(LOW, 1.17, title, transform=t, fontsize=13, fontweight="bold", color=INK, va="bottom"); a.text(LOW, 1.15, words, transform=t, fontsize=10.2, color=INK, va="top", linespacing=1.45); a.set_xlabel("score: how much more the call sounds like the earlier one of its own whale", fontsize=10, color=SOFT, labelpad=6)
    for x, s in ((-2.2, "wrong whale"), (3.5, "right whale")): a.text(x, 1.015, s, transform=t, ha="center", va="bottom", fontsize=9.8, color=SOFT)
    a.text(0, 1.015, "nearly\neven", transform=t, ha="center", va="bottom", fontsize=8.6, color=SOFT, linespacing=.95)


def cases(first, second, out):
    A, B = ([r for r in csv.DictReader(open(f)) if r["score"]] for f in (first, second)); right = lambda R: sum(float(r["score"]) > 0 for r in R); fig = plt.figure(figsize=(14.4, 10), dpi=110); l, r = fig.add_axes([.085, .105, .335, .68]), fig.add_axes([.585, .105, .335, .68])
    dots(l, A, lambda q: ORANGE if q["turn"] == "1" else BLUE, f"The first count (rule 2): right in {right(A)} of {len(A)}", "Each dot is a call. Its own whale had called before, and another whale, too.\nWhich of the two earlier calls does it sound like?"); dots(r, B, lambda q: ORANGE if q["turn_of_first_count"] == "1" else GREEN, f"The hard cases (rule 4): right in {right(B)} of {len(B)}", "The same question, but with an older call of its own whale: the other whale's\nis always the later one. Going by the last sound heard is always wrong here.")
    for x, c, words in ((.085, BLUE, f"its own whale had called last ({sum(q['turn'] == '0' for q in A)})"), (.275, ORANGE, f"the other whale had called last ({sum(q['turn'] == '1' for q in A)})"), (.585, GREEN, f"new comparison ({sum(q['turn_of_first_count'] == '0' for q in B)})"), (.725, ORANGE, f"the same comparison as on the left ({sum(q['turn_of_first_count'] == '1' for q in B)})")): fig.text(x, .028, "\u25cf", color=c, fontsize=14, va="center"); fig.text(x + .013, .028, words, color=INK, fontsize=10, va="center")
    fig.text(.012, .965, "Who made this call? Every call of the test", fontsize=17, fontweight="bold", color=INK, va="center"); save(fig, out, 256); print(len(A), "and", len(B), "dots")


def example(first, near, out):
    A = sorted((r for r in csv.DictReader(open(first)) if r["score"]), key=lambda r: float(r["score"])); m = A[len(A) // 2]; V = W.sounds(near); new, own, other = (V[m["encounter"], m[k]] for k in ("call", "own_call", "other_call")); t = 1.6 + .02 * np.arange(260); f = (13 + np.arange(100)) * 50 / 256; fig = plt.figure(figsize=(12.6, 6.4), dpi=110); u = lambda v: v[0] / np.abs(v[0]).max()
    for y, s, c, words, ago in ((.52, own, BLUE, "the earlier call of its own whale", m["own_s"]), (.105, other, ORANGE, "the earlier call of the other whale", m["other_s"])):
        a, b = fig.add_axes([.02, y, .57, .27]), fig.add_axes([.645, y, .335, .27]); a.plot(t, u(new), color=INK, lw=1.5, zorder=3); a.plot(t, u(s), color=c, lw=1.8); a.set_xlim(1.6, 6.8); a.set_ylim(-1.1, 1.1); a.set_xlabel("ms after the main pulse of the click", fontsize=9.8, color=SOFT); a.text(0, 1.06, f"And {words}, {float(ago):.0f} s before: rows of pulses alike by {W.rows(new[0], s[0]):.2f}", transform=a.transAxes, fontsize=11, color=INK, fontweight="bold", va="bottom")
        b.plot(f, new[1], color=INK, lw=1.5, zorder=3); b.plot(f, s[1], color=c, lw=1.8); b.set_xlim(2.5, 21.9); b.set_xlabel("tone of the main pulse, kHz", fontsize=9.8, color=SOFT); b.text(0, 1.06, f"tones alike by {new[1] @ s[1]:.2f}", transform=b.transAxes, fontsize=11, color=INK, fontweight="bold", va="bottom")
        for q in (a, b): q.set_yticks([]); q.tick_params(colors=SOFT, labelsize=9.5, length=0); q.axhline(0, color=GRID, lw=1, zorder=0); [e.set_visible(False) for e in q.spines.values()]
    fig.text(.02, .955, "What is compared: not the clearest case, but the middle one of all 240", fontsize=14.5, fontweight="bold", color=INK, va="center"); fig.text(.02, .9, f"Black in all four: the new call ({name(m['encounter'])} 2017). Its score is {float(m['score']):+.1f}. Above 0 the sound names the right whale.", fontsize=10.4, color=INK, va="center"); save(fig, out, 128); print(m)


if __name__ == "__main__": dict(cases=cases, example=example)[sys.argv[1]](*sys.argv[2:])
