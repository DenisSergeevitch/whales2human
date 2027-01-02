"""Interval calculation for the frozen bottom-exit comparison."""
import csv
import hashlib
import io
import subprocess
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import permutations
from typing import NamedTuple

BASE = '17a427defdd6b1d084c02b253203027dbef7eb91'
INPUTS = {
    'bouts': ('behaviour-labels', 'b0e9f0e95e3b0fd46ab97543ac797bb6e6e9bde5'),
    'deployments': ('behaviour-labels', 'ae798904cb481f66eba65af4ebf4f6c482e9cdde'),
    'faults': ('pressure-faults', '3b11840e853254cbca8036b6659231f5b099ae73'),
}
DATES = {
    '2014-04-29': {'sw14_119a': 0, 'sw14_119b': 187017},
    '2015-03-02': {'sw15_061b': 0, 'sw15_061c': 383384},
    '2015-03-19': {'sw15_078a': 0, 'sw15_078b': 122422, 'sw15_078c': 246684},
    '2015-03-31': {'sw15_090a': 0, 'sw15_090b': 144972},
    '2015-04-01': {'sw15_091a': 0, 'sw15_091b': 201147},
}
SECOND = 100
MINUTE = 60 * SECOND
HORIZON = 3 * MINUTE
CALIPER = 5 * MINUTE
GRID = 30 * SECOND


def source(name):
    folder, blob = INPUTS[name]
    data = subprocess.check_output(['git', 'show', f'{BASE}:experiments/{folder}/{name}.csv'])
    header = f'blob {len(data)}\0'.encode('ascii')
    if hashlib.sha1(header + data).hexdigest() != blob:
        raise ValueError(f'unexpected Git blob for {name}')
    return list(csv.DictReader(io.StringIO(data.decode('utf-8'))))


class Segment(NamedTuple):
    start: int
    end: int
    phase: str


class Index(NamedTuple):
    time: int
    donor: str
    recipient: str
    donor_start: int
    recipient_start: int

    @property
    def recipient_key(self):
        return self.recipient, self.recipient_start

    @property
    def donor_key(self):
        return self.donor, self.time


def group(date):
    return '2015-03-31/2015-04-01' if date in ('2015-03-31', '2015-04-01') else date


