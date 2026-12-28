#!/usr/bin/env python3
"""Does a whale leave the surface around a call? Its echo then follows a known curve, and four minutes of this curve are searched as one line (plan.md, rule 9).

    python3 leaving.py votes calls.csv looks.csv leaving.csv FOLDER    second count: every voting call, with pictures for the blind look in FOLDER
    python3 leaving.py join FOLDER words.txt leaving.csv               adds the look: lines like "7 leaves 1.5" (minutes after the call), "8 none", "9 cannot tell"
    python3 leaving.py around calls.csv looks.csv around.csv           third count: an hour before and after one call of every encounter

KEEP=folder also keeps levels and clicks, for recount_leaving.py, and takes from there what an earlier run has kept.
"""
import csv, os, pathlib, sys, warnings
import numpy as np
from numba import njit
from multiprocessing import Pool
import whale as w
from direction import CAP, STEPS, WIDTH
from score import DEPTH, FROM, SHIFTS, TO, encounters, key, load, votes

warnings.simplefilter("ignore")
KEEP = os.environ.get("KEEP")
FB, BIN = w.FB, WIDTH * 1e3                      # steps in a second, ms in a bin
FAR, NEAR = 600., 3.                             # ms; other clicks fainter by more than 3 dB are not left out, or loud echoes would be
COLUMN, LONG, LOW = 5., 48, 20                   # s, columns of a curve (4 min), first bin
MOST, REACH, APART = 2.5, 75., 18                # most that 5 s can add, ms after four minutes, columns between two whales
ALL, MINUTE = 6., 5.                             # least score of the four minutes together, of the third and of the fourth alone
AWAY = np.r_[0:1000:125., 1000:3000:200., 3000:6001:400.]          # m from the recorder
SINK = np.arange(.7, 1.81, .025)                 # m/s


@njit(cache=True)
def rows(L, T, S, t, s, n, sign):
    """Level n bins after (or before) every click, capped, less that of the bins around; nothing next to other clicks about as loud."""
    R = np.full((len(T), n), np.nan, np.float32); lo = 0
    for q in range(len(T)):
        raw = np.full(n + 30, np.nan)
        for j in range(n + 30):
            a = int(round(T[q] * FB + sign * j * STEPS - STEPS / 2.))
            if a >= 0 and a + STEPS <= len(L):
                x = 0.
                for k in range(STEPS): x += min(float(L[a + k]), CAP)
                raw[j] = x / STEPS
        while lo < len(t) and t[lo] < T[q] - 1.: lo += 1
        m = lo
        while m < len(t) and t[m] < T[q] + 1.:
            d = (t[m] - T[q]) * sign
            if abs(d) >= .0035 and abs(d) <= (n + 40) * WIDTH and s[m] >= S[q] - NEAR:
                k = int(round(d / WIDTH)); u, v = (k - 2, k + 8) if sign > 0 else (k - 8, k + 2)
                for j in range(max(0, u), min(n + 30, v)): raw[j] = np.nan
            m += 1
        for j in range(2, n):
            if raw[j] != raw[j]: continue
            b = 0.; c = 0
            for k in range(max(2, j - 14), j - 3):
                if raw[k] == raw[k]: b += raw[k]; c += 1
            for k in range(j + 6, j + 20):
                if raw[k] == raw[k]: b += raw[k]; c += 1
            if c >= 8: R[q, j] = raw[j] - b / c
    return R


@njit(cache=True)
def columns(R, t, nt):
    """Sum and number of the values of all clicks in 5 s."""
    nd = R.shape[1]; A = np.zeros((nt, nd), np.float32); N = np.zeros((nt, nd), np.float32)
    for q in range(len(t)):
        k = int(t[q] / COLUMN)
        if 0 <= k < nt:
            for d in range(nd):
                r = R[q, d]
                if r == r: A[k, d] += r; N[k, d] += 1.
    return A, N


def delay_ms(x, z, H): return (np.sqrt(x ** 2 + (H + z) ** 2) - np.sqrt(x ** 2 + (H - z) ** 2)) / 1.5


_delay = njit(cache=True)(delay_ms)


