"""The beat of beat-pace-plan.md written a second time, from the text of the plan, for beat_never_met.py --check.

Uses only the click times (t) and the directions by 10-s bin (way) of the tracks.
"""

import numpy as np

BIN, MINUTE = 10.0, 60.0


def regular(t, strict):
    """Intervals, and which are regular. strict: the first and last five, without 11 intervals around them, are not."""
    x = np.diff(t)
    around = np.lib.stride_tricks.sliding_window_view(np.pad(x, 5, constant_values=np.nan), 11)
    m = np.nanmedian(around, axis=1)
    ok = (np.abs(x / m - 1) < 0.25) & (m > 0.3) & (m < 2)  # as in beat_pace.py, so that ties round alike
    if strict:
        ok[:5] = ok[-5:] = False
    return x, ok


def minutes(tracks, strict):
    """Every minute of every track: its number, clicks, changes, spread in ms, directions, track, and expected products."""
    out, total, number = [], np.zeros(7), np.zeros(7)
    for b in tracks:
        x, ok = regular(b.t, strict)
        k = 1 + np.flatnonzero(ok[:-1] & ok[1:])
        change, minute = np.log(x[k] / x[k - 1]), (b.t[k] // MINUTE).astype(int)
        for w in np.unique(minute):
            i, e = k[minute == w], change[minute == w]
            e = e - np.median(e)
            u = 1.4826 * np.median(np.abs(e))
            if len(i) < 15 or u <= 0.004:
                continue
            e = np.clip(e / u, -4, 4)
            for lag in range(7):
                _, one, two = np.intersect1d(i, i - lag, return_indices=True)
                total[lag] += (e[one] * e[two]).sum()
                number[lag] += len(one)
            way = np.array([b.way.get(q, np.nan) for q in range(6 * w, 6 * w + 6)])
            out.append([w, i, e, 1000 * u * np.median(x[i]), way, b])
    chance = np.append(total / number, 0)
    return [(*r, chance[np.minimum(np.abs(np.subtract.outer(r[1], r[1])), 7)]) for r in out]


def sums(tracks_a, tracks_b, move, strict):
    """Score minus expectation, and information, over all pairs with A moved by so many bins."""
    total = np.zeros(2)
    others = [(a, a.t + move * BIN, *regular(a.t, strict)) for a in tracks_a]
    for w, k, e, u, way, b, chance in minutes(tracks_b, strict):
        t = b.t[k]
        for a, at, x, ok in others:
            if a is b or at[0] >= t[-1] or at[-1] <= t[0]:
                continue
            apart = np.array([a.way.get(q - move, np.nan) for q in range(6 * w, 6 * w + 6)]) - way
            apart = apart[~np.isnan(apart)]
            if not len(apart) or abs(apart.mean()) < 0.5:
                continue
            j = np.searchsorted(at, t, "right") - 1
            good = (j >= 0) & (j < len(x))
            good[good] = ok[j[good]]
            for step in (-1, 0, 1):
                click = b.t[k + step] - move * BIN  # as in beat_pace.py, so that ties at exactly 15 ms round alike
                after = np.clip(np.searchsorted(a.t, click), 1, len(a.t) - 1)
                good &= np.minimum(abs(click - a.t[after - 1]), abs(click - a.t[after])) > 0.015
            if good.sum() < 15:
                continue
            angle = 2 * np.pi * (t[good] - at[j[good]]) / x[j[good]]
            wave = np.stack([np.cos(angle), np.sin(angle)])
            wave -= wave.mean(1, keepdims=True)
            expected = np.einsum("ci,ij,cj->", wave, chance[np.ix_(good, good)], wave)
            total += (((wave @ e[good]) ** 2).sum() - expected) / u**2, ((wave @ wave.T) ** 2).sum() / u**4
    return total
