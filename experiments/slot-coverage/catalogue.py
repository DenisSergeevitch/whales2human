"""Reconstruct calendar groups, fixed blocks and independent clock screens."""
import csv
import io
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path


DIGEST = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': 'bf51fcded58fedd8fbe03d40b0628480685e44817da5c7deda8a7e6edbc75270',
}


def records(path, key):
    raw = Path(path).read_bytes()
    if key.endswith('.csv'):
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != DIGEST[key]:
        raise ValueError(f'Check version of {key}')
    return csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))


@dataclass
class Start:
    line: int
    rec: str
    time: Q
    role: int | None
    gaps: tuple
    valid: bool
    block: int | None = None

    @property
    def end(self):
        return self.time + sum(self.gaps)


def starts(path, key):
    grouped = defaultdict(list)
    limit = 41 if key == 'S19A' else 29
    for line, row in enumerate(records(path, key), 2):
        tag = row.get('Tag', row['REC'][:6])
        n = Q(row['nClicks'] or '0')
        gaps = []
        for i in range(1, min(int(n), limit)):
            gap = Q(row[f'ICI{i}'] or '0')
            if gap <= 0:
                break
            gaps.append(gap)
        good = n == len(gaps)+1 and n >= 3 and min(gaps) >= Q(15, 1000)
        f = row.get('Focal')
        role = int(Q(f)) if f and Q(f) in (0, 1) else None
        grouped[tag].append(Start(line, row['REC'], Q(row['TsTo']), role, tuple(gaps), good))
    for group in grouped.values():
        group.sort(key=lambda x: (x.time, x.line))
        counts = Counter(x.time for x in group)
        block = 0
        prev = None
        for x in group:
            if counts[x.time] != 1:
                x.valid = False
                x.role = None
            if x.role is not None:
                if prev is None or x.rec != prev.rec or x.time-prev.time > 10:
                    block += 1
                x.block = block
            prev = x if x.role is not None else None
    return grouped


class Panel:
    def __init__(self, source, side, tools):
        self.table = starts(source, 'S19A')
        self.side = starts(side, 'S01')

        def read(name):
            return records(Path(tools)/name, name)

        def resolve(suffix):
            (tag,) = [t for t in self.table if t.endswith(suffix)]
            return tag

        self.breaks = {}
        self.bad_aux = set()
        for row in read('known-faults.csv'):
            keys = row['recordings'].split()
            if row['id'] == 's06-skipped-seconds':
                seconds = re.findall(r'\bat ([\d,]+) s', row['fault'])
                for key, s in zip(keys, seconds, strict=True):
                    self.breaks[resolve(key[-4:])] = int(s.replace(',', ''))
            if row['id'].startswith('dialogue-') and row['id'].endswith('-clock'):
                self.bad_aux.update(resolve(key[-4:]) for key in keys)
        assert len(self.breaks) == 2 and len(self.bad_aux) == 1

        groups = {}
        for row in read('encounters.csv'):
            tags = [resolve(v.split(':')[1]) for v in row['views'].split() if v.startswith('S19A:')]
            if tags:
                day = date.fromisoformat(row['date'])
                assert day not in groups
                groups[day] = (row['encounter'], tags)
        self.groups = dict(sorted(groups.items()))
        index = {x.line: (tag, i) for tag, group in self.table.items()
                 for i, x in enumerate(group)}
        self.links = defaultdict(list)
        for row in read('coda-pairs.csv'):
            if row['table'] != 'S19A':
                continue
            a, i = index[int(row['line'])]
            b, j = index[int(row['other_line'])]
            assert (a, b) == (row['tag'], row['other_tag'])
            part = int(row['part'])
            self.links[a, b].append((i, j, part))
            self.links[b, a].append((j, i, part))

    def partner(self, tags):
        return min(tags[1:], key=lambda b: (-len(self.links[tags[0], b]), b), default=None)

    def late(self, tag, x):
        return tag in self.breaks and x.time >= self.breaks[tag]

    def both(self, tag, item, shift):
        if tag in self.bad_aux:
            return False
        eps = Q(1, 500)
        close = [y for y in self.side[tag] if abs(item.time + shift - y.time) <= eps]
        if len(close) != 1 or not close[0].valid:
            return False
        y = close[0]
        if sum(abs(x.time + shift - y.time) <= eps for x in self.table[tag]) != 1:
            return False
        return (len(y.gaps) == len(item.gaps)
                and all(abs(u-v) <= eps for u, v in zip(y.gaps, item.gaps)))
