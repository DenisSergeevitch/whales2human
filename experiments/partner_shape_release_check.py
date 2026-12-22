"""Independent S01 selection and ridge fit for partner_shape_release.py.

The T-271 cross-check uses rational timestamps, an alternate implementation
of sample selection and an augmented least-squares fit for ridge regression.
"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from math import log

import numpy as np


DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = {
    'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
    'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
    'sw090a': '2015-03-31'
}
DATES = {key[:5]: day for key, day in DAYS.items()}


@dataclass(frozen=True)
class Mark:
    id: int
    rec: str
    role: int
    t: Fraction
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def day(self):
        return DATES[self.tag[:5]]

    @property
    def end(self):
        return self.t + sum(self.gaps)

    @property
    def l4(self):
        assert len(self.gaps) >= 4
        return sum(self.gaps[:4])

    @property
    def rate(self):
        assert len(self.gaps) >= 4
        return log(sum(self.gaps[2:4])/sum(self.gaps[:2]))


def read_marks(source):
    if sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('S01 file identity mismatch')
    with source.open(encoding='utf-8-sig', newline='') as stream:
        for i, row in enumerate(DictReader(stream), 2):
            if row['REC'][:5] not in DATES:
                continue
            n = int(row['nClicks'])
            t = Fraction(row['TsTo'])
            g = tuple(Fraction(row[f'ICI{k}']) for k in range(1, n))
            if t < 0 or n < 1 or any(x <= 0 for x in g):
                raise ValueError(i)
            yield Mark(i, row['REC'], int(row['Whale']), t, g)


def double_credit(marks):
    by_key = defaultdict(list)
    rejected = set()
    for item in marks:
        if item.role != 1:
            continue
        peers = by_key[item.day, len(item.gaps)]
        for peer in peers:
            if peer.tag != item.tag and all(abs(x-y)*500 < 1 for x, y in zip(peer.gaps, item.gaps)):
                rejected.update((item.id, peer.id))
        peers.append(item)
    return rejected


@dataclass
class Event:
    a0: Mark
    b0: Mark
    a: Mark
    b: Mark
    b1: Mark | None
    activity: int
    n_roles: int

    def features(self):
        ab = self.b0
        return [ab.rate, log(ab.l4), ab.rate - self.b1.rate if self.b1 else 0,
                int(self.b1 is not None), float(self.a.t - ab.t),
                float(self.a.t - self.a0.t), self.activity, self.a.rate,
                log(self.a.l4), self.a.rate - self.a0.rate]

    @property
    def changed(self):
        return self.b.rate - self.b0.rate


def select(marks, disputed, reasons):
    for _, items in groupby(sorted((m for m in marks if m.tag in DAYS),
                                   key=lambda m: (m.rec, m.t, m.id)), key=lambda m: m.rec):
        ordered = list(items)
        n_roles = len({m.role for m in ordered})
        multiplicity = Counter(m.t for m in ordered)

        def precondition(m):
            return (multiplicity[m.t] == 1 and len(m.gaps) >= 4
                    and m.id not in disputed and m.t + m.l4 <= a.t)

        for pos, a in enumerate(ordered):
            if a.role == 1:
                continue
            if len(a.gaps) < 4 or multiplicity[a.t] > 1:
                reasons['bad A'] += 1
                continue
            if pos+1 == len(ordered):
                reasons['no onset'] += 1
                continue
            b = ordered[pos+1]
            if not (b.role == 1 and multiplicity[b.t] == 1
                    and a.t + a.l4 < b.t <= a.t + a.l4 + 10):
                reasons['turn or latency'] += 1
                continue
            if len(b.gaps) < 4 or b.id in disputed:
                reasons['bad B'] += 1
                continue
            window = [m for m in ordered[:pos] if m.t >= a.t-30]
            voices = defaultdict(list)
            for m in reversed(window):
                voices[m.role].append(m)
            if not voices[a.role] or not voices[1]:
                reasons['no history'] += 1
                continue
            a0, b0 = voices[a.role][0], voices[1][0]
            if not (precondition(a0) and precondition(b0)):
                reasons['history unusable'] += 1
                continue
            b1 = None
            if len(voices[1]) >= 2 and precondition(voices[1][1]):
                b1 = voices[1][1]
            reasons['kept'] += 1
            yield Event(a0, b0, a, b, b1, len(window), n_roles)


def folds(days, matrix, y):
    """Date-weighted standardization and weighted ridge by augmented SVD."""
    out = np.empty_like(y)
    for held in sorted(set(days)):
        train = days != held
        counts = Counter(days[train])
        w = np.array([1/(len(counts)*counts[d]) for d in days[train]])
        assert abs(sum(w)-1) < 1e-12
        center = np.average(matrix[train], weights=w, axis=0)
        width = np.sqrt(np.average((matrix[train]-center)**2, weights=w, axis=0))
        width[width < 1e-12] = 1
        z = np.column_stack((np.ones(len(y)), (matrix-center)/width))
        penalty = np.eye(z.shape[1])[1:] * np.sqrt(0.1)
        design = np.vstack((z[train]*np.sqrt(w)[:, None], penalty))
        target = np.concatenate((y[train]*np.sqrt(w), np.zeros(len(penalty))))
        coef = np.linalg.lstsq(design, target, rcond=None)[0]
        out[~train] = z[~train] @ coef
    return out


def evaluate(events, rotated=False):
    x = np.array([e.features() for e in events])
    y = np.array([e.changed for e in events])
    days = np.array([e.a.day for e in events])
    models = {
        'repeat': np.zeros_like(y),
        'H': folds(days, x[:, :7], y),
        'C': folds(days, x[:, :9], y),
        'F': folds(days, x, y),
        'H+x': folds(days, x[:, [0, 1, 2, 3, 4, 5, 6, 9]], y),
    }
    if rotated:
        groups = defaultdict(list)
        for i, e in enumerate(events):
            groups[e.a.rec, e.a.role].append(i)
        altered = x.copy()
        for indices in groups.values():
            assert len(indices) >= 2
            indices.sort(key=lambda i: events[i].a.t)
            altered[indices, -1] = np.roll(x[indices, -1], -1)
        models['rotated'] = folds(days, altered, y)
    errors = np.abs(np.column_stack(list(models.values())) - y[:, None])
    return days, errors
