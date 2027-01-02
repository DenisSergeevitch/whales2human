#!/usr/bin/env python3
"""Is the echo upside down, as off a flat sea surface, and how else does it differ from its click? Hunting whales of control.csv.
Written after both counts, because #2800 asks. A pair is a click with nothing as loud (3 dB) in the .35 s before it, and the click found within .8 ms of its echo delay.

    python3 echo_shape.py KEEP      minutes around calls (scan.py, whole.py)
"""
import csv, pathlib, sys
from multiprocessing import Pool
import numpy as np
import leaving, whale as w

KEEP = [pathlib.Path(k) for k in sys.argv[1:] or ["keep"]]
FB, HALF = leaving.FB, 30.                                        # steps of the loudness trace in a second; s on both sides of the middle
SIDE = (-25, -20, -15, -10, -6, 6, 10, 15, 20, 25)                # ms beside the echo delay, for the pairs by chance
BACK, ON, REST = int(24e-3 * FB), int(40e-3 * FB), int(20e-3 * FB)


def alike(A, B, S=24):
    """Best upright and best upside-down likeness of rows of A and B within half a millisecond."""
    A = A - A.mean(1, keepdims=True); B = B - B.mean(1, keepdims=True); c = np.fft.irfft(np.fft.rfft(A, 512) * np.conj(np.fft.rfft(B, 512)), 512)
    c = np.concatenate([c[:, -S:], c[:, :S + 1]], 1) / np.sqrt((A * A).sum(1) * (B * B).sum(1) + 1e-9)[:, None]; return np.stack([c.max(1), -c.min(1)], 1)


def fall(E, at):
    """Loudness around these moments as a share of the peak, middle of all, background taken away."""
    P = []
    for a in at:
        a = int(round(a * FB)); a += int(np.argmax(E[max(0, a - 2):a + 3])) - 2 if a >= 2 else 0
        if a >= BACK and a + ON < len(E): P.append(E[a - BACK:a + ON] / E[a])
    if len(P) < 6: return None
    m = np.median(P, 0); b = np.median(m[:REST]); return ((m - b) / (1 - b))[BACK - 2:]


def whale(r):
    p = [k / r["deployment"] / f"{r['stretch']}.npz" for k in KEEP]; p = [x for x in p if x.exists()]
    if not p: return None
    y = np.load(p[0]); t, s, W = y["t"] + 0., y["s"].astype("f8"), y["w"][:, 10:210].astype("f4"); E = 10 ** (y["L"].astype("f8") / 40.); mid, ms, v = float(r["middle"]), float(r["ms"]), float(r["speed"]); T = t * 1e3; pairs, other, hit, n, side = [], [], 0, 0, 0
    for i in np.flatnonzero(np.abs(t - mid) < HALF):
        if ((s >= s[i] - 3) & (t > t[i] - .35) & (t < t[i] - .004)).any(): continue
        g = T - T[i] - ms - v * (t[i] - mid); a, b = np.searchsorted(g, [-.8, .8]); n += 1; side += np.mean([np.diff(np.searchsorted(g, [h - .8, h + .8]))[0] > 0 for h in SIDE])
        if a == b: continue
        hit += 1; j = a + int(np.argmax(s[a:b]))
        if s[j] > s[i] + 1: continue
        pairs.append((i, j)); q = np.flatnonzero((np.abs(g) > 2.5) & (np.abs(g) < 60) & (np.abs(s - s[j]) < 3) & (t - t[i] > .02))
        if len(q): other.append((i, q[len(q) // 2]))
    if n < 10 or len(pairs) < 6: return None
    I, J = np.array(pairs).T; f = lambda A: alike(W[[a for a, _ in A]], W[[b for _, b in A]]) if A else np.zeros((0, 2))
    return dict(real=1 - side / hit, echo=f(pairs), other=f(other), click=fall(E, t[I]), back=fall(E, t[J]) if ms >= 45 else None)


def main():
    R = [r for r in csv.DictReader(open("control.csv")) if r["ms"] and r["way"] in ("up", "down", "level")]
    with Pool(4) as p: Z = [z for z in p.map(whale, R, chunksize=4) if z]
    print(f"{len(R)} hunting whales with a known way, {len(Z)} with six or more pairs of a click and its echo"); say = lambda e: f"upside down {(e[:, 1] > e[:, 0]).mean():.0%} of {len(e)}, likeness {np.median(e.max(1)):.2f}"
    for lo in (.5, .8, .9):
        Q = [z for z in Z if z["real"] >= lo]; print(f"at least {lo:.0%} of the pairs real: {len(Q)} whales. Echo: {say(np.concatenate([z['echo'] for z in Q]))}. Another click just as loud, beside the echo: {say(np.concatenate([z['other'] for z in Q]))}")
    Q = [z for z in Z if z["real"] >= .8 and z["back"] is not None and z["click"] is not None]; print(f"Fall of the loudness after the peak, {len(Q)} whales with at least 80% real pairs and an echo at 45 ms or more (middle whale, in brackets the middle half):")
    for name in ("click", "back"):
        P = np.array([z[name] for z in Q]); x = np.maximum(P[:, :2 + int(16e-3 * FB)], 0); t = [max(0, np.searchsorted(c, .9) - 2) / FB * 1e3 for c in np.cumsum(x, 1) / x.sum(1, keepdims=True)]; q = lambda v: "{1:.1f} ({0:.1f} to {2:.1f})".format(*np.quantile(v, [.25, .5, .75]))
        at = [f"{m} ms {q(100 * P[:, 1 + int(round(m * FB / 1e3)):4 + int(round(m * FB / 1e3))].mean(1))}" for m in (1, 2, 3, 5, 8, 12)]; print(f"  {'the click' if name == 'click' else 'its echo '}: 90% of the energy after {q(t)} ms. % of the peak left after " + ", ".join(at))


if __name__ == "__main__": main()
