#!/usr/bin/env python3
"""The equation: how much of a click does the bottom send back, and which way up?

    python3 equation.py > equation.txt

angle: at which the sound meets the bottom, 0 along it, 90 straight down. The microphone hangs 10 m over the bottom, so the copy comes 13.3 ms x sin(angle) after the click.
"""
import numpy as np


def handbook(M):
    """Density and speed of sound of a loose bottom, both over those of the water, and its loss (dB/m/kHz), from its mean grain size M in phi (1 coarse sand, 3 fine sand, 5 silt, 9 clay).
    Handbook of the Applied Physics Laboratory, Seattle (1994), as printed by Sternlicht and de Moustier 2003, appendix A."""
    if M < 1: r = .007797 * M * M - .17057 * M + 2.3139; n = .002709 * M * M - .056452 * M + 1.2788
    elif M < 5.3: r = -.0165406 * M ** 3 + .2290201 * M * M - 1.1069031 * M + 3.0455; n = -.0014881 * M ** 3 + .0213937 * M * M - .1382798 * M + 1.3425
    else: r = -.0012973 * M + 1.1565; n = -.0024324 * M + 1.0019
    k = .4556 if M < 0 else .0245 * M + .4556 if M < 2.6 else .1978 + .1245 * M if M < 4.5 else 8.0399 - 2.5228 * M + .20098 * M * M if M < 6 else .9431 - .2041 * M + .0117 * M * M if M < 9.5 else .0601
    return r, n, k


def loose(angle, r, n, k=0., c=1500.):
    """Reflection of a flat loose bottom (Rayleigh): r density ratio, n speed ratio, k loss. Its size is the height of the copy, its angle tells which way up: 0 as the click, 180 upside down."""
    a = np.radians(angle); d = k / 1000 * n * c / (40 * np.pi * np.log10(np.e)); g = np.sqrt((1 / n) ** 2 * (1 - 1j * d) ** 2 - np.cos(a) ** 2 + 0j); g = np.where(g.imag > 0, -g, g); return (r * np.sin(a) - g) / (r * np.sin(a) + g)


def solid(angle, rho, cp, cs, cw=1500., ap=.1, as_=.2):
    """Reflection of flat rock, which also carries shear waves. rho density ratio, cp and cs speeds in m/s, losses in dB a wave."""
    g = np.radians(np.asarray(angle, float)); cp = cp * (1 + 1j * ap / 54.6); cs = cs * (1 + 1j * as_ / 54.6); s = np.cos(g); sp, ss = s * cp / cw, s * cs / cw
    def side(q): c = np.sqrt(1 - q.astype(complex) ** 2); return np.where(np.abs(q) > 1, np.where(c.imag > 0, -c, c), np.where(c.real < 0, -c, c))
    a, b = side(sp), side(ss); w = cw / np.sin(g); Z = rho * cp / a * (1 - 2 * ss ** 2) ** 2 + rho * cs / b * (2 * ss * b) ** 2; return (Z - w) / (Z + w)


LOOSE = ("coarse sand", .5), ("medium sand", 1.5), ("fine sand", 2.5), ("very fine sand", 3.5), ("coarse silt", 4.5), ("medium silt", 5.5), ("fine silt", 6.5), ("very fine silt", 7.5), ("clay", 9)
SOLID = ("chalk", 2.2, 2400, 1000), ("limestone", 2.4, 3300, 1700), ("hard limestone", 2.5, 4000, 2100), ("basalt", 2.7, 5250, 2500)

if __name__ == "__main__":
    A = np.array([4, 6, 9, 13, 18, 25, 35, 45, 60, 80.]); say = lambda R: " ".join(f"{abs(x):5.2f}{np.degrees(np.angle(x)):+5.0f}" for x in R)
    print("Height of the copy over that of the click, and how far it is turned (0 as the click, 180 upside down)\n\n" + " " * 41 + "angle " + " ".join(f"{a:10.0f}" for a in A) + "\n" + " " * 41 + "ms    " + " ".join(f"{13.333 * np.sin(np.radians(a)):10.1f}" for a in A))
    for name, M in LOOSE: r, n, k = handbook(M); print(f"{name:15s} phi {M:3.1f}  density {r:4.2f} speed {n:5.3f} {say(loose(A, r, n, k))}")
    for name, r, p, s in SOLID: print(f"{name:15s} density {r:4.2f} speeds {p:4.0f} and {s:4.0f} m/s {say(solid(A, r, p, s))}")
