"""Anonymized internal roster from the pinned S19A and encounter register."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from pathlib import Path


SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
REGISTER = '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21'
DELAY = Q(1, 5)


def read(path, digest):
    raw = Path(path).read_bytes()
    if digest == REGISTER:
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Check input release')
    return csv.DictReader(StringIO(raw.decode('utf-8-sig')))


def changes(word):
    return sum(a != b for a, b in zip(word, word[1:]))


def comparison(n, ones):
    return Q(2*ones*(n-ones), n) if n else Q()


def excess(word):
    return changes(word)-comparison(len(word), sum(word))


@dataclass(frozen=True)
class Block:
    rank: int
    times: tuple
    word: tuple

    def __len__(self):
        return len(self.word)


def roster(path, register, drop_both=False):
    bytag = defaultdict(list)
    for i, row in enumerate(read(path, SOURCE), 2):
        bit = Q(row['Focal']) if row['Focal'] else None
        bytag[row['Tag']].append((Q(row['TsTo']), i, row['REC'], bit))
    groups = {}
    for row in read(register, REGISTER):
        tags = [s.split(':')[1] for s in row['views'].split() if s.startswith('S19A:')]
        if tags:
            (tag,) = [t for t in bytag if t.endswith(tags[0])]
            assert row['date'] not in groups
            groups[row['date']] = tag
    (late,) = [t for t, seq in bytag.items()
               if sum(x == 1 for _, _, _, x in seq) == 50 and
               Counter(x for v, _, _, x in seq if v >= 30625) == {0: 34, 1: 25}]
    assert len(groups) == 14 and len(bytag) == 23

    def split(cut):
        for rank, (_, tag) in enumerate(sorted(groups.items()), 1):
            times, word = [], []
            freq = Counter(t for t, _, _, _ in bytag[tag])
            for t, _, rec, bit in sorted(bytag[tag]):
                omit = (freq[t] > 1 or bit not in (0, 1)
                        or (cut and tag == late and t >= 30625 and (bit == 1 or drop_both)))
                if times and (omit or rec != previous or t-times[-1] > 10):
                    yield Block(rank, tuple(times), tuple(word))
                    times, word = [], []
                if not omit:
                    times.append(t)
                    word.append(int(bit))
                    previous = rec
            if times:
                yield Block(rank, tuple(times), tuple(word))

    original, kept = list(split(False)), list(split(True))
    control = (2829, 216, 1258) if drop_both else (2863, 228, 1258)
    assert [(sum(map(len, panel)), len(panel), sum(changes(b.word) for b in panel))
            for panel in (original, kept)] == [(2888, 221, 1278), control]
    largest = max(range(1, 15), key=lambda r: sum(len(b) for b in original if b.rank == r))
    return kept, largest
