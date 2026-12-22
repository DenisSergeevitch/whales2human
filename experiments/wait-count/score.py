"""T02 #1327. Rebuild conditional turns and fixed-time forecasts from S01."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from itertools import accumulate
from math import log
from pathlib import Path
from typing import NamedTuple

import numpy as np


class Call(NamedTuple):
    line: int
    rec: str
    day: str
    role: int
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


class Row(NamedTuple):
    a: Call
    b: Call
    count: int
    y: float
    x: tuple


def load(s01, s19):
    manifest = Path(__file__).resolve().parents[1] / 'inputs.sha256'
    hashes = {line.split()[1]: line.split()[0] for line in manifest.read_text().splitlines()
              if line.startswith(('1856c8bf', '17b37605'))}
    for path, key in [(s01, 'S01/sperm-whale-dialogues.csv'),
                      (s19, 'S19A/dswp-2014-2016-retagged-maor-2025.csv')]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[key]:
            raise ValueError(f'wrong input: {key}')
    dates = {}
    with s19.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            text = r['Date'].replace('מרץ', '03').replace('מאי', '05')
            day = datetime.strptime(text, '%d-%m-%Y').date().isoformat()
            if dates.setdefault(r['Tag'], day) != day:
                raise ValueError('conflicting dates')
    sections, views = defaultdict(list), defaultdict(Counter)
    with s01.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rec = r['REC']
            tag = rec[:6]
            day = dates[tag]
            views[day][tag] += 1
            gaps = [D(r[f'ICI{j}']) for j in range(1, int(r['nClicks']))]
            if any(g <= 0 for g in gaps):
                raise ValueError(f'invalid gaps, line {i}')
            times = tuple(accumulate(gaps, initial=D(r['TsTo'])))
            sections[rec].append(Call(i, rec, day, int(r['Whale']), times))
    for group in sections.values():
        group.sort(key=lambda c: (c.start, c.line))
    first = {max(tags, key=tags.get) for tags in views.values()}
    print('views', sorted(first), 'REC', len(sections), 'click marks',
          sum(len(c.clicks) for group in sections.values() for c in group))
    return sections, first


def pairs(group, audit, overlaps):
    """One first post-end start per A; not necessarily one A per B."""
    found = []
    for i, a in enumerate(group):
        if len(a.clicks) < 3:
            audit['short'] += 1
            continue
        j = i + 1
        while j < len(group) and group[j].start <= a.end:
            j += 1
        if j == len(group):
            audit['no later mark'] += 1
            continue
        b = group[j]
        if a.role == b.role:
            audit['same role'] += 1
        elif b.start - a.end < D('.05'):
            audit['too close'] += 1
        elif b.start - a.end > 10:
            audit['too late'] += 1
        elif not overlaps and any(c.start > a.start for c in group[i+1:j]):
            audit['overlap'] += 1
        else:
            found.append((a, b))
    return found


def conditional(group, pool, strict=False):
    seen = set()
    starts = Counter(c.start for c in group)
    for a, b in pool:
        if strict and (starts[a.start] > 1 or starts[b.start] > 1 or b.line in seen
                       or any(c.start < a.start <= c.end for c in group)):
            continue
        seen.add(b.line)
        waits = sorted((v.start, u.line, v.start - u.end) for u, v in pool
                       if v.role == b.role and v.start < a.start)
        past = [w for _, _, w in waits[-3:]]
        last = next((c for c in reversed(group) if c.role == b.role and c.end < a.start), None)
        x = (log(a.end - a.start), log(past[-1]) if past else np.nan,
             log(sum(past) / len(past)) if past else np.nan,
             log(len(last.clicks)) if last else np.nan)
        yield Row(a, b, len(a.clicks), log(b.start - a.end), x)


def prefix(a, group):
    """Return issue-time count and features or the first reason for abstention."""
    t, issue = a.start, a.start + D('.6')
    clicks = [p for p in a.clicks if p <= issue]
    if len(clicks) < 3:
        return 'short prefix'
    if any(c.line != a.line and t <= c.start <= issue for c in group):
        return 'competing start'
    previous = [c for c in group if c.role == 1 and c.start < t]
    if not previous or not D('1.5') <= t - previous[-1].start <= 10:
        return 'no recent B'
    if any(t - D('.5') <= p <= issue for c in previous for p in c.clicks):
        return 'active B'
    b = previous[-1]
    interval = b.start - previous[-2].start if len(previous) > 1 else 0
    return len(clicks), (log(clicks[-1] - t), log(issue - b.start),
                         log(interval) if interval else np.nan,
                         log(sum(p <= issue for p in b.clicks)),
                         sum(t - 10 <= c.start < t for c in group))


def disputed(groups):
    """Flag both sides, including all one-to-many matches, before view selection."""
    seen, bad = defaultdict(list), set()
    for group in groups:
        for c in group:
            if c.role != 1 or len(c.clicks) < 3:
                continue
            gaps = tuple(y-x for x, y in zip(c.clicks, c.clicks[1:]))
            peers = seen[c.day, len(gaps)]
            for tag, line, other in peers:
                if tag != c.rec[:6] and all(abs(x-y) <= D('.002') for x, y in zip(gaps, other)):
                    bad.update((line, c.line))
            peers.append((c.rec[:6], c.line, gaps))
    return bad


def challenge(group, audit, coverage, issued):
    blocked = None
    for a in group:
        if a.role == 1:
            audit['role 1'] += 1
            continue
        issue = a.start + D('.6')
        result = prefix(a, group)
        # Truncate every call and discard all later starts, before scoring.
        cut = [c._replace(clicks=tuple(p for p in c.clicks if p <= issue))
               for c in group if c.start <= issue]
        if result != prefix(next(c for c in cut if c.line == a.line), cut):
            raise AssertionError(f'future leak at {a.line}')
        if isinstance(result, str):
            audit[result] += 1
            continue
        keep = blocked is None or issue >= blocked
        if keep:
            blocked = issue + 10
        count, x = result
        b = next((c for c in group if c.role == 1 and issue < c.start <= issue + 10), None)
        issued[a.line] = (a.day, b.line if b else None, keep)
        coverage[count, bool(b)] += 1
        audit['scored' if b else 'unscored'] += 1
        if b:
            yield Row(a, b, count, log(b.start - issue), x), keep


def challenge_set(sections, first, excluded, name):
    issued, coverage, flow = {}, Counter(), defaultdict(Counter)
    rows, locked = [], []
    for rec, raw in sorted(sections.items()):
        if rec[:6] not in first:
            continue
        group = [c for c in raw if c.line not in excluded]
        for row, keep in challenge(group, flow[raw[0].day], coverage, issued):
            rows.append(row)
            if keep:
                locked.append(row)
    print(name, 'count: scored, missing',
          {k: (coverage[k, True], coverage[k, False]) for k in sorted({k for k, _ in coverage})})
    for day in sorted(flow):
        print(name, day, dict(flow[day]))
    for lock in (False, True):
        selected = [(d, b) for d, b, kept in issued.values() if kept or not lock]
        print(name, 'lockout' if lock else 'all', 'issued/scored', len(selected),
              sum(b is not None for d, b in selected),
              [(day, sum(d == day for d, b in selected),
                sum(d == day and b is not None for d, b in selected)) for day in sorted(flow)])
    return rows, locked, issued


def controls(rows, z, rotate):
    """Each column is a new allocation of the count; leave history fixed."""
    rng = np.random.default_rng(1327)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[(r.a.rec, r.a.role) if rotate else r.a.day].append(i)
    out = np.empty((len(rows), 999))
    for ix in groups.values():
        n = len(ix)
        if rotate:
            offsets = rng.integers(n, size=999)
            out[ix] = z[ix][(np.arange(n)[:, None] + offsets) % n]
        else:
            out[ix] = rng.permuted(np.tile(z[ix, None], (1, 999)), axis=0)
    return out


def evaluate(mode, rows, writer, detailed=False, later=False):
    dates = np.array([r.a.day for r in rows])
    days = np.unique(dates)
    x = np.array([(1, *r.x) for r in rows], dtype=float)
    if mode == 'opening':
        x = np.column_stack((x, [log(r.a.clicks[1] - r.a.start) for r in rows]))
    z = np.array([r.count for r in rows], dtype=float)
    if mode == 'logcount':
        z = np.log(z)
    y = np.array([r.y for r in rows])
    big = detailed and not later
    cues = np.column_stack((z, controls(rows, z, False), controls(rows, z, True))) if big else z[:, None]
    losses, signs, wins, misses, scored = [], 0, 0, 0, 0
    for day in days:
        if later and day < '2015-04-01':
            continue
        test = dates == day
        train = dates < '2015-04-01' if later else ~test
        X = np.where(np.isnan(x), np.nanmedian(x[train], axis=0), x)
        fit, hold = X[train], X[test]
        base = np.linalg.lstsq(fit, y[train], rcond=None)[0]
        p = hold @ base
        # Partial out the baseline on training rows for every shuffled column.
        # This is a full OLS refit, not a shift of the original predictions.
        projection = np.linalg.pinv(fit) @ cues[train]
        residual = cues[train] - fit @ projection
        denom = (residual ** 2).sum(axis=0)
        if np.any(denom < 1e-12):
            raise ValueError('inconclusive: no estimable cue')
        slope = (y[train] - fit @ base) @ residual / denom
        pred = p[:, None] + (cues[test] - hold @ projection) * slope
        e0, e1 = (y[test] - p) ** 2, (y[test, None] - pred) ** 2
        losses.append(np.r_[e0.mean(), e1.mean(axis=0)])
        signs += int(slope[0] > 0)
        wins += int(e0.mean() > e1[:, 0].mean())
        miss = int(sum(e1[:, 0] > e0))
        misses += miss
        scored += len(p)
        if big:
            print(day, len(p), miss, f'{e0.mean():.7f} {e1[:, 0].mean():.7f} {slope[0]:+.7f}')
        if writer:
            for i, m0, m1 in zip(np.flatnonzero(test), p, pred[:, 0]):
                r = rows[i]
                writer.writerow((mode, day, r.a.line, r.b.line, r.count, y[i], m0, m1))
    mse = np.mean(losses, axis=0)
    gain = 1 - mse[1] / mse[0]
    if writer:
        print(mode, 'scored/dates/misses/wins/positive', scored, len(losses), misses, wins, signs,
              f'MSE {mse[0]:.9f} {mse[1]:.9f} saving {gain:+.5%}')
    if big:
        tails = [int(sum(block <= mse[1] + 1e-12)) for block in np.split(mse[2:], 2)]
        print('shuffle/rotation >= observed', tails, 'of 999; add-one', (np.array(tails)+1)/1000)
        if len(days) < 3:
            print('inconclusive: too few dates')
        else:
            print('numerical gates', gain >= .01, tails[0] + 1 <= 50, 3 * signs >= 2 * len(days))
        for day in days:
            other = [r for r in rows if r.a.day != day]
            print('omit', day, f'{evaluate(mode, other, None):+.5%}')
    return gain


def main(s01, s19, output):
    sections, first = load(s01, s19)
    clean, all_rows, strict = [], [], []
    audit = Counter()
    for rec, group in sorted(sections.items()):
        pool = pairs(group, audit, False)
        clean.extend(conditional(group, pool))
        strict.extend(conditional(group, pool, strict=True))
        all_rows.extend(conditional(group, pairs(group, Counter(), True)))
    print('conditional exclusions', audit)
    bad = disputed(sections.values())
    candidates = [c for group in sections.values() for c in group
                  if c.role == 1 and len(c.clicks) >= 3]
    tags = Counter(c.rec[:6] for c in candidates)
    flagged = Counter(c.rec[:6] for c in candidates if c.line in bad)
    print('disputed', len(bad), 'first views', sum(flagged[t] for t in first),
          {t: (flagged[t], tags[t]) for t in sorted(flagged)})
    fixed, lock, old = challenge_set(sections, first, set(), 'fixed')
    screen, screen_lock, new = challenge_set(sections, first, bad, 'screen')
    for only_locked in (False, True):
        before = {i: b for i, (_, b, k) in old.items() if not only_locked or k}
        after = {i: b for i, (_, b, k) in new.items() if not only_locked or k}
        shared = before.keys() & after.keys()
        print('lockout' if only_locked else 'all', 'issues lost/gained',
              len(before.keys()-after.keys()), len(after.keys()-before.keys()),
              'target lost/gained/changed among shared',
              sum(before[i] is not None and after[i] is None for i in shared),
              sum(before[i] is None and after[i] is not None for i in shared),
              sum(bool(before[i] and after[i] and before[i] != after[i]) for i in shared))
    if output.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError('write decisions outside the checkout')
    with output.open('x', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow('mode date a b count y m0 m1'.split())
        for mode, rows in [('clean', clean), ('overlap', all_rows), ('strict', strict),
                           ('single', [r for r in clean if r.a.rec[:6] in first]),
                           ('logcount', clean), ('opening', clean), ('later', clean),
                           ('fixed', fixed), ('lock', lock),
                           ('screen', screen), ('screen_lock', screen_lock)]:
            print(mode, 'unique targets', len({r.b.line for r in rows}), 'RECs',
                  len({r.a.rec for r in rows}), 'missing X', np.isnan([r.x for r in rows]).sum(axis=0))
            evaluate(mode, rows, writer, mode in ('clean', 'fixed', 'screen'), mode == 'later')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
