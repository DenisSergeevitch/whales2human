"""Held-out count order and local randomization checks (count-order-plan.md).

Python 3.11+ and NumPy. Keep both inputs and the private output directory
outside this checkout. Only selected dates and local wearer roles are scored.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import groupby, pairwise
import json
from pathlib import Path
from statistics import fmean

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
        'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
        'sw090a': '2015-03-31', 'sw103a': '2016-04-12'}
DRAWS = 9999


@dataclass(frozen=True)
class Mark:
    row: int
    start: Decimal
    gaps: tuple

    @property
    def label(self):
        return min(3, max(0, len(self.gaps) - 3))


@dataclass(frozen=True)
class Block:
    day: str
    rec: str
    marks: tuple

    @property
    def seq(self):
        return tuple(m.label for m in self.marks)

    def collapse(self):
        return Block(self.day, self.rec, tuple(next(g) for _, g in groupby(
            self.marks, key=lambda m: m.label)))


def split(seq, disputed, audit):
    """Emit blocks from one sorted focal stream, breaking on either side of exclusions."""
    starts = Counter(m.start for m in seq)
    run = []

    def finish():
        if run:
            audit['streams'] += 1
        for i in range(0, len(run), 10):
            block = tuple(run[i:i+10])
            if len(block) >= 3:
                yield block
            else:
                audit['short_blocks'] += 1
                audit['short_marks'] += len(block)
        run.clear()

    for m in seq:
        tied = starts[m.start] > 1
        if tied or m.row in disputed:
            audit['tied'] += int(tied)
            audit['disputed'] += int(m.row in disputed)
            audit['excluded_union'] += 1
            yield from finish()
            continue
        if run:
            lag = m.start - run[-1].start
            if lag > 10 or lag <= sum(run[-1].gaps):
                audit['late' if lag > 10 else 'overlap'] += 1
                yield from finish()
        run.append(m)
    yield from finish()


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    transfer = digest == S19A
    tags = {tag[:5]: tag for tag in DAYS if (tag == 'sw103a') == transfer}
    recs, others = defaultdict(list), defaultdict(list)
    marks = Counter()
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r['REC']
            tag = tags.get(rec[:5])
            if not tag or (transfer and rec[:6] != tag):
                continue
            focal = int(r['Whale']) == 1
            if transfer and (r['Date'] != '12-04-2016' or r['Tag'] != tag
                             or (Decimal(r['Focal']) == 1) != focal):
                raise ValueError(f'Transfer metadata conflict at row {i}')
            if rec.startswith(tag):
                marks[rec] += 1
            if not focal:
                continue
            t, n = Decimal(r['TsTo']), int(r['nClicks'])
            gaps = tuple(Decimal(r[f'ICI{j}']) for j in range(1, n))
            if n < 1 or not t.is_finite() or t < 0 or any(not x.is_finite() or x <= 0 for x in gaps):
                raise ValueError(f'Invalid wearer mark at row {i}')
            if rec.startswith(tag):
                recs[rec].append(Mark(i, t, gaps))
            else:
                others[tag, len(gaps)].append(gaps)
    audit, blocks = {}, []
    for tag in tags.values():
        day = DAYS[tag]
        a = Counter()
        for rec in sorted(r for r in marks if r.startswith(tag)):
            seq = sorted(recs[rec], key=lambda m: (m.start, m.row))
            disputed = {m.row for m in seq if any(
                all(abs(x-y) < Decimal('0.002') for x, y in zip(m.gaps, gaps))
                for gaps in others[tag, len(m.gaps)])}
            kept = [Block(day, rec, chunk) for chunk in split(seq, disputed, a)]
            blocks.extend(kept)
            a.update(recs=1, marks=marks[rec], focal=len(seq), focal_recs=int(bool(seq)),
                     kept_recs=int(bool(kept)), blocks=len(kept),
                     tokens=sum(len(b.marks) for b in kept))
        if not a['recs'] or a['focal'] != a['tokens'] + a['short_marks'] + a['excluded_union']:
            raise ValueError(f'Missing tag or inconsistent accounting for {tag}')
        a['excluded_marks'] = a['focal'] - a['tokens']
        audit[day] = dict(a)
    return blocks, audit


def alternatives(seq):
    """Lexicographic paths with the same endpoints and directed edge multiplicities."""
    left = Counter(pairwise(seq))

    def extend(prefix):
        if len(prefix) == len(seq):
            if prefix[-1] == seq[-1]:
                yield prefix
            return
        for nxt in range(4):
            edge = prefix[-1], nxt
            if left[edge]:
                left[edge] -= 1
                yield from extend(prefix + (nxt,))
                left[edge] += 1

    return list(extend(seq[:1]))


def tensors(blocks, seed=None, order=2):
    """One row per corpus. Columns are 4 tokens, 16 pairs and 64 triples."""
    rng = np.random.default_rng(seed) if seed is not None else None
    n = DRAWS if rng is not None else 1
    rows = np.arange(n)
    counts = defaultdict(lambda: np.zeros((n, 84), dtype=np.int32))
    for block in blocks:  # chronological day, full REC, first onset
        seq = np.array(block.seq, dtype=np.int64)
        if rng is None:
            values = seq[None, :]
        elif order == 1:
            values = rng.permuted(np.tile(seq, (n, 1)), axis=1)
        else:
            options = alternatives(block.seq)
            values = np.asarray(options)[rng.integers(len(options), size=n)]
        day = counts[block.day]
        for j, x in enumerate(values.T):
            day[rows, x] += 1
            if j:
                day[rows, 4 + 4*values[:, j-1] + x] += 1
            if j >= 2 and order == 2:
                day[rows, 20 + 16*values[:, j-2] + 4*values[:, j-1] + x] += 1
    return dict(counts)


def losses(train, order):
    """Two loss arrays indexed by the same (history, target) base-four code."""
    def normalize(x):
        return x / x.sum(axis=-1, keepdims=True)

    p0 = normalize(train[:, :4] + .5)
    p1 = normalize(train[:, 4:20].reshape(-1, 4, 4) + 4*p0[:, None, :])
    if order == 1:
        prior, model = p0, p1
    else:
        prior = p1
        model = normalize(train[:, 20:].reshape(-1, 4, 4, 4) + 4*p1[:, None, :, :])
    return (-np.log2(np.tile(prior.reshape(len(train), -1), 4)),
            -np.log2(model.reshape(len(train), -1)))


def folds(counts, fixed=None):
    total = sum(counts.values()) if fixed is None else None
    for day, test in counts.items():
        yield day, total-test if fixed is None else fixed, test


def observed(blocks, fixed=None, targets=None):
    counts = tensors(blocks)
    result = {}
    for order, label in [(1, 'first'), (2, 'second')]:
        records = []
        for day, train, _ in folds(counts, fixed):
            base, model = losses(train, order)
            for block in blocks:
                if block.day != day:
                    continue
                seq = block.seq
                for j in range(order, len(seq)):
                    code = 4*seq[j-1] + seq[j] + (16*seq[j-2] if order == 2 else 0)
                    x, y = float(base[0, code]), float(model[0, code])
                    records.append(dict(day=day, rec=block.rec, first=block.marks[0].row,
                                        row=block.marks[j].row, order=order,
                                        context=''.join(map(str, seq[j-order:j])), label=seq[j],
                                        baseline=x, model=y, gain=x-y))
        if targets is not None:
            targets.extend(records)
        if not records:
            result[label] = {'n': 0}
            continue

        def means(group):
            return {key: fmean(r[key] for r in group) for key in ('baseline', 'model', 'gain')}

        daily = {day: dict(n=len(group), **means(group)) for day in counts
                 if (group := [r for r in records if r['day'] == day])}
        best = max(records, key=lambda r: r['gain'])
        worst = min(records, key=lambda r: r['gain'])
        result[label] = dict(n=len(records), days=daily, pooled=means(records),
                             equal_date=means(daily.values()), best=best, worst=worst,
                             wins=sum(r['gain'] > 0 for r in records),
                             losses=sum(r['gain'] < 0 for r in records))
    return result


def reference(blocks, order, seed, actual, fixed=None):
    gains = []
    for _, train, test in folds(tensors(blocks, seed, order), fixed):
        baseline, model = losses(train, order)
        targets = test[:, 4:20] if order == 1 else test[:, 20:]
        gains.append((targets*(baseline-model)).sum(axis=1)/targets.sum(axis=1))
    sample = np.mean(gains, axis=0)
    hits = int(np.sum(sample >= actual - 1e-12))
    return dict(seed=seed, mean=float(sample.mean()), hits=hits,
                range95=np.quantile(sample, [.025, .975]).tolist(),
                upper=(1+hits)/(1+len(sample))), sample


def describe(blocks):
    return dict(blocks=len(blocks), tokens=sum(len(b.seq) for b in blocks),
                recs=len({b.rec for b in blocks}),
                reorderable=sum(len(alternatives(b.seq)) > 1 for b in blocks))


def decision(result):
    main, extra = result['main']['second'], result['transfer']['second']
    short = result['collapsed']['second']
    flexible = [d['reorderable'] for d in result['support'].values()]
    if (main['n'] < 100 or sum(d['n'] >= 10 for d in main['days'].values()) < 4
            or sum(flexible) < 10 or sum(n > 0 for n in flexible) < 3):
        return 'inconclusive'
    if main['equal_date']['gain'] <= 0:
        return 'failed'
    if (main['equal_date']['gain'] >= .02 and result['nulls']['main_second']['upper'] <= .05
            and min(d['second']['equal_date']['gain'] for d in result['omissions'].values()) > 0
            and short['n'] >= 30 and short['equal_date']['gain'] > 0
            and extra['n'] >= 10 and extra['equal_date']['gain'] > 0):
        return 'candidate'
    return 'inconclusive'


def write_table(path, rows):
    with path.open('x', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep private outputs outside the checkout')
    np.seterr(divide='raise', invalid='raise', over='raise')
    dev, audit = load(args.s01, S01)
    extra, more = load(args.s19a, S19A)
    fixed = sum(tensors(dev).values())
    targets, nulls, draws = [], {}, {}
    result = dict(inputs={'S01': S01, 'S19A': S19A}, audit=audit | more,
                  support={d: describe([b for b in dev if b.day == d]) for d in audit},
                  extra_support=describe(extra), nulls=nulls)
    result['main'] = observed(dev, targets=targets)
    result['transfer'] = observed(extra, fixed, targets)
    result['omissions'] = {d: observed([b for b in dev if b.day != d]) for d in audit}
    runs = [r for b in dev if len((r := b.collapse()).seq) >= 3]
    short = [r for b in extra if len((r := b.collapse()).seq) >= 3]
    result['collapsed'] = observed(runs)
    result['collapsed_support'] = describe(runs)
    result['collapsed_transfer'] = observed(short, sum(tensors(runs).values()))

    for label, blocks, training, seed in [('main', dev, None, 20261220),
                                          ('transfer', extra, fixed, 20261222)]:
        for order, key in [(1, 'first'), (2, 'second')]:
            name = label + '_' + key
            actual = result[label][key]['equal_date']['gain']
            nulls[name], draws[name] = reference(blocks, order, seed+order-1, actual, training)

    result['verdict'] = decision(result)
    serialized = json.dumps(result, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    write_table(out/'blocks.csv', [
        dict(day=b.day, rec=b.rec, start=str(b.marks[0].start),
             rows=' '.join(str(m.row) for m in b.marks), classes=''.join(map(str, b.seq)),
             options=len(alternatives(b.seq)), runs=''.join(map(str, b.collapse().seq)))
        for b in dev+extra])
    write_table(out/'targets.csv', targets)
    write_table(out/'nulls.csv', [dict(zip(draws, row)) for row in zip(*draws.values())])
    with (out/'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(result['verdict'], result['main']['second']['equal_date'], nulls['main_second'])


if __name__ == '__main__':
    main()
