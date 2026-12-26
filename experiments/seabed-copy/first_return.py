#!/usr/bin/env python3
"""How much comes back first, which way up, and how long does it stay the same?

    python3 first_return.py steps.csv CLICKS ways.pkl [ways.pkl ...]      one region only

For every whale whose way scores 2 or more, and every step of the delay (each about 1.4 times the last) with 3 minutes or more:
1. The minutes are laid over each other along the way, on the scale delay / delay of the way. A layer under the sea floor stays at the same place on it.
2. The first return is the earliest peak, up to 40% before the way, that has a fifth of the highest energy and stands 4 times over its noise.
3. height: root of the share of the click's energy that comes within .15 ms of it. tail: the same up to 2.5 ms after it.
4. up: +1 as the click, -1 upside down (cosine of the angle of the mean click, mean of the minutes that stand 2.5 times over the ground). turned: that angle.
5. alike_3_6 ...: likeness of the return in clicks 3 to 6 s apart, 6 to 12 s, 12 to 25 s.
"""
import csv, pathlib, pickle, sys
import numpy as np
import region
from pairs import VS, axis
from way import ZERO, noise, smooth
from whales import F0, minutes

X = np.arange(-.45, .8, .01); STEPS = np.array([.9, 1.3, 1.8, 2.5, 3.5, 4.9, 6.9, 9.6, 13.5, 19.3]); GOOD = 2.
LAGS = (.2, 3.), (3., 6.), (6., 12.), (12., 25.)


def course(w, k, D):
    """Mean of the minutes k on the scale ln(delay / delay of the way), each weighted by its noise."""
    s = 0; n = 0
    for i in k:
        a = np.log(w["D"][i]) + X; e = np.interp(a, np.log(D), smooth(w["M"][i]["E"][w["v"][i]] - w["still"]), left=np.nan, right=np.nan); q = 3 / np.interp(a, np.log(D), noise(w["M"][i])) ** 2; q[np.isnan(e)] = 0; s = s + np.nan_to_num(e) * q; n = n + q
    return np.where(n > 0, s / np.maximum(n, 1e-12), np.nan), 1 / np.sqrt(np.maximum(n, 1e-12))


def first(y, g, part=.2, before=.4, sure=4.):
    i0 = int(round(-X[0] / .01)); top = np.nanmax(y[i0 - 3:i0 + 4])
    for i in range(max(int((-before - X[0]) / .01), 1), i0 + 4):
        if y[i] >= part * top and y[i] >= sure * g[i] and y[i] >= y[i - 1] and y[i] >= y[i + 1]: return X[i]
    return 0.


def share(w, i, d, D, after=.15):
    e = w["M"][i]["E"][w["v"][i]] - w["still"]; k = (D >= d - .15) & (D <= d + after); step = D[1] - D[0]; return e[k].sum() * step, np.sqrt((w["M"][i]["N"][k] ** 2).sum()) * step


def shifted(c, u, v, j, rate):
    """The clicks with a drift of v ms a minute taken out, at the samples j."""
    o = u * v * rate / 1e3; k = np.floor(o).astype(int); f = (o - k)[:, None]; q = 2j * np.pi * F0 / rate; J = np.clip(j[None] + k[:, None], 0, c.shape[1] - 2); n = np.arange(len(u))[:, None]; return c[n, J] * (1 - f) * np.exp(q * f) + c[n, J + 1] * f * np.exp(-q * (1 - f))


def tone(c, u, v, d, rate, reach=.12, wide=.06):
    """The mean click at the return: its highest point within .12 ms, drift within .06 ms a minute."""
    best = 0, 0j, d, v; j = np.arange(int((d - reach) * rate / 1e3), int((d + reach) * rate / 1e3) + 1)
    for x in v + np.arange(-wide, wide + .001, .02):
        m = shifted(c, u, x, j, rate).mean(0); i = np.argmax(np.abs(m))
        if abs(m[i]) > best[0]: best = abs(m[i]), m[i], j[i] / rate * 1e3, x
    return best[1:]


