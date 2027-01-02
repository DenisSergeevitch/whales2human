"""What W01 (discoveries/closing.md) says about one row of clicks, and in how many ways a row can be read. All times in seconds."""
from statistics import median
import numpy as np

LONG, WAIT = .100, 9                              # W01: s of the gap that foretells the end; click from which it counts
SILENCE = .6                                      # s without a click end a row
HOLE = 1.6                                        # a hole: a gap so many times as wide as the pace before it and as the pace after it


def opening(g):
    """W01, steps 1 to 3: the pace of the first gaps, or None"""
    q = [float(x) for x in g[:8]]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7: return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def forecast(t):
    """(word, number of the gap that makes the forecast, clicks left after it)"""
    g = np.diff(t)
    if opening(g) is None: return "not eligible", None, None
    k = next((i + 1 for i in range(WAIT - 2, len(g)) if g[i] >= LONG), None)
    if k is None: return "no forecast", None, None
    return "right" if len(g) - k <= 2 else "wrong", k, len(g) - k


def filled(t):
    """The row with unheard clicks put into every hole. A hole: a gap 1.6 times as wide or more as the pace before it and as the pace after it, so the row comes back to a quick pace.
    The pace on either side: the lower middle one of the four gaps next to it (of two or three where there are no more, and no hole where there is only one)."""
    t = [float(x) for x in t]
    while True:
        g = np.diff(t)
        for k in range(2, len(g) - 2):
            a, b = (sorted(x)[(len(x) - 1) // 2] for x in (g[max(0, k - 4):k], g[k + 1:k + 5]))
            if g[k] >= HOLE * max(a, b): n = max(2, round(2 * g[k] / (a + b))); t[k + 1:k + 1] = [t[k] + g[k] * j / n for j in range(1, n)]; break
        else: return np.array(t)


def readings(t, H=()):
    """The row as read, with its holes filled, and with one unseen click in every set of the first three gaps in which a louder arrival could hide one (H from ear.hidden)"""
    o = [np.asarray(t), filled(t)]; H = [h[0] for h in H if h][:3]
    for m in range(1, 1 << len(H)):
        r = np.sort(np.r_[t, [u for q, u in enumerate(H) if m >> q & 1]]); o += [r, filled(r)]
    return o


def judge(t, H=()):
    """(one word if all readings agree, else open; the words of all readings; word, gap of the forecast and clicks left of the row as read)"""
    if len(t) < WAIT: return "not eligible", ["not eligible"], "not eligible", None, None
    V = [forecast(r) for r in readings(t, H)]; w, k, left = V[0]; every = sorted({v[0] for v in V})
    return w if len(every) == 1 else "open", every, w, k, left


# the same call as a microphone hears it
def heard(A, first):
    """every arrival from the first click of the call on, up to the first silence. A: time and level of the arrivals"""
    t = [a for a, _ in A if a >= first - 5e-4]; n = next((i + 1 for i in range(len(t) - 1) if t[i + 1] - t[i] > SILENCE), len(t)); return np.array(t[:n])


def clean(A, D, near=.020, louder=3., slack=.00175):
    """the arrivals without copies: none within 20 ms after one that is 3 dB louder, none at the delay D of the echo off the surface after a louder one"""
    a = np.array(A); keep = np.ones(len(a), bool)
    for i in range(len(a)):
        d = a[i, 0] - a[:, 0]; ground = (d > 0) & (d <= near) & (a[:, 1] >= a[i, 1] + louder); surface = (np.abs(d - D) <= slack) & (a[:, 1] > a[i, 1] + 1) if D > 0 else np.zeros(len(a), bool)
        keep[i] = not (ground | surface).any()
    return [tuple(x) for x in a[keep]]
