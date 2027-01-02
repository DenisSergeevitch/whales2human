"""Form issues first. The follow-up function is the only step that needs B's next row."""

import math
from bisect import bisect_left, bisect_right
from collections import Counter, namedtuple
from dataclasses import dataclass

import numpy as np

from read_inputs import GROUPS, MIN

Issue = namedtuple("Issue", "group a b t u e r early x pre y0 quiet straight copies")
Case = namedtuple("Case", "issue y level")
B_ONLY = 21
NO_A_MOTION = B_ONLY + 8


@dataclass
class Screen:
    """Precompute searches, never use a future row for an issue."""
    db: dict
    tags: list

    def __post_init__(self):
        self.ends = {k: [m.start + MIN for m in self.db[k].minutes] for k in self.tags}
        all_rows = [m for k in self.tags for m in self.db[k].minutes]
        self.stop = min((m.start + MIN for m in all_rows if not m.base), default=math.inf)
        self.sonar = sorted(m.start + MIN for m in all_rows if m.sonar)
        self.bad = sorted(m.start for m in all_rows if m.sonar or not m.base)

    def history(self, k, until, n):
        j = bisect_right(self.ends[k], until)
        if j < n or until - self.ends[k][j-1] >= MIN:
            return []
        rows = self.db[k].minutes[j-n:j]
        for i, m in enumerate(rows):
            if (m.start != rows[0].start + i*MIN or not m.wear or m.odba <= 0
                    or not all(map(math.isfinite, (m.depth, m.pitch, m.heading, m.odba)))):
                return []
        return rows


def turn(m, prev):
    return (m.heading - prev.heading + 180) % 360 - 180


def motion(rows):
    x = []
    for values in ([m.depth for m in rows], [m.pitch for m in rows],
                   [math.log(m.odba) for m in rows]):
        v = values[-1]
        x.extend((v, v - values[-2], v - values[0], sum(values) / 5))
    changes = [turn(m, p) for p, m in zip(rows, rows[1:])]
    return x + [changes[-1], abs(changes[-1]), sum(map(abs, changes)) / 4]


def activity(tag, cutoff):
    x = []
    for length in (MIN, 5*MIN):
        low = cutoff - length
        count = sum(low < end <= cutoff for _, end in tag.buzz)
        used, front = 0, low
        for start, end in tag.rc:
            if start >= cutoff:
                break
            if end > front:
                used += min(end, cutoff) - max(front, start)
                front = end
        x.extend((count, used / 1000))
    return x


def triplets(marks, r):
    window = marks[marks.searchsorted(r):marks.searchsorted(r+3000)]
    gaps = np.diff(window)
    ok = (gaps > 250) & (gaps <= 2000)
    return [window[i:i+3] for i in np.flatnonzero(ok[1:] & ok[:-1])]


def copied(triples, marks, t):
    if not len(marks):
        return "missing"
    for a in triples:
        first = marks.searchsorted(a[0]-15000)
        last = min(marks.searchsorted(a[0]+15000, "right"), marks.searchsorted(t, "right")-2)
        for i in range(first, last):
            if (abs(marks[i+1] - marks[i] - (a[1] - a[0])) <= 10
                    and abs(marks[i+2] - marks[i] - (a[2] - a[0])) <= 10):
                return "match"
    return "clear"


def issue(screen, a, b, t, buffer=15000, check=True):
    """Return one decision or its first reason for abstention."""
    A, B = screen.db[a], screen.db[b]
    c = t - buffer
    rb = screen.history(b, t, 8)
    if not rb:
        return "B history"
    ra = screen.history(a, c, 5)
    if A.audit:
        start, stop, son = A.audit
        if not (start <= c - 5*MIN and c <= stop and t < son):
            return "A history"
    elif not ra:
        return "A history"
    u = ra[-1].start + MIN if ra else c
    if any(m.depth < 100 or abs(m.pitch) > 60 for m in ra[-1:] + rb[-1:]):
        return "depth/pitch"
    if screen.stop <= t:
        return "post-baseline"
    if bisect_left(screen.sonar, t-60*MIN) < bisect_right(screen.sonar, t):
        return "sonar"

    def selected(end):
        return c - 80000 < end <= c - 20000

    window = [(end, start) for start, end in A.buzz if selected(end)]
    if not window:
        return "no index buzz"
    e, s = max(window)
    if s < u - 5*MIN:
        return "buzz outside history"
    if any(e <= x < e+20000 for x, _ in A.buzz):
        return "next buzz"
    if any(y <= t and abs(x-s) <= 1000 and abs(y-e) <= 1000 for x, y in B.buzz):
        return "matched buzz"
    r = next((x for x, y in A.rc if e <= x <= e+17000 and y >= x+3000), None)
    if r is None:
        return "no sustained RC"
    early = int(r <= e+7000)
    triples = triplets(A.clicks, r)
    if check and not triples:
        return "no triplet early" if early else "no triplet later"

    shared = activity(A, c) + [(t-e)/1000, (e-s)/1000, len(window),
                               sum(selected(y) for _, y in B.buzz)]
    hour = (t / 1000 % 86400) * (2*math.pi/86400)
    def features(rows, until):
        x = motion(rows) + activity(B, until) + [math.sin(hour), math.cos(hour)]
        x += shared
        if ra:
            x += motion(ra) + [abs(turn(ra[-1], rows[-1])), abs(ra[-1].depth - rows[-1].depth)]
        return x

    return Issue(screen.tags[0][:3], a, b, t, u, e, r, early, features(rb[-5:], t),
                 features(rb[:5], t-3*MIN), abs(turn(rb[-3], rb[-4])),
                 not any(t-2*MIN < y <= t for _, y in B.buzz),
                 abs(turn(rb[-1], rb[-2])) <= 30, copied(triples, B.clicks, t))


def followup(screen, q):
    """Access the next B minute only after the history has been fixed."""
    t = q.t
    tag = screen.db[q.b]
    j = bisect_right(screen.ends[q.b], t)
    if j == len(tag.minutes) or tag.minutes[j].start != t:
        return "missing"
    m = tag.minutes[j]
    if not m.wear or not math.isfinite(m.heading):
        return "invalid"
    if bisect_right(screen.bad, t-MIN) < bisect_left(screen.bad, t+MIN):
        return "exposure"
    audit = screen.db[q.a].audit
    if audit and t+MIN > audit[2]:
        return "exposure"
    return Case(q, abs(turn(m, tag.minutes[j-1])), abs(m.pitch) <= 60)


def enumerate_cases(db, buffer=15000, check=True):
    counts, cases, issued = {}, [], []
    for group in GROUPS:
        tags = group.split()
        screen = Screen(db, tags)
        for a, b in zip(tags, tags[1:] + tags[:1]):
            if b == "241b":
                continue
            counter = counts[a] = Counter()
            for t in screen.ends[b]:
                counter["boundaries"] += 1
                q = issue(screen, a, b, t, buffer, check)
                if isinstance(q, str):
                    counter[q] += 1
                    continue
                issued.append(q)
                label = "early" if q.early else "later"
                counter[f"issued {label}"] += 1
                case = followup(screen, q)
                if isinstance(case, str):
                    counter[f"lost {case} {label}"] += 1
                else:
                    counter[f"scored {label}"] += 1
                    cases.append(case)
    return cases, issued, counts
