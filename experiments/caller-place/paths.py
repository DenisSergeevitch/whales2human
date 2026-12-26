"""Ways of sound from a whale to a recorder on a flat sea floor, bent by the measured speed of sound: for a depth and a distance the height (degrees above the horizon) and the time (s) of each arrival.
Path 0: straight. 1: off the surface. 2: over the sea floor and the surface. 3: off the surface, over the sea floor and the surface. A way that bends down before the surface counts for path 0 only."""

import functools
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BOTTOM = 868.0  # m
DEPTHS = np.r_[2.0, 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 120, 150, np.arange(200, 861, 20)]
RANGES = np.arange(50, 9001, 50.0)
STEEP = np.r_[np.arange(0.25, 30, 0.02), np.arange(30, 89.6, 0.25)]


def speed(faster=0.0):
    """m/s at 1 m steps from the sea floor up. faster: so much more at the surface than measured, nothing more at the sea floor"""
    z, c = np.loadtxt(HERE / "speed.txt").T
    deep = BOTTOM - np.arange(0, BOTTOM + 1)
    return np.interp(deep, z, c) + faster * (1 - deep / BOTTOM)


@functools.lru_cache
def table(faster=0.0):
    """[depth, range, path] -> height, time. NaN where no such arrival is. Where one path arrives twice, the first"""
    c = speed(faster)
    turn = c[0] / np.cos(np.radians(STEEP))  # a way bends down where sound is as fast as this
    sine = np.sqrt(np.maximum(1 - (c[None] / turn[:, None]) ** 2, 0))
    up = c[None] < turn[:, None]
    g = np.where(
        np.abs(np.diff(c)) < 1e-6, 1e-6, np.diff(c)
    )  # in each metre the speed changes evenly: the way is a piece of a circle, and its middle slope is that of its two ends
    flat = (sine[:, :-1] + sine[:, 1:]) / (c[:-1] + c[1:]) * turn[:, None]
    x = 1 / np.maximum(flat, 1e-9)
    t = np.log1p(g / c[:-1]) / g + np.log((1 + sine[:, :-1]) / (1 + sine[:, 1:])) / g
    t = np.where(np.abs(np.diff(c)) < 1e-3, 2 / (c[:-1] + c[1:]) / np.maximum((sine[:, :-1] + sine[:, 1:]) / 2, 1e-9), t)
    whole = np.logical_and.accumulate(up, 1)
    way = np.where(whole, np.concatenate([np.zeros((len(STEEP), 1)), np.cumsum(x, 1)], 1), np.nan)
    took = np.where(whole, np.concatenate([np.zeros((len(STEEP), 1)), np.cumsum(t, 1)], 1), np.nan)
    out = np.full((len(DEPTHS), len(RANGES), 4, 2), np.nan)
    for i, z in enumerate(DEPTHS):
        k = round(BOTTOM - z)
        for n in range(4):
            leg, back = divmod(n, 2)
            r, s = ((2 * (leg + back) * v[:, -1] + (-v[:, k] if back else v[:, k])) if n else v[:, k] for v in (way, took))
            for a in np.flatnonzero(np.isfinite(r[:-1] + r[1:]) & (np.abs(np.diff(r)) < 1500)):
                lo, hi = sorted((r[a], r[a + 1]))
                for j in range(np.searchsorted(RANGES, lo), np.searchsorted(RANGES, hi)):
                    w = (RANGES[j] - r[a]) / (r[a + 1] - r[a])
                    late = s[a] + w * (s[a + 1] - s[a])
                    if not late >= out[i, j, n, 1]:
                        out[i, j, n] = STEEP[a] + w * (STEEP[a + 1] - STEEP[a]), late
    return out


def place(low, high, delay, faster=0.0, off=1.7, late=0.006):
    """Depth and distance that fit the heights of a sound and of its later copy and the delay between them, for a copy off the surface and for one over the sea floor.
    Miss: root of the summed squares, in units of off (degrees) and of late (s, and 1% of the delay)"""
    P, out = table(faster), []
    for some in ((1,), (2, 3)):
        best = np.inf, None, None, None
        for n in some:
            miss = np.sqrt(
                ((P[:, :, 0, 0] - low) / off) ** 2
                + ((P[:, :, n, 0] - high) / off) ** 2
                + ((P[:, :, n, 1] - P[:, :, 0, 1] - delay) / (late + 0.01 * delay)) ** 2
            )
            if np.isfinite(miss).any():
                a, b = np.unravel_index(np.nanargmin(miss), miss.shape)
                best = min(best, (float(miss[a, b]), float(DEPTHS[a]), float(RANGES[b]), n))
        out.append(best)
    return out


if __name__ == "__main__":
    P = table()
    print("so deep, m | from how high its sound comes in at the lowest, straight | how far away that is, m")
    for z in (5, 20, 60, 100, 150, 200, 300, 400, 600, 700):
        h = P[int(np.argmin(abs(DEPTHS - z))), :, 0, 0]
        print(f"{z:4d} | {np.nanmin(h):4.1f} | {RANGES[np.isfinite(h)].max():.0f}")
    for z in (5, 100, 400, 700):
        i = int(np.argmin(abs(DEPTHS - z)))
        for r in (500, 1000, 2000, 3000, 5000):
            j = int(np.argmin(abs(RANGES - r)))
            print(
                f"{z} m deep, {r} m away: "
                + ", ".join(f"path {n} from {P[i, j, n, 0]:.1f} degrees +{1000 * (P[i, j, n, 1] - P[i, j, 0, 1]):.0f} ms" for n in range(4))
            )
