"""Forward follow-up of AEON pace tracks. All thresholds are in plan.md."""
import csv
import hashlib
import itertools as it
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# (panel, pace table prefix, station)
FILES = {
    '2022': ('earlier', 'sides-', 'aeon1'),
    '2023': ('later', '', 'aeon1-nec'),
    '2024': ('later', 'last-', 'aeon1-nec'),
    'georges2022': ('inside', 'inner-', 'aeon2'),
    'georges2023': ('inside', 'sides-', 'aeon2-ecs'),
    'georges2024': ('inside', 'inner-', 'aeon2-ecs'),
    'jordan2023': ('inside', 'inner-', 'aeon4-job'),
    'wilkinson2024': ('inside', 'inner-', 'aeon5-wib'),
    'basin2023': ('inside', 'inner-', 'aeon3-geb'),
}


def verify():
    pins = (HERE / 'tables.sha256').read_text().splitlines()
    assert len(pins) == 13
    for pair in pins:
        digest, name = pair.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name


def rows(name):
    with (ROOT / name).open(newline='') as f:
        yield from csv.DictReader(f)


def clear(peaks):
    band = [(p, h) for p, h in peaks if type(p)("4.3") < p < 9]
    if band and band[0][1] >= 12 and (len(band) == 1 or band[0][1] >= 2 * band[1][1]):
        return band[0]
    return None


@dataclass(frozen=True)
class Track:
    line: int
    num: int
    start: int
    end: int
    bearing: D
    log: float
    late: float
    hour: float
    peaks: tuple
    best: tuple | None


def read(name, number=D):
    _, prefix, station = FILES[name]
    peaks = {(r['recording'], int(r['whale'])):
             tuple(tuple(map(number, v.split('/'))) for v in r['peaks'].split())
             for r in rows('who/' + name + '-peaks.csv')}
    files = defaultdict(list)
    for line, r in enumerate(rows('aeon/' + prefix + 'pace.csv'), 2):
        if r['station_day'][:-8] != station:
            continue
        rec, k = r['recording'], int(r['whale'])
        t = datetime.strptime(rec.split('.')[1], '%Y%m%dT%H%M%SZ')
        p = peaks.get((rec, k), ())
        files[t].append(Track(line, k, int(r['start']), int(r['end']), D(r['bearing']),
                              math.log(float(r['pace'])), math.log(float(r['late'] or r['pace'])),
                              float(r['hour']), p, clear(p)))
    assert all(len(v) == len({w.num for w in v}) for v in files.values())
    return dict(sorted(files.items()))


def distinct(u, v, limit=D('0.30'), number=D):
    def trace(a, b):
        return any(abs(x - b.best[0]) < number('0.12') and h >= max(4, number('0.15') * a.best[1])
                   for x, h in a.peaks)
    return (abs(u.best[0] - v.best[0]) > limit and not trace(u, v) and not trace(v, u))


def mean(v):
    x = list(v)
    return math.fsum(x) / len(x) if x else None


def parent(name):
    """Separate backward comparison with original float and rounded-hour convention."""
    files = read(name, float)
    tracks = list(it.chain.from_iterable(files.values()))
    z = {x: x.log - mean(w.log for w in tracks if abs(w.hour - x.hour) < 180)
         for x in tracks if x.best}
    for t, group in files.items():
        for x in group:
            if not x.best:
                continue
            own, other = {}, {}
            for u, prev in files.items():
                if t != u and 0.2 < x.hour - prev[0].hour < 1.5:
                    own[u] = [z[y] for y in prev if y.best and abs(x.best[0] - y.best[0]) < .1]
                    other[u] = [z[y] for y in prev if y.best and distinct(x, y, .3, float)]
            for mode in ('all', 'cofile'):
                keys = [u for u in own if mode == 'all' or (own[u] and other[u])]
                b, a = (mean(v for u in keys for v in src[u]) for src in (own, other))
                if a is not None and b is not None:
                    yield mode, (b, a, z[x])


@dataclass(frozen=True)
class Issue:
    name: str
    t: datetime
    b: Track
    a: Track
    c: float
    donor: tuple | None  # earlier B signature and earlier A anomaly

    @property
    def key(self):
        return self.name, self.b.line

    @property
    def week(self):
        return (self.t.date() - timedelta(days=self.t.weekday())).isoformat()

    def forecasts(self):
        h = .70 * self.b.log + .30 * self.c
        return (h, h + .20 * (self.a.log - self.c), self.b.log,
                .70 * self.b.late + .30 * self.c,
                None if self.donor is None else h + .20 * self.donor[1])


def overlap(a, b):
    return min(a.end, b.end) - max(a.start, b.start)


def choose(b, group, limit):
    if not b.best:
        return 'unclear'
    others = [a for a in group if a != b and a.best]
    if any(abs(a.best[0] - b.best[0]) < D('.10') for a in others):
        return 'collision'
    other = [a for a in others if distinct(a, b, limit)]
    if not other:
        return 'no_distinct'
    apart = [a for a in other if 15 <= abs(a.bearing - b.bearing) % 360 <= 345]
    if not apart:
        return 'bearing'
    ok = [a for a in apart if overlap(a, b) >= 60]
    return min(ok, key=lambda a: (-overlap(a, b), a.num)) if ok else 'overlap'


def issue(name, files, limit=D('.30')):
    """Only consume files up through the decision. Missing follow-up cannot change this list."""
    history, sent, counts = [], [], Counter()
    for t, group in files.items():
        history = [(u, v) for u, v in history if (t-u).total_seconds() < 180*3600]
        c = mean(w.log for u, v in history if (t-u).total_seconds() > 600 for w in v)
        history.append((t, group))
        for b in sorted(group, key=lambda w: w.num):
            a = choose(b, group, limit)
            if isinstance(a, str) or c is None:
                counts[a if isinstance(a, str) else 'no_history'] += 1
                continue
            d = next((i for i in reversed(sent) if t-i.t >= timedelta(days=1)), None)
            donor = None
            if d:
                first = min((i for i in sent if i.t == d.t), key=lambda i: i.b.num)
                donor = first.b.best[0], first.a.log-first.c
            sent.append(Issue(name, t, b, a, c, donor))
            counts['issued'] += 1
    return sent, counts


def match(i, files, *, direction=1, shift=0, width=D('.10'), decoy=False):
    value = i.donor[0] if decoy else i.b.best[0]
    times = list(files)
    edges = sorted(i.t + timedelta(seconds=direction*(s-shift)) for s in (720, 5400))
    candidates = times[bisect_right(times, edges[0]):bisect_left(times, edges[1])]
    why = 'no_rows'
    for t in candidates[::direction]:
        clear_rows = [w for w in files[t] if w.best]
        if clear_rows:
            why = 'no_match'
        elif why == 'no_rows':
            why = 'no_clear'
        hits = [w for w in clear_rows if abs(w.best[0]-value) < width]
        if hits:
            return ('unique', hits[0]) if len(hits) == 1 else ('ambiguous', None)
    return why, None
