"""T-4091. Measure movement using only tag-frame acceleration and pressure."""

from collections import Counter
from dataclasses import dataclass, replace
from math import ceil, log1p

import numpy as np
from scipy.io import loadmat

from cohort import END, Event, checked, contrast, flags, mat, pair_gap

TAPER = .5 - .5 * np.cos(2 * np.pi * np.arange(80) / 80)


def sensors(directory):
    result = {}
    for tag, end in END.items():
        data = loadmat(checked(directory, mat(tag)), variable_names=["A", "p", "fs"])
        if data["fs"].item() != 10:
            raise ValueError(f"{tag}: expected 10 Hz")
        acc, depth = data["A"], data["p"].ravel()
        if len(acc) < end * 10 or acc.shape != (len(depth), 3):
            raise ValueError(f"{tag}: incomplete recording")
        result[tag] = np.column_stack((acc, depth))[:end * 10]
    return result


def movement(samples):
    """Entropy of summed axis powers and log mean square acceleration."""
    if samples.shape != (80, 3) or not np.isfinite(samples).all():
        return np.nan, np.nan
    x = samples - samples.mean(axis=0)
    fourier = np.fft.rfft(x * TAPER[:, None], axis=0)[1:17]
    power = (np.abs(fourier) ** 2).sum(axis=1)
    if not power.sum() > 0:
        return np.nan, np.nan
    shares = power[power > 0] / power.sum()
    return -shares @ np.log(shares) / np.log(16), np.log((x * x).sum(axis=1).mean())


def counts(stream, cutoff):
    recent = [r for r in stream if cutoff - 60 <= r.first < cutoff]
    return log1p(len(recent)), log1p(sum(r.focal for r in recent))


def history(raw, stop, stream, until):
    vector = []
    for end in (stop - 80, stop):
        part = raw[end - 80:end]
        vector.extend((*movement(part[:, :3]), part[:, 3].mean()))
    return (*vector, *counts(stream, until))


def truncate(stream, cutoff):
    """Remove future starts, then add a focal start exactly at the boundary."""
    return [r for r in stream if r.first < cutoff] + [
        replace(stream[0], line=-1, clicks=(cutoff,), focal=1, pulse=3.0)]


def check_history(raw, stop, stream, until, actual):
    # Keep MATLAB column order. Restacking can change reduction rounding.
    altered = raw.copy(order="K")
    altered[stop:] = 12345.
    np.testing.assert_equal(altered[stop-160:stop], raw[stop-160:stop])
    again = history(altered, stop, truncate(stream, until), until)
    np.testing.assert_equal(again[-2:], actual[-2:])
    np.testing.assert_allclose(again[:-2], actual[:-2], rtol=0, atol=1e-12)


def check_flags(event, streams):
    # Rebuild history-dependent screens. Hold the archived linkage fixed.
    a, b = event.a, event.b
    limited = {m.tag: truncate(streams[m.tag], m.last + .25) for m in (a, b)}
    if flags(a, b, limited) != (False, event.strict, event.isolated):
        raise AssertionError("Credit or competition used a future start")


def acoustic(gaps):
    g = np.asarray(gaps)
    return (len(g) + 1, g.mean(), g.std() / g.mean(), pair_gap(g) / g.mean(),
            g[0] / g.mean(), g[-1] / g.mean(), abs(g[0] - g[1]) / (g[0] + g[1]))


@dataclass(frozen=True)
class Case:
    event: Event
    baseline: tuple
    cue: float
    y: float

    @property
    def day(self):
        return self.event.day


def measure(events, streams, data, shift=0.0, backward=False):
    rows, missing = [], Counter()
    for e in events:
        a, b = e.a, e.b
        check_flags(e, streams)
        at = a.first - (9 if backward else 1)
        bt = b.first - 9 if backward else e.issue + shift
        i, j = ceil(at * 10), ceil(bt * 10)
        ua = a.first - (9 if backward else 0)
        ub = b.first - (9 if backward else 0)
        ha = history(data[a.tag], i, streams[a.tag], ua)
        hb = history(data[b.tag], j, streams[b.tag], ub)
        check_history(data[a.tag], i, streams[a.tag], ua, ha)
        check_history(data[b.tag], j, streams[b.tag], ub, hb)
        x = (*hb, *ha, abs(ha[5] - hb[5]), *acoustic(a.gaps))
        cue = contrast(a.gaps)
        y = movement(data[b.tag][j:j + 80, :3])[0]
        if not np.isfinite((*x, cue, y)).all():
            reason = "history" if not np.isfinite((*x, cue)).all() else "follow-up"
            missing[e.day, cue < -.4, reason] += 1
        else:
            rows.append(Case(e, x, cue, y))
    print(f"shift={shift:+.1f} backward={backward} prefix checks {len(events)}, "
          f"missing (day,C<-.4,reason) {dict(missing)}")
    return rows
