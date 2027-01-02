"""Mend 5 of the finder: ships and engines beat, 7 to 37 times a second, a little faster, a little slower. The clock test (whole recording) and no_ticks.py (one steady clock) miss that, and the finder takes the beats for echoes at many delays at once.

After a click and its echo comes nothing more. After a beat comes the next one. So for a line at the delay d we also look at 2 d:
twice() = how far the level at 2 d stands over its surroundings, as a share of how far the level at d does. An echo gives about 0, a beat about 1.
drop() takes a line away if twice() is over HALF, and only where beats rule: at least FEW such lines within WIDE s, and at least half of all lines there. A single line with something at 2 d stays, because two whales can do that by chance.
"""
import numpy as np

HALF, FEW, SHARE, WIDE = .5, 3, .5, 60.                       # share; lines; share of the lines; s
ASIDE, NEAR, FLOOR = (-61, -47, -31, -17, 17, 31, 47, 61), .002, .05        # ms; s; least level over the surroundings


def twice(t, s, L, rate, mid, ms, way):
    """t, s: the sounds. L: the level over the noise, rate times a second."""
    T = t[np.abs(t - mid) < 30]
    if not len(T): return 0.
    lag = ms + way * (T - mid); h = int(NEAR * rate)
    def level(m): g = np.clip(((T + m / 1e3) * rate).astype(int), h, len(L) - h - 1); return np.max([L[g + q] for q in range(-h, h + 1)], 0)
    def over(k): return float((level(k * lag) - np.mean([level(k * lag + d) for d in ASIDE if k * ms + d > 18], 0)).mean())
    return over(2) / max(over(1), FLOOR)


def drop(t, s, L, rate, lines):
    if len(lines) < FEW: return lines
    m = np.array([u[0] for u in lines]); b = np.array([twice(t, s, L, rate, *u[:3]) > HALF for u in lines]); near = np.abs(m[:, None] - m[None]) <= WIDE; n = near @ b.astype(int); bad = b & (n >= FEW) & (n >= SHARE * near.sum(1)); return [u for u, x in zip(lines, bad) if not x]
