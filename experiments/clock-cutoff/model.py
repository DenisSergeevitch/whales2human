"""Timing rules for the simulated A. Positions and the score remain unchanged."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from statistics import median
from types import SimpleNamespace
from typing import NamedTuple
import numpy as np

HERE = Path(__file__).resolve().parent


def reader():
    path = HERE.parent/'heard-prefix/run.py'
    if sha256(path.read_bytes()).hexdigest() != '7c8319b26f0fbac2669bc983cba20be955fa16bef683fa11827b75d0e7cfd5f4':
        raise ValueError('Expected the verified #3515 reader')
    return SimpleNamespace(**run_path(str(path)))


class Clock(NamedTuple):
    trigger: np.ndarray   # A mark becoming available
    anchor: np.ndarray    # last beat assigned at that time
    period: np.ndarray

    def phase(self, u):
        j = self.trigger.searchsorted(u, side='right') - 1
        if j >= 0:
            age = u - self.anchor[j]
            if age < self.period[j]:
                return 2 * np.pi * age / self.period[j]
        return None


def fitted(a, mode):
    """As in #3811. Input marks are already assigned retrospective labels."""
    if mode == 'completed':
        return Clock(a.beats, a.beats, a.beat)
    if mode == 'marks':
        t = a.raw
        period = np.full(len(t), np.nan)
        if len(t) >= 8:
            period[7:] = np.median(np.lib.stride_tricks.sliding_window_view(np.diff(t), 7), axis=1)
        period[(period <= .2) | (period >= 2.5)] = np.nan
        return Clock(t, t, period)
    if mode not in ('beats', 'kept'):
        raise ValueError(mode)
    gaps = []
    period = np.full(len(a.beats), np.nan)
    for j, gap in enumerate(a.beat[:-1], 1):
        gaps = (gaps + [gap])[-7:] if np.isfinite(gap) else []
        if gaps:
            period[j] = median(gaps)
    mask = np.isin(a.beats, a.t) if mode == 'kept' else slice(None)
    return Clock(a.beats[mask], a.beats[mask], period[mask])


def terminal(h, t):
    """The last retained mark and last up to seven completed fitted steps."""
    k, n = h.follow(t)
    if len(k) < 3:
        return np.nan, np.nan
    past = []
    for j in range(len(k)-1, 0, -1):
        steps = int(n[j])
        if steps == 0:
            break
        gap = (t[k[j]] - t[k[j-1]]) / steps
        past += [gap] * min(steps, 7-len(past))
        if len(past) == 7:
            break
    return t[k[-1]], median(past) if past else np.nan


def prefix(h, t):
    # Nothing between consecutive assigned marks can change the fitted anchors.
    state = np.full((len(t), 2), np.nan)
    for j in range(3, len(t)):
        state[j] = terminal(h, t[:j+1])
    return Clock(t, state[:, 0], state[:, 1])


def pushed(h, b, others, size, who, rng, models):
    """Same random draws as heard.pushed. Separate the trigger from the anchor."""
    def true(w, m, error, course, seconds):
        factor = 1 + h.WRONG * error
        return (w.at[m] * np.array([factor, factor, 1]) +
                h.DRIFT * (60*w.age[m] + seconds) * np.array([np.cos(course), np.sin(course), 0]))

    eb, wb = rng.normal(), rng.uniform(0, 2*np.pi)
    senders = []
    for a in others:
        ea, wa, angle = rng.normal(), rng.uniform(0, 2*np.pi), rng.uniform(0, 2*np.pi)
        way = {}
        for m in a.at:
            if m in b.at:
                (d, start), (_, end) = (h.way(true(a,m,ea,wa,s), true(b,m,eb,wb,s))
                                        for s in (-30, 30))
                way[m] = (d, start, (end-start)/60)
        senders.append((models[a], way, angle))
    new = b.t.copy()
    offset = 0.
    for i, t in enumerate(b.t):
        m = int(t//60)
        new[i] = t + offset
        effects = []
        for clock, way, angle in senders:
            if m in way:
                d, delay, slope = way[m]
                phi = clock.phase(new[i] - delay - slope * (t - 60*m))
                if phi is not None:
                    effects.append((d, np.cos(phi-angle)))
        if effects:
            offset += size/1000 * (min(effects)[1] if who == 'nearest'
                                    else sum(v for _,v in effects))
    return new
