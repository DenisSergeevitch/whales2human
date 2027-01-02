"""Post-review checks. A gap is a property of the list. A return uses later data."""

from collections import Counter
import json

import numpy as np

from departure import frame
from tags import US, days
from windows import combine, cost

# T-2438, experiments/click-gaps/README.md, interior dives in local tag seconds.
MISSING_DIVES = {
    "sw14_119b": ((9653, 13086), (13650, 17300)),
    "sw15_078c": ((27720, 30156),),
}


def intersects(times, start, end):
    return (times - 185 * US < end * US) & (times - 5 * US >= start * US)


def affected(name, times):
    """Does (T−185,T−5] intersect a registered interval on A? T is in A microseconds."""
    result = np.zeros(len(times), dtype=bool)
    for start, end in MISSING_DIVES.get(name, ()):
        result |= intersects(times, start, end)
    return result


class Gaps:
    """Index open spaces between marks by the corresponding range of B starts on A time."""

    def __init__(self, a, seconds):
        self.tag = a
        self.edges = np.r_[a.start * US, a.t, a.stop * US]
        self.idx = np.flatnonzero(np.diff(self.edges) > seconds * US)
        # For consecutive p, q a cutoff must be in [p+L, q) and in [T−155,T−5].
        self.lo = self.edges[self.idx] + (seconds + 5) * US
        self.hi = self.edges[self.idx + 1] + 155 * US

    def indices(self, times):
        return self.hi.searchsorted(times, "right"), self.lo.searchsorted(times, "right")

    def fits(self, times):
        first, stop = self.indices(times)
        return first < stop

    def counts(self, times, totals=None):
        """Count each start once per condition, even when several gaps can warn of it."""
        if totals is None:
            totals = Counter()
        for low, high in zip(*self.indices(times), strict=True):
            if low == high:
                continue
            flags = {"possible"}
            totals["witnesses"] += int(high - low)
            for i in self.idx[low:high]:
                p, q = self.edges[i : i + 2]
                z = self.tag.z[p // US : q // US + 1]
                if i == 0 or i == len(self.tag.t):
                    if i == 0:
                        flags.add("left_edge")
                    if i == len(self.tag.t):
                        flags.add("right_edge")
                        if np.any(z < 100):
                            flags.add("shallow_by_edge")
                        span = int(q - p)
                        totals["shortest_right_us"] = min(
                            totals.get("shortest_right_us", span), span
                        )
                    continue
                flags.add("bracketed")
                span = int(q - p)
                totals["shortest_bracket_us"] = min(totals.get("shortest_bracket_us", span), span)
                if z[-1] >= 100:
                    flags.add("next_deep")
                if np.any(z < 100):
                    flags.add("crossing")
                if not np.isfinite(z).all():
                    flags.add("has_missing")
                    continue
                for depth, key in ((80, "same_80m"), (100, "same_spell"), (120, "same_120m")):
                    if np.all(z >= depth):
                        flags.add(key)
            totals.update(flags)
        return totals


def background(a, b):
    """All eligible integer B seconds expressed on the A clock, excluding incomplete windows."""
    offset = a.offset - b.offset
    s = np.arange(300, len(b.z))
    t = s * US - offset
    anchors = s[frame(a, b, offset, t, s, 120)]
    paired = anchors.searchsorted(s - 610) < anchors.searchsorted(s - 23, "right")
    full = (t - 185 * US >= a.start * US) & (t - 5 * US < a.stop * US)
    return t[paired & full & (b.z[s] >= 100)]


def retained_cost(a, times):
    """One list of paid marks can serve several local rises."""
    slots = [(t - 155 * US, t - 5 * US) for t in times.tolist()]
    return [v for v, _ in cost(a.t.tolist(), slots, 30 * US)]


def measure(root):
    labels = json.loads((root / "departure-private.json").read_text())
    counts = {k: Counter(same_spell=0, same_80m=0, same_120m=0, left_edge=0) for k in (10, 30)}
    curves = {"terminal10": [], "local": []}
    streams = {}
    for _, _, _, group in days(root):
        x, y = group[:2]
        if not (x.original and y.original):
            continue
        for a, b in ((x, y), (y, x)):
            starts = labels.pop(a.name)
            dives = MISSING_DIVES.get(a.name, ())
            for start, end in dives:
                assert not np.any((a.t > start * US) & (a.t < end * US))
            gaps = Gaps(a, 30)
            row = {}
            for key, parts in curves.items():
                t = np.array(starts[key], dtype=np.int64) * US - (a.offset - b.offset)
                assert np.all(t - 185 * US >= a.start * US) and np.all(t - 5 * US < a.stop * US)
                drop = affected(a.name, t)
                possible = gaps.fits(t)
                # Only freely feasible targets can be removed by shifting the old cost curve.
                assert possible[drop].all()
                parts.append(retained_cost(a, t[~drop]))
                row[key] = dict(n=len(t), fit=int(possible.sum()), excluded=int(drop.sum()))
                if dives:
                    row[key]["by_dive"] = [int(intersects(t, lo, hi).sum()) for lo, hi in dives]
                if key == "terminal10":
                    gaps.counts(t, counts[30])
                    Gaps(a, 10).counts(t, counts[10])
                    seconds = background(a, b)
                    assert np.isin(t, seconds).all()
                    hit = gaps.fits(seconds)
                    keep = ~affected(a.name, seconds)
                    row["seconds"] = dict(
                        n=len(seconds),
                        fit=int(hit.sum()),
                        kept=int(keep.sum()),
                        kept_fit=int((hit & keep).sum()),
                    )
            streams[a.name] = row
    assert not labels and len(streams) == 14
    retained = {key: [price for price, _ in combine(parts)] for key, parts in curves.items()}
    return dict(gaps=counts, streams=streams, retained=retained)


def run(root):
    (root / "interruptions.json").write_text(
        json.dumps(measure(root), indent=1, sort_keys=True) + "\n"
    )
