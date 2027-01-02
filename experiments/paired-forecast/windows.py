"""Use public S19A and S06 files in place. Return only calculated opportunities."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from io import StringIO
from pathlib import Path

import numpy as np

T = 1_000_000
TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
ORDER = '81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f'
LIMIT = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'


def verified(path, digest):
    data = Path(path).read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Input checksum mismatch for digest {digest[:10]}')
    return data.decode('utf-8-sig')


def rows(path, digest):
    return csv.DictReader(StringIO(verified(path, digest)))


def tick(x):
    return int(round(x*T))


def read_marks(source, links):
    linked = {int(r['line']) for r in rows(links, PAIRS) if r['table'] == 'S19A'}
    if not linked:
        raise ValueError('Missing cross-tag ledger')
    marks = defaultdict(list)
    for i, r in enumerate(rows(source, TABLE), 2):
        role = int(float(r['Focal'])) if r['Focal'] else -1
        x = Decimal(r['TsTo'])
        clicks = [tick(x)]
        n = int(float(r['nClicks']))
        for j in range(1, n):
            step = Decimal(r.get(f'ICI{j}') or '0')
            if not step.is_finite() or step <= 0:
                break
            x += step
            clicks.append(tick(x))
        flags = (role < 0, len(clicks) < n, i in linked)
        key = (r['REC'], r['Bout'])
        marks[r['Tag']].append((role, tuple(clicks), flags, key))
    return marks


def prepare(source, directory, tools, labels, all_files=False):
    sys.path.insert(0, str(tools.resolve()))
    import s06
    data = read_marks(source, tools/'coda-pairs.csv')
    order = verified(labels/'inputs.sha256', ORDER).splitlines()
    assert len(order) == 27
    deploy = {r['tag']: r for r in rows(labels/'deployments.csv', LIMIT)}
    plan = defaultdict(list)
    last, group = None, 0
    inventory = Counter()
    # One-based positions and breaks from s06-skipped-seconds.
    breaks = {17: 6432., 12: 16346.}
    for i, line in enumerate(order, 1):
        digest, name = line.split()
        key = s06.tag_of(name)
        day = datetime.strptime(key[2:4]+key[5:8], '%y%j').date()
        if last is None or (day-last).days > 1:
            group += 1
        else:
            assert day >= last
        last = day
        if not all_files and i in (7, 9, 16, 23, 26):
            inventory['unavailable'] += 1
            continue
        path = directory/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Wrong S06 input at manifest position {i}')
        inventory['verified'] += 1
        lo = float(deploy[key]['on_whale_s'] or 'nan')
        hi = float(deploy[key]['off_whale_s'] or 'nan')
        if not math.isfinite(lo) or not math.isfinite(hi):
            inventory['without bounds'] += 1
            continue
        ids = [tag for tag in data if tag[-4:] == key[-4:]]
        if len(ids) != 1 or not any(r == 1 for r, *_ in data[ids[0]]):
            inventory['no assigned B'] += 1
            if all_files:
                reason = ('no match' if not ids else
                          'multiple matches' if len(ids) > 1 else 'matched but no B')
                inventory[reason] += 1
            continue
        hi = min(hi, breaks.get(i, math.inf))
        plan[day].append((group, path, lo, hi, data[ids[0]]))
    return list(plan.values()), inventory


class Archive:
    def __init__(self, marks):
        self.b = sorted({t for r, clicks, *_ in marks if r == 1 for t in clicks})
        self.b0 = sorted({c[0] for r, c, *_ in marks if r == 1})
        self.onsets = set(self.b0)
        self.a = sorted({t for r, clicks, *_ in marks if r == 0 for t in clicks})
        self.a0 = sorted({c[0] for r, c, *_ in marks if r == 0})
        self.records = sorted((c[0], flags, key) for _, c, flags, key in marks)
        self.start = [x[0] for x in self.records]
        self.shared = set()
        self.earliest = {}
        for x in self.a:
            j = bisect_left(self.b, x-1000)
            if j < len(self.b) and self.b[j] <= x+1000:
                self.shared.add(x)
                self.earliest[x] = self.b[j]

    def outside(self, cutoff, onsets):
        seq = self.a0 if onsets else self.a
        return [s for s in seq[bisect_left(seq, cutoff-8*T):bisect_left(seq, cutoff)]
                if s not in self.shared or self.earliest[s] >= cutoff]

    def outcome(self, t):
        j = bisect_left(self.b, t)
        if j == len(self.b) or self.b[j] >= t+2_400_000:
            return 1
        u = self.b[j]
        return 0 if u >= t+800_000 and u in self.onsets else 2

    def checks(self, t):
        lo, mid, stop = (bisect_left(self.start, t+k*T) for k in (-8, 4, 12))
        follow = bisect_left(self.start, t+2_400_000) < stop
        groups = {r[2] for r in self.records[lo:stop]}
        flags = [any(row[1][k] for row in self.records[lo:mid]) for k in range(3)]
        flags.append(any(x in self.shared for x in
                         self.a[bisect_left(self.a, t-8*T):bisect_left(self.a, t+4*T)]))
        return follow and len(groups) == 1, tuple(flags)

    def features(self, t, stale=False):
        a = self.outside(t, False)
        a0 = self.outside(t, True)

        def count(s, left, right):
            return bisect_left(s, t+tick(right)) - bisect_left(s, t+tick(left))

        cue = count(a0, -2, -1) if stale else count(a0, -1.2, -.2)
        features = [int(cue > 0), int(count(self.b, -.8, 0) > 0)]
        edges = [-8, -3, -1.2, -.2, 0]
        for seq in (self.b, self.b0, a, a0):
            j = bisect_left(seq, t)
            features.append(min(8., (t-seq[j-1])/T) if j else 8.)
            features.extend(count(seq, l, r) for l, r in zip(edges, edges[1:]))
        return features

    def placebo(self, t):
        stale = self.outside(t, True)
        lead = self.outside(t+4*T, True)
        return (any(t-5_200_000 <= s < t-4_200_000 for s in stale),
                any(t+2_800_000 <= s < t+3_800_000 for s in lead))


class Motion:
    """Precompute the index limits on the integer microsecond clock."""
    def __init__(self, path):
        import s06
        mat = s06.loadmat(path, repair=('faults', 'end'), variable_names=('p', 'A', 'fs'))
        fs = float(np.ravel(mat['fs'])[0])
        self.depth = np.ravel(mat['p'])
        acc = np.asarray(mat['A'])
        self.time = np.rint(np.arange(len(acc)) * T / fs).astype(np.int64)
        assert len(self.depth) == len(acc) and np.all(np.diff(self.time) > 0)
        self.step = np.linalg.norm(np.diff(acc, axis=0), axis=1)
        self.end = len(acc) / fs
        self.valid = np.isfinite(self.depth) & np.all(np.isfinite(acc), axis=1)

    def window(self, t):
        """Times refer to the instrument. Shift the query when relabelling samples."""
        starts = np.searchsorted(self.time, t+np.arange(-8, 1)*T)
        if not self.valid[starts[0]:starts[-1]].all():
            return None, 'incomplete history'
        depth = [np.median(self.depth[l:r]) for l, r in zip(starts, starts[1:])]
        if min(depth) < 2:
            return None, 'shallow'
        activity = [self.step[l:r-1].mean() for l, r in zip(starts[-5:], starts[-4:])]
        x, y, z = np.searchsorted(self.time, t+np.array([-2_000_000, -1_400_000, 600_000]))
        initial = self.step[x:y-1].mean()
        observed = self.step[starts[-1]:z-1].mean()
        if not np.isfinite(observed):
            return None, 'unscored motion'
        return (depth[-4:] + activity + [initial], bool(observed > initial)), ''


@dataclass(frozen=True)
class Window:
    day: int
    second: int
    features: tuple
    moved: bool
    category: int
    stale: bool
    lead: bool
    continuity: bool
    clean: bool
    delayed: bool


def build(plan, index=0, shifts=(0,)):
    """Run one predeclared view rule. Always keep all scores from one date together."""
    windows = {s: [] for s in shifts}
    checks = Counter()
    for views in plan:
        day, path, lo, hi, marks = views[index]
        obs = Archive(marks)
        motion = Motion(path)
        lower = math.ceil(lo+12)
        upper = math.floor(min(hi, motion.end)-5)
        checks['integer grid'] += max(0, upper-lower+1)
        # A B onset b qualifies exactly at integer t in (b+1.2,b+8].
        seconds = sorted({t for u in obs.b0
                          for t in range((u+1_200_000)//T + 1, (u+8*T)//T + 1)
                          if lower <= t <= upper})
        checks['B history'] += len(seconds)
        for sec in seconds:
            t = sec*T
            features = obs.features(t)
            delayed = bool(obs.features(t, True)[0])
            stale, lead = obs.placebo(t)
            category = obs.outcome(t)
            history, flags = obs.checks(t)
            for shift in shifts:
                # The attachment interval is the common clock screen.
                data, reason = motion.window(t-shift)
                if reason:
                    if not shift:
                        checks[reason] += 1
                    continue
                v, moved = data
                if not shift:
                    for flag, name in zip(flags, ('unknown', 'short', 'linked', 'shared')):
                        checks[name] += int(flag)
                row = Window(day, sec, tuple(features + v), moved, category, stale,
                             lead, history, not any(flags), delayed)
                windows[shift].append(row)
    return windows, checks