def alike(c, sec, u, d, v, rate, half=.12):
    x = shifted(c, u, v, np.arange(int((d - half) * rate / 1e3), int((d + half) * rate / 1e3) + 1), rate); G = (x @ x.conj().T).real; T = np.abs(sec[:, None] - sec[None]); return [[float(G[(T >= a) & (T < b)].sum()), int(((T >= a) & (T < b)).sum())] for a, b in LAGS]


def steps(w, clicks, D):
    w["still"] = np.maximum(np.quantile(np.array([smooth(m["E"][ZERO]) for m in w["M"]]), .4, 0), 0); seen = np.nonzero(w["each"] > 0)[0]; rate = w["rate"]; reach = 2e3 * region.mic(w["place"]) / 1500
    for a, b in zip(STEPS[:-1], STEPS[1:]):
        k = [i for i in seen if a <= w["D"][i] < b]
        if len(k) < 3: continue
        s = first(*course(w, k, D)); d = w["D"][k] * np.exp(s); q = np.array([share(w, i, x, D) for i, x in zip(k, d)])
        if s < 0 and q[:, 0].mean() < 3 * np.sqrt((q[:, 1] ** 2).mean() / len(k)): s = 0.; d = w["D"][k]; q = np.array([share(w, i, x, D) for i, x in zip(k, d)])
        t = np.mean([share(w, i, x, D, 2.5)[0] for i, x in zip(k, d)]); Z, G, S = [], [], np.zeros((4, 2)); C = clicks()
        for i, x in zip(k, d):
            m = C[w["M"][i]["index"]]; c = m["c"]; z, p, v = tone(c, m["u"], VS[w["v"][i]], x, rate); Z.append(z); G.append(np.sqrt((np.abs(c[:, int((p - .3) * rate / 1e3):int((p + .3) * rate / 1e3)]) ** 2).mean() / len(c))); S += alike(c, np.asarray(m["at"]), m["u"], p, v, rate)
        Z, G = np.array(Z), np.array(G); o = np.abs(Z) > 2.5 * G; u = (Z[o] / G[o]).sum() / (np.abs(Z[o]) / G[o]).sum() if o.sum() >= 2 else np.nan; r = S[:, 0] / np.maximum(S[:, 1], 1); root = lambda e: float(np.sign(e) * np.sqrt(abs(e)))
        yield dict(place=w["place"], deployment=region.deployment(w["file"]), recording=w["file"], whale=w["whale"], minute=np.mean([w["M"][i]["mid"] for i in k]), minutes=len(k), delay_ms=float(np.median(d)), angle=float(np.degrees(np.arcsin(min(1, np.median(d) / reach)))), height=root(q[:, 0].mean()), noise=root(np.sqrt((q[:, 1] ** 2).mean() / len(k))), tail=root(t), before=float(1 - np.exp(s)),
                   clear=int(o.sum()), up=float(np.real(u)), turned=float(np.degrees(np.angle(u))) if o.sum() >= 2 else np.nan, alike_3_6=r[1] / r[0], alike_6_12=r[2] / r[0], alike_12_25=r[3] / r[0], score=w["score"], pure=np.mean([w["M"][i]["pure"] for i in k]))


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2]); W = [w for f in sys.argv[3:] for w in pickle.load(open(f, "rb")) if w["score"] >= GOOD and w["tries"] < 3]; R = []
    for f in sorted({w["file"] for w in W}):
        keep = []
        def clicks():
            if not keep: keep.append(minutes(folder / (f + ".npz"))[0])
            return keep[0]
        for w in W:
            if w["file"] == f: R += steps(w, clicks, axis(w["rate"])[2])
    with open(sys.argv[1], "w", newline="") as g:
        o = csv.DictWriter(g, list(R[0])); o.writeheader(); [o.writerow({k: f"{v:.4g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}) for r in R]
    print(len(R), "steps of", len({(r["recording"], r["whale"]) for r in R}), "whales")