@njit(cache=True)
def curves(A, N, H):
    """For every column the best curve of a whale that leaves the surface then: score of four minutes, of each of them, distance, speed."""
    nt, nd = A.shape; K = nt - LONG + 1; best = np.full((K, 7), -1e9); C = np.full((nt, nd), np.nan, np.float32)
    for k in range(nt):
        for d in range(LOW, nd - 1):
            m = N[k, d - 1] + N[k, d] + N[k, d + 1]
            if m >= 3: C[k, d] = min(max((A[k, d - 1] + A[k, d] + A[k, d + 1]) / np.sqrt(m), -MOST), MOST)
    for x in AWAY:
        for v in SINK:
            if _delay(x, v * LONG * COLUMN, H) < REACH: continue
            D = np.zeros(LONG, np.int64)
            for i in range(LONG): D[i] = int(_delay(x, v * (i + .5) * COLUMN, H) / BIN + .5)
            for k in range(K):
                p = np.zeros(4); m = np.zeros(4)
                for i in range(LONG):
                    d = D[i]
                    if d < LOW or d + 1 >= nd: continue
                    y = C[k + i, d]
                    if y == y: p[4 * i // LONG] += y; m[4 * i // LONG] += 1
                if m[2] + m[3] < LONG // 4: continue
                y = p.sum() / np.sqrt(m.sum())
                if y > best[k, 0]: best[k, 0] = y; best[k, 1:5] = p / np.sqrt(np.maximum(m, 1.)); best[k, 5] = x; best[k, 6] = v
    return best


def span(dep, clock, before, after):
    """Levels and clicks around a moment on one axis, across pieces and files. Holes stay at zero."""
    kept = pathlib.Path(KEEP or ".") / f"{dep}_{clock:.3f}_{before:.0f}.npz"
    if KEEP and kept.exists(): y = np.load(kept); return {k: y[k] for k in ("L", "t", "s")}
    F = w.recordings(dep); C = np.array([w.clock(n) for n, _, _ in F]); a0 = clock - before; n = int((before + after) * FB) + 1; L = np.zeros(n, np.uint8); T, S = [np.zeros(0)], [np.zeros(0)]
    for i in range(max(0, int(np.searchsorted(C, a0)) - 1), min(len(F), int(np.searchsorted(C, clock + after)) + 1)):
        name, size, _ = F[i]; long = w.length(name)
        for b in np.arange(max(0., a0 - C[i]), min(long, clock + after - C[i]), 240.):
            e = min(b + 240., long, clock + after - C[i])
            if e - b < 1: continue
            x, t0 = w.sound(name, size, max(0., b - 1.3), min(long, e + 1.3)); z = w.clicks(x); k = (z["t"] + t0 >= b) & (z["t"] + t0 < e); T.append(z["t"][k] + t0 + C[i] - a0); S.append(z["s"][k].astype("f8")); j = int(round((b - t0) * FB)); o = int(round((b + C[i] - a0) * FB)); P = z["L"][j:j + int(round((e - b) * FB))][:max(0, n - o)]; L[o:o + len(P)] = P
    z = dict(L=L, t=np.concatenate(T), s=np.concatenate(S))
    if KEEP: kept.parent.mkdir(parents=True, exist_ok=True); half = kept.with_name("half_" + kept.name); np.savez(half, before=before, **z); half.replace(kept)
    return z


def table(z, long, sign=1):
    """Values by 5 s and delay, each five minutes over their own root mean square."""
    t, s = z["t"], z["s"]; nt, nd = int(long / COLUMN), int(FAR / BIN) + 3; A, N = np.zeros((nt, nd), np.float32), np.zeros((nt, nd), np.float32)
    for a in np.arange(0, long, 300.):
        q = np.flatnonzero((t >= a) & (t < a + 300)); g = (t > a - 1.2) & (t < a + 301.2)
        if len(q) >= 8: R = rows(z["L"], t[q], s[q], t[g], s[g], nd, sign); B, M = columns(R / float(np.sqrt(np.nanmean(R[:, 22:] ** 2))), t[q], nt); A += B; N += M
    return A, N


def whales(A, N, H):
    """Every whale that leaves the surface: (column, scores, distance, speed) in the order of time."""
    b = curves(A, N, H); ok = (b[:, 0] >= ALL) & (b[:, 3] >= MINUTE) & (b[:, 4] >= MINUTE); out = []
    for k in np.argsort(-b[:, 0], kind="stable"):
        if ok[k] and all(abs(k - o[0]) > APART for o in out): out.append((int(k), *b[k]))
    return sorted(out)


def middle(r): return r["clock"] + sum(map(float, r["gaps"].split())) / 2e3


def words(X, before): return dict(at=" ".join(f"{x[0] * COLUMN - before:.0f}" for x in X), score=" ".join(f"{x[1]:.0f}" for x in X), away=" ".join(f"{x[6]:.0f}" for x in X), speed=" ".join(f"{x[7]:.2f}" for x in X))


def vote(a):
    e, r = a; before, after = 300., 540.; z = span(r["deployment"], middle(r), before, after); A, N = table(z, before + after)
    return dict(encounter=e, call=key(r), deployment=r["deployment"], kind=r["kind"], clicks=len(z["t"]), **words(whales(A, N, DEPTH[r["deployment"]] - 10), before)), A / np.maximum(N, 1)


def hour(a):
    """Which of the shifted windows were heard, and every whale that leaves or reaches the surface in more than an hour before and after."""
    e, r = a; before, after = 3600. + 480, 3600. + 720; H = DEPTH[r["deployment"]] - 10; z = span(r["deployment"], middle(r), before, after); A, N = table(z, before + after); some = N.sum(1) > 0; o = lambda s: slice(int((before + s) / COLUMN), int((before + s) / COLUMN) + int((TO - FROM + 240) / COLUMN))
    return dict(encounter=e, call=key(r), deployment=r["deployment"], kind=r["kind"], clicks=len(z["t"]), windows="".join(str(int(some[o(FROM + s)].mean() >= .5)) for s in SHIFTS), **words(whales(A, N, H), before), reach=" ".join(f"{after - x[0] * COLUMN:.0f}" for x in whales(A[::-1].copy(), N[::-1].copy(), H)[::-1]), turned=words(whales(*table(z, before + after, -1), H), before)["at"])


def draw(D, folder):
    """Six pictures on a sheet, in an order drawn by lot. Neither the kind of call nor the program's answer is shown."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap; from scipy.ndimage import gaussian_filter
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); order = np.random.default_rng(20261225).permutation(len(D)); ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"])
    with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["number", "call"]); W.writerows((n + 1, D[i][0]["call"]) for n, i in enumerate(order))
    for p in range(0, len(D), 6):
        fig, ax = plt.subplots(3, 2, figsize=(20, 18), dpi=70)
        for a in ax.flat: a.axis("off")
        for n, a in zip(range(p, min(p + 6, len(D))), ax.flat):
            M = gaussian_filter(D[order[n]][1].T, (1., 1.)); a.axis("on"); a.imshow(M, origin="upper", aspect="auto", extent=[-5, 9, FAR, 0], cmap=ramp, vmin=0, vmax=max(.35, np.percentile(M[25:], 99.7)), interpolation="nearest"); a.axvline(0, c="#f47230", lw=1); a.axvspan(FROM / 60, TO / 60, 0, .02, color="#f47230"); a.set_title(n + 1, loc="left", fontsize=12); a.set_xticks(range(-5, 10)); a.grid(alpha=.25)
        plt.tight_layout(pad=.5); plt.savefig(folder / f"leave{p // 6 + 1:02d}.png"); plt.close(fig)


def main(what, calls, looks, out, folder=None):
    eye = {r["call"]: r["eye"] for r in csv.DictReader(open(looks))} if looks != "-" else None; V = sorted(votes(encounters(load(calls)), eye).items())
    if what == "around":                                            # of the two votes of an encounter the cleaner one
        B = {}
        for (e, _), r in V: B[e] = min(B.get(e, r), r, key=lambda r: (r["clutter"], r["clock"]))
        V = [((e, ""), r) for e, r in B.items()]
    with Pool(4) as p: D = p.map(vote if what == "votes" else hour, [(e, r) for (e, _), r in V], chunksize=1)
    R = [d for d, _ in D] if what == "votes" else D
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, list(R[0]), lineterminator="\n"); W.writeheader(); W.writerows(R)
    if what == "votes": draw(D, folder)
    print(len(R), what)


def join(folder, said, out):
    name = {r["number"]: r["call"] for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv"))}; say = {name[x[0]]: x[1:] for x in map(str.split, open(said)) if len(x) > 1}; R = list(csv.DictReader(open(out)))
    for r in R: e = say[r["call"]]; r["eye"] = " ".join(f"{60 * float(m):.0f}" for m in e[1:]) if e[0] == "leaves" else " ".join(e)
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, list(R[0]), lineterminator="\n"); W.writeheader(); W.writerows(R)
    print(len(R), "votes,", len(say), "words")


if __name__ == "__main__": join(*sys.argv[2:5]) if sys.argv[1] == "join" else main(*sys.argv[1:6])
