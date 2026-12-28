#!/usr/bin/env python3
"""The two numbers as the books would have them, for mud, sand and gravel: python3 books.py copy.csv books.csv > books.txt

A click comes from far away and meets a wide, flat, rough ground without layers. The microphone hangs 10 m over it.
Sent back by the skin of the ground: reflection of the loose bottom of the handbook (../seabed-copy/equation.py) times how a rough skin throws sound to all sides (Kirchhoff's approximation for a power law, exponent 3.25).
Sent back from inside: what goes in is scattered by grains, shells and burrows, and gets weaker on its way in and out. Strength inside: a share of the loss in dB per metre.
Roughness, loss and the share .004 as printed by Sternlicht and de Moustier (2003), appendix A, for a mean grain size M in phi. The share is not sure, so it is also done with .001.
Both numbers are then read as from a real whale: with the length of real clicks, from .2 ms before to 2.2 ms after the first return.
"""
import csv, sys
import numpy as np
from scipy.special import gamma, j0
import gulf
from equation import handbook, loose

H, C, F, EXPONENT = 10., 1500., 11., 3.25                                                  # m; m/s; kHz, the middle of the clicks; of the roughness
KINDS = ("gravel", -1.), ("coarse sand", .5), ("medium sand", 1.5), ("fine sand", 2.5), ("very fine sand", 3.5), ("coarse silt", 4.5), ("medium silt", 5.5), ("fine silt", 6.5), ("very fine silt", 7.5), ("clay", 9.)
STEP, T = .01, np.arange(0, 6, .01)                                                        # ms after the shortest way


def rough(M): return .00207 * ((2.03846 - .26923 * M) / (1 + .076923 * M)) ** 2 if M < 5 else .0005175      # strength of the roughness, cm^4


def table(a, t=np.linspace(0, 40, 40001), g=np.geomspace(1e-3, 60, 300)): w = np.exp(-t ** a) * t; return g, np.array([(w * j0(x * t)).sum() * t[1] for x in g])


def lobe(a, s, known={}):
    """Integral of exp(-t^a) J0(s t) t dt: how a rough skin spreads the reflected sound about the mirror direction."""
    if a not in known: known[a] = table(a)
    g, y = known[a]; far = 2 * np.pi * a * 2 ** (a - 1) / np.pi ** 2 * np.sin(np.pi * a / 2) * gamma(1 + a / 2) * gamma(a / 2) * np.maximum(s, 1e-9) ** (-2 - a); return np.where(s > 40, far, np.exp(np.interp(np.log(np.clip(s, 1e-3, 60)), np.log(g), np.log(np.maximum(y, 1e-30)))))


def ground(M, angle, share, turns=60, rings=500):
    """Energy that comes back in each step of time, over that of the click: from the skin, and from inside."""
    r, n, k = handbook(M); a = EXPONENT - 2; e = np.radians(angle); kw = 2 * np.pi * F * 1e3 / C; loss = k * F                              # loss in dB/m
    q = np.geomspace(1e-3, 60, rings + 1); u = (np.arange(turns) + .5) * np.pi / turns; rad, U = np.meshgrid(np.sqrt(q[1:] * q[:-1]), u, indexing="ij"); area = np.repeat((np.pi * (q[1:] ** 2 - q[:-1] ** 2) / turns)[:, None], turns, 1)
    x, y = -H / np.tan(e) + rad * np.cos(U), rad * np.sin(U); R = np.sqrt(x ** 2 + y ** 2 + H ** 2); late = (x * np.cos(e) + R - H * np.sin(e)) / C * 1e3
    dx, dy, dz = -x / R - np.cos(e), -y / R, H / R + np.sin(e); K, kz, full = kw * np.hypot(dx, dy), kw * dz, kw * np.sqrt(dx ** 2 + dy ** 2 + dz ** 2)
    al = a / 2; c2 = 2 * np.pi * rough(M) * gamma(2 - al) * 2 ** (-2 * al) / (al * (1 - al) * gamma(1 + al)) * 100 ** (2 * al) * 1e-4                                   # structure constant, cm to m
    b = (.5 * c2 * kz ** 2) ** (1 / a); local = np.degrees(np.arcsin(np.clip(full / (2 * kw), 0, 1))); V = np.abs(loose(local, r, n, k)); skin = V ** 2 / (8 * np.pi) * (full ** 2 / kz) ** 2 / b ** 2 * lobe(a, K / b) / R ** 2 * area
    out = np.degrees(np.arcsin(H / R)); go = lambda g: np.abs(1 + loose(g, r, n, k)) ** 2; P = lambda g: np.sqrt((1 / n) ** 2 * (1 - 1j * k / 1000 * n * C / (40 * np.pi * np.log10(np.e))) ** 2 - np.cos(np.radians(g)) ** 2 + 0j); p1, p2 = P(np.array(angle)), P(out); sink = 2 * kw * np.abs(p1.imag + p2.imag); slow = np.maximum((p1.real + p2.real) / C * 1e3, 1e-6)
    top = go(np.array(angle)) * go(out) * share * loss / r ** 2 / R ** 2 * area; I = np.histogram(late, np.r_[T, T[-1] + STEP], weights=skin)[0]; J = np.zeros(len(T)); dz = .01
    for d in np.arange(dz / 2, 4, dz): J += np.histogram(late + d * slow, np.r_[T, T[-1] + STEP], weights=top * np.exp(-sink * d) * dz)[0]
    return I, J


def two(I, copy):
    """What comes back and the stretch, read with the length of real clicks."""
    t = np.arange(-1.5, 6, STEP); y = np.interp(np.abs(np.arange(-1, 1.0001, STEP)), copy[0], copy[1], right=0); y /= y.sum(); e = np.convolve(np.r_[np.zeros(150), I], y, "same")[:len(t)]; w = (t >= -.2) & (t <= 2.2); s = (t >= .15) & w; return 10 * np.log10(e[w].sum()), e[s].sum() / e[w].sum()


if __name__ == "__main__":
    copy = np.array([[float(r["ms"]), float(r["middle"])] for r in csv.DictReader(open(sys.argv[1]))]).T; table_out = [["ground", "phi", "share_inside", "angle", "what_comes_back_db", "stretch"]]; print("What the books expect 10 m over a flat ground without layers, clicks of 11 kHz. First at 45 degrees, in brackets at 30 and 70 degrees\n"); print("ground            phi  skin alone: what comes back, stretch    with what comes from inside, share .001          share .004")
    for name, M in KINDS:
        G = {g: ground(M, g, .001) for g in (45, 30, 70)}; say = lambda s: "{:6.1f} dB ({:.1f}, {:.1f})  {:.2f} ({:.2f}, {:.2f})".format(*[two(G[g][0] + s * G[g][1], copy)[i] for i in (0, 1) for g in (45, 30, 70)]); print(f"{name:16s} {M:4.1f}  {say(0)}   {say(1)}   {say(4)}"); table_out += [[name, M, s / 1000, g, *(f"{v:.3f}" for v in two(G[g][0] + s * G[g][1], copy))] for s in (0, 1, 4) for g in G]
    I = ground(7.5, 45, 0.)[0]; r, n, k = handbook(7.5); print(f"\nCheck: all that the skin of very fine silt sends back at 45 degrees is {10 * np.log10(I.sum()):.1f} dB, its reflection alone {20 * np.log10(abs(loose(45., r, n, k))):.1f} dB")
    with open(sys.argv[2], "w", newline="") as f: csv.writer(f).writerows(table_out)
