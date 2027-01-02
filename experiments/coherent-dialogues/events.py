"""Rebuild the four-type #5543 panel; carry source line IDs through every use."""

import csv
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

ROOT = Path(__file__).resolve().parents[2]
TYPES = ('1+1+3', '2+3', '5R1', '5R2')
OTHER = len(TYPES)


def table(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Wrong input release: {Path(path).name}')
    return csv.DictReader(raw.decode('utf-8-sig').splitlines())


def features(row):
    gaps = [float(row[f'ICI{i}']) for i in range(1, 5)]
    span = sum(gaps)
    return [g / span for g in gaps] + [float(row['Duration'])]


def classify(catalogue, rows):
    # The published catalogue labels define the retrospective screen, not a holdout.
    training = [r for r in catalogue if r['Clan'] == 'EC1' and r['CodaType'] in TYPES]
    x = np.array([features(r) for r in training])
    y = np.array([TYPES.index(r['CodaType']) for r in training])
    center, sd = x.mean(axis=0), x.std(axis=0)
    design = np.column_stack(((x - center) / sd, np.ones(len(x))))
    weights = 1 / (4 * np.bincount(y)[y])
    true_cell = np.arange(len(y)), y

    def objective(flat):
        coef = flat.reshape(6, 4)
        logp = log_softmax(design @ coef, axis=1)
        error = np.exp(logp)
        error[true_cell] -= 1
        penalty = coef / len(x)
        penalty[-1] = 0  # unpenalized intercepts
        loss = -weights @ logp[true_cell] + np.sum(penalty * coef) / 2
        gradient = design.T @ (error * weights[:, None]) + penalty
        return loss, gradient.ravel()

    fit = minimize(objective, np.zeros(24), jac=True, method='L-BFGS-B',
                   options=dict(gtol=1e-4, ftol=64 * np.finfo(float).eps, maxls=50, maxiter=2000))
    if not fit.success:
        raise ArithmeticError(fit.message)
    ids = [i for i, row in rows.items() if row['nClicks'] == '5']
    query = np.array([features(rows[i]) for i in ids])
    coef = fit.x.reshape(6, 4)
    probs = np.exp(log_softmax((query - center) / sd @ coef[:-1] + coef[-1], axis=1))
    keep = (probs.max(1) >= .95) & (query >= x.min(0)).all(1) & (query <= x.max(0)).all(1)
    return {i: int(kind) for i, kind, ok in zip(ids, probs.argmax(1), keep) if ok}


@dataclass(frozen=True, slots=True)
class Call:
    line: int
    file: str
    t: float
    end: float
    role: str
    bout: str | None
    kind: int

    @property
    def day(self):
        return self.file[2:5]


class Pair(NamedTuple):
    a: Call
    b: Call
    h: Call | None

    @property
    def stratum(self):
        return (self.b.file, self.b.role, None if self.b.role == '1' else self.b.bout,
                self.h.kind if self.h else None)


def offset(tag):
    return 7446.3355 if tag == 'sw133a' else 0


def link(rows, retag):
    by_key = defaultdict(list)
    for i, row in enumerate(retag, 2):
        by_key[row['Tag'], row['nClicks'], row['ICI1']].append((float(row['TsTo']), i, row['Bout']))
    direct = {}
    for i, row in rows.items():
        tag = row['REC'][:6]
        start = float(row['TsTo'])
        candidates = by_key[tag, row['nClicks'], row['ICI1']]
        best = min(((abs(t - start + offset(tag)), j, b) for t, j, b in candidates), default=None)
        if best and best[0] < .05:
            direct[i] = best[1:]
    return direct


def timeline(rows, kinds, direct):
    files = defaultdict(list)
    for i, row in rows.items():
        files[row['REC'].split('_')[0]].append(i)
    for file, ids in sorted(files.items()):
        ids.sort(key=lambda i: float(rows[i]['TsTo']))
        # A run without direct links can borrow a Bout only between agreeing anchors.
        bounds = [k for k, i in enumerate(ids) if i in direct]
        bouts = [None] * len(ids)
        for k in bounds:
            bouts[k] = direct[ids[k]][1]
        for lo, hi in zip(bounds, bounds[1:]):
            if hi > lo + 1 and bouts[lo] == bouts[hi]:
                for k in range(lo + 1, hi):
                    bouts[k] = bouts[lo]
        for i, bout in zip(ids, bouts):
            row = rows[i]
            start = float(row['TsTo'])
            yield Call(i, file, start, start + float(row['Duration']), row['Whale'],
                       bout, kinds.get(i, OTHER))


def adjacent(calls):
    previous, local = {}, {}
    for i, b in enumerate(calls):
        if i == 0 or calls[i-1].file != b.file:
            previous.clear()
            local.clear()
        else:
            a = calls[i-1]
            if b.t - a.t > 20:
                previous.clear()
            if a.role != b.role and OTHER not in (a.kind, b.kind) and -2 <= b.t - a.end <= 5:
                # Since the two roles differ, B's predecessor is strictly before A in row order.
                prior = previous.get(b.role) if b.role == '1' else local.get((b.bout, b.role))
                if b.role == '1' or b.bout is not None:
                    yield Pair(a, b, calls[prior] if prior is not None and i - prior <= 399 else None)
        previous[b.role] = local[b.bout, b.role] = i


def screens(calls, direct):
    secondary = set()
    suspect = {52, 129, 3514, 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}
    wearers = {c.line for c in calls if c.role == '1'}
    for path, digest in [('tools/coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'),
                         ('tools/shared-clicks.csv', '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2')]:
        for row in table(ROOT / path, digest):
            if row['table'] != 'dialogues':
                continue
            lines = {int(row['line']), int(row['other_line'])}
            if 'click_twice' in row:
                secondary.add(int(row['click_twice'] or max(lines)))
                if lines <= wearers:
                    suspect.update(lines)
            else:
                suspect.update(lines)
    repaired = {int(r['line']) for r in table(ROOT / 'experiments/s19a-rows/rows.csv',
                'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494')}
    wear = {'sw' + r['tag'][5:]: (float(r['on_whale_s']), float(r['off_whale_s']))
            for r in table(ROOT / 'experiments/behaviour-labels/deployments.csv',
                           'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')}
    for c in calls:
        tag = c.file[:6]
        start, stop = wear[tag]
        if (c.line not in direct or direct[c.line][0] in repaired or
                c.t - offset(tag) < start or c.end - offset(tag) > stop):
            suspect.add(c.line)
    return secondary, suspect | secondary


def inputs(dialogues, catalogue, retag):
    rows = dict(enumerate(table(dialogues, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'), 2))
    training = table(catalogue, '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    direct = link(rows, table(retag, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'))
    return rows, training, direct


def panels(dialogues, catalogue, retag):
    rows, training, direct = inputs(dialogues, catalogue, retag)
    kinds = classify(training, rows)
    calls = list(timeline(rows, kinds, direct))
    secondary, bad = screens(calls, direct)
    initial = list(adjacent(calls))
    primary = [p for p in initial if not (p.a.line in secondary and p.b.line in secondary)]
    single = [p for p in primary if p.a.line not in secondary and p.b.line not in secondary]
    clean = [p for p in single if p.a.end < p.b.t and all(c.line not in bad for c in p if c)]
    print('rows, typed, not directly linked, no Bout:', len(calls), len(kinds),
          len(rows) - len(direct), sum(c.bout is None for c in calls))
    print('adjacent, primary, either-secondary excluded, screened:',
          len(initial), len(primary), len(single), len(clean))
    return calls, primary, single, clean, bad
