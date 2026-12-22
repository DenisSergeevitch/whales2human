"""Conditional turn forecast for T02. See dialogue-unit-plan.md. Python 3.12 + NumPy."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S2L = 'ae7ab44c0364e30ad1638c253ef9f81486bacaed2999dc1a867b41c36a8a3b3a'
W02 = '12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091b sw097a sw100b sw115b sw133b sw134a sw103a'.split()
TAGS = DEV + LATER
# W02, experiments/dive.py, seconds from tag start
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
             sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
HALF = D('0.5')


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Input checksum mismatch for {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from enumerate(csv.DictReader(f), 2)


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    t: D
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    def bin(self):
        # At least 3 or at least 5 clicks in the inclusive prefix.
        return sum(len(self.gaps) >= n and sum(self.gaps[:n]) <= HALF for n in (2, 4))


def records(s01, s19, margin=30, credit=True):
    groups, other = defaultdict(list), defaultdict(list)
    bad, audit = {}, defaultdict(Counter)
    for source, digest in [(s01, S01), (s19, S19)]:
        for line, r in read(source, digest):
            rec = r['REC']
            tag = rec[:6]
            if digest == S19:
                if tag != 'sw103a':
                    continue
                assert r['Tag'] == tag and r['Date'] == '12-04-2016'
                assert (int(r['Whale']) == 1) == (D(r['Focal']) == 1)
            n = int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{i}']) for i in range(1, n))
            a = Call(line, rec, int(r['Whale']), D(r['TsTo']), gaps)
            assert n > 0 and a.t >= 0 and all(g > 0 for g in gaps)
            cut = (margin is not None and tag in FLAGS
                   and a.t + sum(gaps) >= FLAGS[tag]-margin)
            if tag not in TAGS:
                if a.role == 1 and not cut:
                    other[tag[:5], n].append(gaps)
                continue
            if cut:
                bad[tag, line] = 'release'
            groups[rec].append(a)
    for rec, rows in groups.items():
        tag = rec[:6]
        count = audit[tag]
        count['segments'] += 1
        rows.sort(key=lambda a: (a.t, a.line))
        times = Counter(a.t for a in rows)
        for a in rows:
            key = (tag, a.line)
            n = len(a.gaps)+1
            count.update(rows=1, clicks=n)
            if credit and a.role == 1 and any(
                all(abs(g-h) < D('.002') for g, h in zip(a.gaps, candidate))
                for candidate in other[tag[:5], n]
            ):
                bad.setdefault(key, 'credit')
            if times[a.t] > 1:
                bad.setdefault(key, 'tie')
            count[bad.get(key, 'valid')] += 1
    assert set(audit) == set(TAGS)
    return groups, bad, audit


@dataclass(frozen=True)
class Turn:
    rec: str
    lines: tuple
    order: int
    lag: D
    history: tuple
    a: int
    b: int
    y: int

    @property
    def tag(self):
        return self.rec[:6]


def select(groups, bad):
    turns, excluded = [], defaultdict(Counter)
    for rec, rows in sorted(groups.items()):
        tag = rec[:6]
        counts = excluded[tag]
        for i, a in enumerate(rows):
            counts['starts'] += 1
            if i+2 >= len(rows):
                counts['no_triple'] += 1
                continue
            b, c = rows[i+1:i+3]
            lines = (a.line, b.line, c.line)
            issue = next((bad[tag, j] for j in lines if (tag, j) in bad), None)
            if issue:
                counts[issue] += 1
            elif (a.role == 1) == (b.role == 1):
                counts['order'] += 1
            elif not 0 < b.t-a.t <= 4:
                counts['spacing'] += 1
            elif c.t <= b.t+HALF:
                counts['already_started'] += 1
            elif c.t > b.t+HALF+4:
                counts['late'] += 1
            elif c.role not in (a.role, b.role):
                counts['third_role'] += 1
            else:
                recent = Counter(p.role for p in rows[:i] if a.t-8 <= p.t < a.t
                                 and (tag, p.line) not in bad)
                ra, rb = recent.pop(a.role, 0), recent.pop(b.role, 0)
                history = tuple(min(v, 4)/4 for v in (ra, rb, recent.total()))
                turns.append(Turn(rec, lines, int(a.role == 1), b.t-a.t, history,
                                  a.bin(), b.bin(), int(c.role == a.role)))
                counts['used'] += 1
    return turns, excluded


def disjoint(rows):
    seen = set()
    out = []
    for r in rows:
        keys = {(r.tag, i) for i in r.lines}
        if not seen.intersection(keys):
            out.append(r)
            seen.update(keys)
    return out


def strata(rows):
    buckets = defaultdict(list)
    for i, r in enumerate(rows):
        buckets[r.rec, r.order].append(i)
    return buckets.values()


def support(rows):
    # The only integer direction with three fixed pair margins is the
    # checkerboard +/-1. Each parity must pay its four cells in full.
    flex = moves = cells = changed = 0
    tab = np.zeros((3, 3, 2), int)
    trial = [(r.a, r.b, r.y) for r in rows]
    for a, b, y in trial:
        tab[a, b, y] += 1
    for ix in strata(rows):
        cnt = Counter((rows[i].a == 2, rows[i].b == 2, rows[i].y) for i in ix)
        steps = sum(min(cnt[t] for t in product((0, 1), repeat=3)
                        if sum(t) % 2 == k) for k in range(2))
        moves += steps
        flex += int(steps > 0)
        cells += int(steps > 0)*len(ix)
        changed += sum(rows[i].a != rows[ix[j-1]].a for j, i in enumerate(ix))
    return dict(strata=len(strata(rows)), flexible=flex, rows_in_flexible=cells,
                possible_unit_steps=moves, decoy_changes=changed,
                cells_by_A_B_outcome=tab.tolist())


def designs(rows):
    ctx = []
    for r in rows:
        x = float(r.lag)/4
        ctx.append([1, r.order, x, x*x, *r.history])
    ctx = np.array(ctx)
    sign = ctx[:, 1:2]*2-1
    a, b = [np.eye(3)[indices]-1/3 for indices in
            ([r.a for r in rows], [r.b for r in rows])]
    fake = a.copy()
    for ix in strata(rows):
        fake[ix] = np.roll(a[ix], 1, axis=0)

    def block(v):
        return np.column_stack((v, sign*v))

    def joint(u):
        return block((u[:, :, None]*b[:, None, :]).reshape(len(rows), 9))

    additive = np.column_stack((ctx, block(a), block(b)))
    return dict(rate=ctx[:, :1], context=ctx, first=np.c_[ctx, block(a)],
                second=np.c_[ctx, block(b)], separate=additive,
                joint=np.c_[additive, joint(a)], decoy=np.c_[additive, joint(fake)])


def fit(x, y):
    if np.min(y) == np.max(y):
        raise ValueError('Training fold lacks a class')
    coef = np.zeros(x.shape[1])
    penalty = np.full_like(coef, 4.)
    penalty[0] = 0
    for _ in range(60):
        p = 1/(1+np.exp(-(x@coef)))
        grad = x.T@(p-y) + penalty*coef
        hess = (x.T*(p*(1-p)))@x + np.diag(penalty)
        if max(abs(grad)) < 1e-9:
            return coef
        coef -= np.linalg.solve(hess, grad)
    raise ArithmeticError('Fit did not converge')


def predict(rows, train_tags, test_tags, names=None):
    tags = np.array([r.tag for r in rows])
    y = np.array([r.y for r in rows])
    truth = np.isin(tags, test_tags)
    train = np.isin(tags, train_tags)
    if np.any(truth & train):
        assert set(test_tags) == set(train_tags)
        folds = [(train & (tags != day), tags == day) for day in test_tags
                 if np.any(tags == day)]
    else:
        folds = [(train, truth)]
    pred = {}
    for name, x in designs(rows).items():
        if names and name not in names:
            continue
        p = np.full(len(rows), np.nan)
        for tr, te in folds:
            if te.any():
                p[te] = 1/(1+np.exp(-(x[te]@fit(x[tr], y[tr]))))
        assert np.all((p[truth] > 0) & (p[truth] < 1))
        pred[name] = p[truth]
    return [r for r, hit in zip(rows, truth) if hit], pred


def score(rows, pred):
    tags = np.array([r.tag for r in rows])
    y = np.array([r.y for r in rows])
    out = {}
    for day in dict.fromkeys(tags.tolist()):
        mask = tags == day
        t = y[mask]
        bits, brier, correct = {}, {}, {}
        for k, probs in pred.items():
            p = probs[mask]
            bits[k] = float(-np.log2(np.where(t, p, 1-p)).mean())
            brier[k] = float(np.mean((p-t)**2))
            correct[k] = int(np.sum((p>=.5) == t))
        out[day] = dict(n=len(t), first_returns=int(t.sum()), bits=bits,
                        gain=bits['separate']-bits['joint'], brier=brier, correct=correct)
    if not out:
        return dict(n=0)
    days = list(out.values())
    gains = np.array([q['gain'] for q in days])
    avg = {m: {k: float(np.mean([q[m][k] for q in days])) for k in pred}
           for m in ('bits', 'brier')}
    flips = np.array(list(product((-1, 1), repeat=len(days))))@gains
    return dict(n=len(rows), first_returns=int(y.sum()), dates=len(days),
                segments=len({r.rec for r in rows}), by_tag=out,
                sufficient=bool(sum(q['n'] >= 5 for q in days)>=5 and y.min()<y.max()),
                wins=int((gains>0).sum()), gain=float(gains.mean()),
                correct={k: sum(q['correct'][k] for q in days) for k in pred},
                flip=[int(sum(flips>=gains.sum()-1e-12)), len(flips)],
                support=support(rows), **avg)


def motion(groups, bad, manifest, listener):
    lookup = {(r.tag, r.line): (rows, j) for rows in groups.values()
              for j, r in enumerate(rows) if r.tag in DEV}
    reasons, byday = Counter(), defaultdict(Counter)
    outside, matched = [], []
    for _, e in read(manifest, W02):
        key = e['tag'], int(e['dialogue_row'])
        miss = e['away'] != e['descending']
        why = 'other_view'
        if key in lookup:
            rows, j = lookup[key]
            b = rows[j]
            assert b.role == 1 and len(b.gaps)>=4
            fifth = b.t+sum(b.gaps[:4])
            assert int(e['fast']) == int(fifth-b.t<HALF)
            if j == 0:
                why = 'no_prior'
            else:
                a = rows[j-1]
                if a.role == 1 or key in bad or (a.tag, a.line) in bad:
                    why = 'invalid'
                elif not 0 < b.t-a.t <= 4:
                    why = 'late'
                elif a.t+HALF > fifth:
                    why = 'incomplete'
                elif j+1 < len(rows) and rows[j+1].t <= fifth:
                    why = 'intervening'
                else:
                    why = 'paired'
                    matched.append(b.line)
                    byday[b.tag].update(n=1, long=int(e['away']), misses=int(miss))
        reasons[why] += 1
        if miss and why != 'paired':
            outside.append(key[1])
    strata_count, events = Counter(), defaultdict(Counter)
    for _, e in read(listener, S2L):
        strata_count[e['row'], e['whale'], e['fast']] += 1
        events[e['date']].update(n=1, positives=int(e['departed']),
                                 misses=int(e['departed'] != e['descending']))
    return dict(w02=dict(selection=reasons, by_day=byday, matched=sorted(matched),
                         outside_errors=sorted(outside), ceiling=reasons.total()-len(outside)),
                s2l=dict(by_day=events, keys=len(strata_count),
                         unique=sum(n==1 for n in strata_count.values())))


def experiment(rows, path=None):
    panels = {}
    for k, dates in [('development', DEV), ('later', LATER)]:
        used, p = predict(rows, DEV, dates)
        panels[k] = score(used, p)
        if path:
            with path.open('a', encoding='utf8', newline='') as f:
                out = csv.writer(f)
                if k == 'development':
                    out.writerow(['panel','rec','A','B','C','order','lag','history','a','b','y',*p])
                for i, r in enumerate(used):
                    out.writerow([k, r.rec, *r.lines, r.order, r.lag, r.history,
                                  r.a, r.b, r.y, *(v[i] for v in p.values())])
    return panels


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('s01', type=Path)
    cli.add_argument('s19a', type=Path)
    cli.add_argument('listener', type=Path)
    cli.add_argument('--details', type=Path, help='new private file outside the repo')
    args = cli.parse_args()
    if args.details:
        args.details.touch(exist_ok=False)
    groups, bad, inputs = records(args.s01, args.s19a)
    turns, audit = select(groups, bad)
    results = dict(inputs=inputs, candidates=audit,
                   motion=motion(groups, bad, Path(__file__).with_name('dive-events.csv'),
                                 args.listener),
                   full=experiment(turns, args.details),
                   disjoint=experiment(disjoint(turns)),
                   spaced=experiment([t for t in turns if t.lag>=HALF]))
    deletions = {}
    for omit in DEV:
        tags = [t for t in DEV if t!=omit]
        deletions[omit] = {}
        for name, panel in [('development', tags), ('later', LATER)]:
            sub, pred = predict(turns, tags, panel, ('joint','separate'))
            deletions[omit][name] = score(sub, pred)['gain']
    results['omit_refit'] = deletions
    print(json.dumps(results, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
