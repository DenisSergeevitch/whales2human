"""Most exterior pulses matchable when the inter-station delay varies at every step."""

import numpy as np
from continuity import outside


def ending(clock, core, peaks, bound, e):
    """Best chain ending at each possible last pulse. The suffix from index core is mandatory."""
    q = (1400 + 10) * (1400 + 15) / ((1400 - 10) * (1400 - 15))
    last = np.empty(0)
    times = np.empty(0)
    score = np.empty(0, dtype=int)
    for i, x in enumerate(clock):
        left, right = peaks.searchsorted((x - bound - 1e-10, x + bound + 1e-10))
        t = peaks[left:right]
        p = x - last
        delta = t[:, None] - times
        valid = (
            (delta > 0)
            & (delta >= (p - 2 * e) / q - 2 * e - 1e-10)
            & (delta <= (p + 2 * e) * q + 2 * e + 1e-10)
        )
        # A predecessor must have traversed every mandatory layer encountered so far.
        initial = 0 if i <= core else -100000
        best = 1 + np.where(valid, score, -100000).max(axis=1, initial=initial)
        if i >= core:
            last, times, score = np.full(t.shape, x), t, best
        else:
            last = np.r_[last, np.full(t.shape, x)]
            times = np.r_[times, t]
            score = np.r_[score, best]
    return times, score


def either_side(pre, core, post, peaks, limit, error):
    e = error / 1000
    t, left = ending(np.r_[pre, core], len(pre), peaks, limit + 2 * e, e)
    u, right = ending(-np.r_[core[-1], post][::-1], len(post), -peaks[::-1], limit + 2 * e, e)
    assert np.array_equal(t, -u[::-1])
    # Last pulse belongs to both problems. Subtract it and the other mandatory marks.
    return t, left + right[::-1] - 1 - len(core)


def extremes(tracks, peaks, limit, error):
    a, b = [either_side(*seq, peaks, limit, error) for seq in tracks]
    score = a[1][:, None] + b[1]
    nonnegative = a[0][:, None] <= b[0]
    return tuple(max(-1, score[mask].max(initial=-1)) for mask in (~nonnegative, nonnegative))


def account(c, peaks, limit, companion_end):
    parts = []
    for path, packet in [(c.a, c.a.marks), (c.b, c.b.marks + (c.target,))]:
        ext = outside(path, packet, c.rec.marks)
        x = np.array([m.time for m in packet])
        parts.append((ext[ext < x[0]], x, ext[ext > x[-1]]))
    all_times = np.concatenate([t for track in parts for t in track])
    n = len(all_times) - 9
    rows = {"exterior": n}
    for delta in [0, 7.311, -7.311, 17.073, -17.073, 29.917, -29.917]:
        if all_times.min() + delta < limit + 0.1 or all_times.max() + delta > companion_end - limit - 0.038:
            continue
        for e in (0.25, 1, 3):
            neg, pos = extremes(parts, peaks - delta, limit, e)
            k = f"drift_{e}"
            if not delta:
                rows.update({k + "_negative": neg, k + "_nonnegative": pos})
            else:
                for suffix, value in [
                    ("_trials", 1),
                    ("_complete", max(neg, pos) == n),
                    ("_core", max(neg, pos) >= 0),
                ]:
                    rows[k + suffix] = rows.get(k + suffix, 0) + int(value)
    return rows


def verify():
    """Brute-force tiny cases, allowing gaps only outside the four required events."""
    from itertools import product

    rng = np.random.default_rng(3027)
    for _ in range(100):
        x = np.arange(7) * 0.55
        peaks = np.sort(np.r_[x + rng.normal(0, 0.014, len(x)), rng.uniform(-0.2, 3.5, 6)])
        t, counts = either_side(x[:2], x[2:6], x[6:], peaks, 0.18, 3)
        raw = [-1] * len(t)
        q = 1410 * 1415 / (1390 * 1385)
        choices = [
            list(peaks[abs(peaks - v) <= 0.186]) + ([None] if i not in range(2, 6) else [])
            for i, v in enumerate(x)
        ]
        for match in product(*choices):
            keep = [i for i, v in enumerate(match) if v is not None]
            p, u = np.diff(x[keep]), np.diff([match[i] for i in keep])
            if np.all((u > 0) & (u >= (p - 0.006) / q - 0.006) & (u <= (p + 0.006) * q + 0.006)):
                k = list(t).index(match[5])
                raw[k] = max(raw[k], len(keep) - 4)
        assert np.array_equal(np.maximum(-1, counts), raw)
    print("Checked all assignments in 100 small drift problems")