def read_segments(shift):
    deployments = {r['tag']: r for r in source('deployments')}
    faults = defaultdict(list)
    for row in source('faults'):
        low = int(Decimal(row['start_s']) // 1) - 1
        high = int(Decimal(row['end_s']).to_integral_value(rounding='ROUND_CEILING')) + 1
        faults[row['tag']].append((low, high))
    rows = defaultdict(list)
    for row in source('bouts'):
        rows[row['tag']].append(row)
    output = {}
    for offsets in DATES.values():
        for i, (tag, offset) in enumerate(offsets.items()):
            offset += shift if i else 0
            on = int(deployments[tag]['on_whale_s'])
            off = int(deployments[tag]['off_whale_s'])
            if tag == 'sw15_078c':
                off = min(off, 16346)
            segments = []
            for row in rows[tag]:
                start = max(int(row['start_s']), on)
                end = min(int(row['end_s']), off)
                if start >= end or row['tag_position'] != 'ok':
                    continue
                cuts = {start, end}
                for low, high in faults[tag]:
                    if start < low < end:
                        cuts.add(low)
                    if start < high < end:
                        cuts.add(high)
                if tag == 'sw15_091a' and start < 6432 < end:
                    cuts.add(6432)
                cuts = sorted(cuts)
                for a, b in zip(cuts, cuts[1:]):
                    if any(low < b and a < high for low, high in faults[tag]):
                        continue
                    clock = offset + (1123 if tag == 'sw15_091a' and a >= 6432 else 0)
                    segment = Segment(a * SECOND + clock, b * SECOND + clock, row['phase'])
                    if segments and segments[-1].end == segment.start and segments[-1].phase == segment.phase:
                        segment = segment._replace(start=segments.pop().start)
                    segments.append(segment)
            output[tag] = Trace(segments)
    return output


class Trace:
    def __init__(self, segments):
        self.segments = segments
        self.starts = [s.start for s in segments]
        self.bottoms = {
            b.start for a, b in zip(segments, segments[1:])
            if a.end == b.start and a.phase == 'descent' and b.phase == 'bottom'
        }
        self.onsets = {
            b.start: a.start for a, b in zip(segments, segments[1:])
            if a.end == b.start and a.start in self.bottoms and b.phase == 'ascent'
        }

    def index(self, time):
        i = bisect_right(self.starts, time) - 1
        return i if i >= 0 and time < self.segments[i].end else None

    def bottom(self, time):
        i = self.index(time)
        if i is not None and self.segments[i].start in self.bottoms:
            return self.segments[i].start
        return None

    def outcome(self, time):
        i = self.index(time)
        if i is None:
            raise ValueError('outcome starts outside coverage')
        limit = time + HORIZON
        while self.segments[i].end <= limit:
            before = self.segments[i]
            i += 1
            if i == len(self.segments) or before.end != self.segments[i].start:
                return None
            if before.phase == 'bottom' and self.segments[i].phase == 'ascent':
                return 1
        return 0


def opportunities(donor, recipient, traces):
    a, b = traces[donor], traces[recipient]
    exposed, controls = [], []
    if not a.segments or not b.segments:
        return exposed, controls
    for mark, origin in a.onsets.items():
        time = mark + MINUTE
        i = a.index(time)
        start = b.bottom(time)
        if i is not None and a.segments[i].start == mark and start is not None and time - start >= MINUTE:
            exposed.append(Index(time, donor, recipient, origin, start))
    first = max(a.starts[0], b.starts[0])
    end = min(a.segments[-1].end, b.segments[-1].end)
    for time in range(-(-first // GRID) * GRID, end, GRID):
        origin, start = a.bottom(time), b.bottom(time)
        if origin is not None and start is not None and time - max(origin, start) >= MINUTE:
            controls.append(Index(time, donor, recipient, origin, start))
    return exposed, controls


def match_distance(exposed, control):
    return (abs((exposed.time - exposed.donor_start) - (control.time - control.donor_start)),
            abs((exposed.time - exposed.recipient_start) - (control.time - control.recipient_start)))


def run(shift):
    traces = read_segments(shift)
    used_recipients, used_exposures = set(), set()
    counts, matches = {}, []
    for date, offsets in DATES.items():
        exposed, controls = [], {}
        for donor, recipient in permutations(offsets, 2):
            candidates, controls[donor, recipient] = opportunities(donor, recipient, traces)
            exposed += candidates
        counts[date] = (len(exposed), sum(map(len, controls.values())))
        for case in sorted(exposed):
            if case.recipient_key in used_recipients or case.donor_key in used_exposures:
                continue
            options = []
            for control in controls[case.donor, case.recipient]:
                if (control.recipient_key in used_recipients or control.recipient_key == case.recipient_key
                        or control.donor_start == case.donor_start):
                    continue
                distance = match_distance(case, control)
                if max(distance) <= CALIPER:
                    options.append((sum(distance), control))
            if not options:
                continue
            control = min(options)[1]
            used_recipients.update((case.recipient_key, control.recipient_key))
            used_exposures.add(case.donor_key)
            trace = traces[case.recipient]
            matches.append((date, case, control, trace.outcome(case.time), trace.outcome(control.time)))
    return counts, matches


def summarize(matches):
    clusters = defaultdict(list)
    for date, _, _, exposed, control in matches:
        clusters[group(date)].append((exposed, control))
    support = len(matches) >= 8 and len(clusters) >= 3
    intervals, stats = {}, {}
    for cluster, pairs in clusters.items():
        a, b = (Counter(column) for column in zip(*pairs))
        n = len(pairs)
        stats[cluster] = (n, a[1], b[1], a[None], b[None])
        intervals[cluster] = (Fraction(a[1] - b[1] - b[None], n), Fraction(a[1] - b[1] + a[None], n))
    if not support:
        return stats, None, {}
    mean = tuple(sum(column) / len(intervals) for column in zip(*intervals.values()))
    omissions = {key: (sum(column[0] for name, column in intervals.items() if name != key)
                       / (len(intervals) - 1)) for key in intervals}
    return stats, mean, omissions
