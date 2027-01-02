"""Past-only challenge to the retrospective comparison. Called by score.py."""
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np


class Track:
    def __init__(self, t, z):
        self.t, self.z = t, z
        self.starts = t[np.r_[True, np.diff(t) >= 480]]
        fast = np.diff(t) < .1
        edges = np.flatnonzero(np.diff(np.r_[False, fast, False]))
        first, last = edges[::2], edges[1::2]
        keep = last - first >= 10
        first, last = first[keep], last[keep]
        self.tenth = t[first+10]
        # At five seconds of age even a possible continuation is resolved.
        split = t[first[1:]] - t[last[:-1]] > 1
        self.onsets = t[first[np.r_[True, split]]] if len(first) else t[:0]
        self.ends = t[last[np.r_[split, True]]] if len(last) else t[:0]

    def depth(self, t):
        i = np.searchsorted(self.t, t) - 1
        return np.where((i >= 0) & (self.t[i] >= t-10), self.z[i], np.nan)

    def history(self, t):
        i = np.searchsorted(self.starts, t) - 1
        return np.where(i >= 0, self.starts[i], np.nan)

    def truncated(self, g):
        # Replace the future by a mark right at the decision time.
        i = np.searchsorted(self.t, g)
        return Track(np.r_[self.t[:i], g], np.r_[self.z[:i], 0.])


def features(a, b, g, delay):
    ha, hb = a.history(g-5), b.history(g)
    x, y = a.depth(g-5), b.depth(g)
    v = np.column_stack((y, y-b.depth(g-60), y-b.depth(g-20), x))
    flag = np.searchsorted(b.tenth, g) > np.searchsorted(b.tenth, g-60)
    valid = ((g-5-ha >= 60) & (g-hb >= 60) & (x >= 200) & (y >= 200)
             & (abs(x-y) >= 30) & np.isfinite(v).all(axis=1))
    ends = a.ends
    last = np.searchsorted(ends, g-5-delay, side="right")-1
    cue = ((last >= 0) & (ends[last] > g-10-delay) & (ends[last] >= ha)
           if len(ends) else np.zeros(len(g), dtype=bool))
    return v, np.column_stack((ha, hb, np.sign(x-y), flag, valid, cue))


@dataclass(frozen=True, order=True)
class Decision:
    g: float
    sender: str
    hunt: float
    sign: float
    past: float
    prediction: float
    observed: float
    cell: tuple
    features: tuple
    cue: bool

    def gain(self):
        error = self.sign * (self.observed - self.prediction)
        return error**2 - (error-2)**2


def check_history(a, b, g, delay, v, keys, change):
    """Replace both futures at issue, including marks right on the boundary."""
    now = g[-1]
    b = b.truncated(now)
    w, k = features(a.truncated(now), b, g, delay)
    np.testing.assert_array_equal(w, v[:len(g)])
    np.testing.assert_array_equal(k, keys[:len(g)])
    done = g+60 <= now
    np.testing.assert_array_equal(b.depth(g[done]+60)-w[done, 0], change[:len(g)][done])


def candidates(a, b, sender, delay, counts):
    start = max(a.t[0], b.t[0])+70
    stop = min(a.t[-1], b.t[-1])
    g = np.arange(start, stop+5, 5)
    g = g[g <= stop]
    v, keys = features(a, b, g, delay)
    counts["grid"] += len(g)
    counts["cue"] += int(keys[:, 5].sum())
    counts["screened_out"] += int(((keys[:, 5] == 1) & (keys[:, 4] == 0)).sum())
    change = b.depth(g+60)-v[:, 0]  # revealed only after a minute
    pool = defaultdict(list)
    for i in np.flatnonzero(keys[:, 4]):
        ha, hb, side, flag, _, cue = keys[i]
        previous = pool[ha, hb, side, flag]
        if cue:
            check_history(a, b, g[:i+1], delay, v, keys, change)
        if cue or delay == 0:
            ids = [j for j in previous if g[j]+60 <= g[i] and np.isfinite(change[j])]
            if len(ids) < 5:
                counts["under_five"] += int(cue)
            else:
                distance = np.abs(v[ids]-v[i]).sum(axis=1)
                order = np.lexsort((-g[ids], distance))
                nearest = np.array(ids)[order[:5]]
                yield Decision(g[i], sender, hb, side, side*v[i, 1],
                               change[nearest].mean(), change[i],
                               (sender, ha, hb, side, flag), tuple(v[i]), bool(cue))
        previous.append(i)


