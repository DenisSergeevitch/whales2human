#!/usr/bin/env python3
"""Does version 3 press down the echoes that it names by their neighbours? Found on 28 December 2026, after the count: it does not.

rule() names an echo, and out_of_hunting() hands its time to press() as a click of the whale with the window OUT behind it. But press() guards OWN = the same -1 to +9 ms around each such click. So nothing is left to press. The second line gives the same window as "1,000 s behind a click", where no guard stands in the way.
Made-up sound: noise and two clicks. python3 press_check.py
"""
import numpy as np
import remover3 as r3

FS = 200000; g = np.random.default_rng(1); x = g.normal(0, 1, 2 * FS); T = np.array([.5, 1.2])
for t in T: i = int(t * FS); x[i:i + 600] += 60 * g.normal(0, 1, 600) * np.exp(-np.arange(600) / 120)
for name, away in (("as in version 3", 0.), ("the window alone, without the guard", 1000.)):
    y = r3.rm.press(x.copy(), FS, T - away, np.full(2, away + r3.OUT[0]), np.full(2, away + r3.OUT[1]), np.zeros(0))
    print(f"{name}: largest change of the sound {np.abs(y - x).max():.1f}, highest point of the two echoes {', '.join(f'{np.abs(y[int(t * FS):int(t * FS) + 600]).max():.0f}' for t in T)} (before {', '.join(f'{np.abs(x[int(t * FS):int(t * FS) + 600]).max():.0f}' for t in T)})")
