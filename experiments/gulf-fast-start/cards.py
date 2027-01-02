#!/usr/bin/env python3
"""Pictures for a blind look at the calls that vote, before the count. Two for each call, in two random orders:

call   level against time around the group of clicks. It does not show the place, the date or anything about an echo.
echo   level after every click of the call against delay, one row for each click, and mirrored to the left the same
       before the click, where no echo can be. Orange: left out next to other clicks. Red: clicks that are not the
       caller's own, so a red line through the rows is an echo as loud as a click. It does not show the gaps, so not the kind of call either.

The key stays in a separate file. The first round shows the cleanest call of each encounter and kind, the next rounds
the next cleanest where the look found no call yet.

    python3 cards.py calls.csv KEEP OUT_DIRECTORY [looks.csv]        KEEP: the folder that scan.py filled
    python3 cards.py join OUT_DIRECTORY words.txt looks.csv          writes the words of a round into looks.csv
"""
import csv, os, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import whale as w
from score import load, encounters, ballots, key, DEPTH

CALLS, ECHOES = 24, 20               # cards on a sheet


def stretch(r, keep):
    y = np.load(pathlib.Path(keep) / r["deployment"] / f"{r['file']}_{int(r['start'] // 240):02d}.npz"); T = r["start"] - float(y["t0"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; return {k: y[k] for k in y.files}, T


def call(ax, r, keep, number):
    """Blue marks: the clicks of the group. Dots: other clicks, red of the same shape, orange perhaps, grey not."""
    z, T = stretch(r, keep); t, s = z["t"], z["s"]; a = T[0]; i = int((a - .9) * w.FB); q = z["L"][max(0, i):int((a + 2.1) * w.FB)] / 4.; ax.fill_between(np.arange(len(q)) / w.FB + (max(0, i) / w.FB - a), 0, q, lw=0, step="mid", color="#7f93b5")
    k = np.flatnonzero((t > a - .9) & (t < a + 2.1)); W = z["w"][k].astype("f4"); P = w._pulses(W); me = [int(np.abs(t[k] - u).argmin()) for u in T]; o = [j for j in range(len(k)) if j not in me]; like = np.array([np.median([w.like(W, P, m, j)[0] for m in me[:5]]) for j in o])
    if o: ax.scatter(t[k[o]] - a, s[k[o]], c=np.where(like >= .6, "#d62728", np.where(like >= .45, "#ff9f40", "#555555")), s=np.where(like >= .45, 10, 4), lw=0, zorder=3)
    ax.plot(T - a, np.full(len(T), r["level"] + 5), "v", c="#1f4fd8", ms=4, zorder=4); ax.set_xlim(-.9, 2.1); ax.set_ylim(6, max(40, r["level"] + 10)); ax.set_title(f"call {number}", fontsize=8, loc="left", pad=1); ax.tick_params(labelsize=5, length=1); ax.grid(alpha=.25, lw=.4)


def echo(ax, r, keep, number):
    z, T = stretch(r, keep); s = r["level"]; last = min(.6, 1.3 * w.window(DEPTH[r["deployment"]] - 10) / 1e3); n = int(last * w.FB); at = np.array([max(0, i - 3) + int(np.argmax(z["L"][max(0, i - 3):i + 4])) for i in np.round(T * w.FB).astype(int)]); k = (z["t"] > T[0] - 1) & (z["t"] < T[-1] + 1) & (z["s"] >= s - 9)
    R = [w._rows(z["L"], at, n, np.round(z["t"][k] * w.FB).astype(np.int64), z["s"][k].astype("f8"), float(s), g) for g in (-1, 1)]; G = np.concatenate([R[0][:, ::-1], np.full((len(T), 6), np.nan), R[1]], 1); x = last * 1e3
    ax[0].imshow(np.repeat(G, 6, 0), aspect="auto", extent=[-x, x, len(T), 0], cmap="Greys", vmin=-32, vmax=-10, interpolation="nearest"); ax[0].set_facecolor("#ffe9c9"); own = [int(np.abs(z["t"] - u).argmin()) for u in T]
    for j in np.setdiff1d(np.flatnonzero(k), own):
        for q, u in enumerate(T):
            if abs(z["t"][j] - u) < last: ax[0].plot([1e3 * (z["t"][j] - u)] * 2, [q + .08, q + .92], color="#c02020", lw=1)
    ax[0].set_xlim(-x, x); ax[0].set_ylim(len(T), 0); ax[0].set_yticks([]); ax[0].set_xticks([]); ax[0].set_title(f"echo {number}", fontsize=8, loc="left", pad=1)
    for g, q in ((-1, w.stack(z, T, s, True)), (1, w.stack(z, T, s))): ax[1].plot(g * (np.arange(n) + w.WIDE / 2) / w.FB * 1e3, q[:n], lw=.7, c="#191919" if g > 0 else "#999999")
    for g in (-1, 1): ax[1].axvspan(*sorted((g * w.FIRST, g * w.window(DEPTH[r["deployment"]] - 10))), color="#dfe9fb", lw=0)
    ax[1].set_xlim(-x, x); ax[1].set_ylim(-40, -5); ax[1].tick_params(labelsize=5, length=1); ax[1].grid(alpha=.3, lw=.4)


def due(R, eye):
    """The next call to look at in every encounter and kind, among all calls and once more among those that the first look heard itself."""
    D = {}
    for Q in (R, [r for r in R if r["looked"]]):
        for C in ballots(Q).values():
            for r in C:
                if key(r) not in eye: D[key(r)] = r
                if eye.get(key(r), "call") == "call": break
    return list(D.values())


def join(out, words, looks):
    """words.txt: lines like "call 17 call", "call 18 not", "echo 5 echo", "echo 6 none", "echo 7 cannot tell"."""
    W = {tuple(l.split(None, 2)[:2]): l.split(None, 2)[2].strip() for l in open(words) if l.strip()}; old = pathlib.Path(looks).exists()
    with open(looks, "a", newline="") as f:
        w_ = csv.writer(f, lineterminator="\n")
        if not old: w_.writerow(["call", "eye", "echo"])
        for r in csv.DictReader(open(os.path.join(out, "key.csv"))): w_.writerow([r["call"], W["call", r["call_card"]], W["echo", r["echo_card"]]])


def main(table, keep, out, looks=None):
    eye = {r["call"]: r["eye"] for r in csv.DictReader(open(looks))} if looks and pathlib.Path(looks).exists() else {}; B = list(due(encounters(load(table)), eye)); os.makedirs(out, exist_ok=True); g = np.random.default_rng(len(B)); order = {q: g.permutation(len(B)) for q in ("call", "echo")}; number = {q: {int(i): k + 1 for k, i in enumerate(o)} for q, o in order.items()}
    for a in range(0, len(B), CALLS):
        fig, ax = plt.subplots(CALLS // 3, 3, figsize=(21, 13), dpi=75)
        for q in ax.ravel(): q.set_visible(False)
        for k in range(a, min(a + CALLS, len(B))): q = ax[(k - a) % (CALLS // 3), (k - a) // (CALLS // 3)]; q.set_visible(True); call(q, B[order["call"][k]], keep, k + 1)
        fig.tight_layout(pad=.3); fig.savefig(os.path.join(out, f"call{a // CALLS + 1:02d}.png")); plt.close(fig)
    for a in range(0, len(B), ECHOES):
        fig, ax = plt.subplots(ECHOES // 4 * 2, 4, figsize=(21, 14), dpi=75, gridspec_kw=dict(height_ratios=[1, 1.3] * (ECHOES // 4)))
        for q in ax.ravel(): q.set_visible(False)
        for k in range(a, min(a + ECHOES, len(B))):
            i, j = (k - a) % (ECHOES // 4), (k - a) // (ECHOES // 4); q = ax[2 * i:2 * i + 2, j]
            for x in q: x.set_visible(True)
            echo(q, B[order["echo"][k]], keep, k + 1)
        fig.tight_layout(pad=.3); fig.savefig(os.path.join(out, f"echo{a // ECHOES + 1:02d}.png")); plt.close(fig)
    with open(os.path.join(out, "key.csv"), "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow(["call_card", "echo_card", "call"]); W.writerows([number["call"][i], number["echo"][i], key(r)] for i, r in enumerate(B))
    print(len(B), "calls to look at")


if __name__ == "__main__": join(*sys.argv[2:5]) if sys.argv[1] == "join" else main(*sys.argv[1:5])