def nearby(candidates, taken, scored):
    """Post hoc. No control can reuse an issued minute or another control."""
    busy = [d.g for d in taken]
    controls = defaultdict(list)
    for d in candidates:
        if not d.cue and np.isfinite(d.observed):
            controls[d.cell].append(d)
    paired = []
    for i, d in scored:
        def distance(c):
            gap = sum(abs(x-y) for x, y in zip(c.features, d.features))
            return gap+abs(c.prediction-d.prediction), abs(c.g-d.g), c.g

        valid = (c for c in controls[d.cell] if abs(c.g-d.g) <= 300
                 and all(abs(c.g-t) >= 60 for t in busy))
        c = min(valid, key=distance, default=None)
        if c is not None:
            busy.append(c.g)
            paired.append((i, d.hunt, d.gain(), c.gain()))
    print("  matched", len(paired), "unmatched", len(scored)-len(paired))
    if not paired:
        return
    _, hunt, actual, placebo = np.array(paired).T
    delta = actual-placebo
    print(f"  immediate={actual.mean():+.5f} nearby={placebo.mean():+.5f} "
          f"difference={delta.mean():+.5f} m^2")
    print("  omit each history (n:difference)", *(
        f"{sum(hunt == h)}:{delta[hunt != h].mean():+.5f}"
        for h in np.unique(hunt) if np.any(hunt != h)))
    print("  issue:immediate:nearby", *(f"{i}:{a:+.3f}:{b:+.3f}" for i, _, a, b in paired))


def before(tracks, recipient, scored):
    """The earlier minute must end strictly before the listed A run starts."""
    b = tracks[recipient]
    totals = Counter()
    gains = defaultdict(list)
    for _, d in scored:
        a = tracks[d.sender]
        onset = a.onsets[np.searchsorted(a.ends, d.g-5, side="right")-1]
        times = d.g - np.array([120., 60.])
        z = b.depth(times)
        if onset <= times[1]:
            totals["overlap"] += 1
        elif not np.all(b.history(times) == d.hunt) or not np.isfinite(z).all():
            totals["missing"] += 1
        else:
            gains[d.sign*(z[1]-z[0]) > 0].append(d.gain())
    print("  before onset: overlap", totals["overlap"], "missing", totals["missing"])
    for direction in (True, False):
        values = gains[direction]
        print("  already toward" if direction else "  away or level", len(values),
              f"gain={np.mean(values):+.5f} m^2" if values else "unresolved")


def report(tracks, b, delay, diagnostic):
    senders = [tag for tag in tracks if tag != b]
    counts = Counter()
    all_ticks = [d for a in senders
                 for d in candidates(tracks[a], tracks[b], a, delay, counts)]
    choices = sorted(d for d in all_ticks if d.cue)
    taken = []
    for d in choices:
        if not taken or d.g >= taken[-1].g+60:
            taken.append(d)
    scored = [(i, d) for i, d in enumerate(taken, 1) if np.isfinite(d.observed)]
    print(b, f"delay={delay}", *(f"{k}={counts[k]}" for k in
          ("grid", "cue", "screened_out", "under_five")), f"supported={len(choices)}",
          f"overlap={len(choices)-len(taken)} issued={len(taken)}",
          f"missing={len(taken)-len(scored)} scored={len(scored)}")
    if not scored:
        return
    error = np.array([d.sign*(d.observed-d.prediction) for _, d in scored])
    gains = error**2 - (error-2)**2
    hunt = np.array([d.hunt for _, d in scored])
    unique = np.unique(hunt)
    print(f"  prior toward={np.mean([d.past for _, d in scored]):+.5f} m "
          f"next toward={np.mean([d.sign*d.observed for _, d in scored]):+.5f} m "
          f"baseline MSE={np.mean(error**2):.5f} adjusted MSE={np.mean((error-2)**2):.5f} "
          f"gain={gains.mean():+.5f} m^2")
    print("  omitted histories in order (n:gain)", *(
        f"{sum(hunt == h)}:{gains[hunt != h].mean():+.5f}" for h in unique if len(unique)>1))
    print("  losses or ties by issue number",
          *(i for (i, _), gain in zip(scored, gains) if gain <= 0))
    worst = scored[gains.argmin()]
    print(f"  largest loss #{worst[0]} A={worst[1].sender} "
          f"signed forecast error (actual minus baseline)={error.min():+.5f} m")
    if not delay and diagnostic:
        nearby(all_ticks, taken, scored)
        before(tracks, b, scored)


def forecast(data, groups):
    for offsets in groups.values():
        tracks = {name: Track(data[name][0]+offset, data[name][1])
                  for name, offset in offsets.items()}
        for b in tracks:
            selected = b in {"sw03_253a", "sw18_140a"}
            print("Original recipient" if selected else "Selection challenge")
            for lag in (0, 120):
                report(tracks, b, lag, selected)
