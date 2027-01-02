"""Ordered changes, non-copy rules and same-return direction controls (direction-plan.md)."""

import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import pairwise, product
from math import log2
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events
from direction_paths import support
from order_check import check
from run import BLOCKS
from selection import selection

DAY_BLOCK = {day: k for k in BLOCKS for day in k.split('+')}
STEPS = {'sw091a': 6432, 'sw078c': 16346}
KINDS = range(4)


@dataclass(frozen=True)
class Return:
    h: events.Call
    a: events.Call
    y: events.Call
    f: events.Call | None
    run: bool
    base: tuple


def inventory(pairs):
    print('Parent: rows A, columns Y in order', *events.TYPES)
    cells = Counter((p.a.kind, p.b.kind) for p in pairs)
    for i in KINDS:
        print(events.TYPES[i], *(cells[i, j] for j in KINDS))
    groups = Counter()
    for a, y, h in pairs:
        prior = ('absent' if not h else 'untyped' if h.kind == events.OTHER else
                 'same' if h.kind == a.kind else 'different')
        outcome = ('match' if a.kind == y.kind else 'hold' if h and h.kind == y.kind else 'other')
        groups[prior, outcome] += 1
    print('H vs A: Y=A, Y=H only, remaining')
    for key in ('absent', 'untyped', 'same', 'different'):
        print(key, *(groups[key, c] for c in ('match', 'hold', 'other')))
    return (groups['absent', 'other'], groups['untyped', 'other'], groups['different', 'hold'],
            groups['same', 'other'], groups['different', 'other'])


def pieces_of(calls, bad):
    pieces = []
    previous = None
    for c in calls:
        step = STEPS.get(c.file[:6], 0)
        if c.t < step < c.end:
            bad.add(c.line)
        key = c.file, c.bout, c.t >= step
        if not c.bout:
            previous = None
            continue
        if key != previous or c.t - pieces[-1][-1].t > 20:
            pieces.append([])
        pieces[-1].append(c)
        previous = key
    return pieces


def forecast(piece, index, h, earlier, bad):
    # Only the role and onset of the target are available here. Never use Y's marks.
    y = piece[index]
    run = bool(earlier and earlier.line not in bad and earlier.kind == h.kind
               and earlier.end < h.t and h.t - earlier.t <= 20)
    weights = [0.5] * 4
    weights[h.kind] += 3 + 2 * run
    for j in range(index - 2, -1, -1):  # never include A
        c = piece[j]
        if y.t - c.t > 20:
            break
        if c != h and c.line not in bad and c.kind != events.OTHER and c.end < y.t:
            weights[c.kind] += (1 if c.role == y.role else .25) * 2 ** (-(y.t - c.end) / 5)
    total = sum(weights)
    return run, tuple(w / total for w in weights)


def ordered(candidates, pieces, bad, parent=False):
    positions = {c.line: (piece, i) for piece in pieces for i, c in enumerate(piece)}
    forward, reverse = Counter(), Counter()
    rows = []
    for a, y, original_h in candidates:
        if a.end >= y.t:
            forward['not finished'] += 1
            continue
        piece, i = positions.get(y.line, (None, 0))
        if not i or piece[i-1] != a:
            forward['piece'] += 1
            continue
        past = (piece[j] for j in range(i - 2, -1, -1) if piece[j].role == y.role)
        h = next(past, None)
        if not h or y.t - h.t > 20 or h.kind == events.OTHER or (parent and h != original_h):
            forward['no recent typed H'] += 1
            continue
        if h.end >= a.t:
            forward['H unfinished'] += 1
            continue
        if any(c.line in bad for c in (h, a, y)):
            forward['suspect'] += 1
            continue
        run, base = forecast(piece, i, h, next(past, None), bad)
        f = next((piece[j] for j in range(i + 1, len(piece)) if piece[j].role == a.role), None)
        reason = ('missing' if not f else 'gap' if not 0 < f.t - y.end <= 5 else
                  'untyped or suspect' if f.kind == events.OTHER or f.line in bad else 'kept')
        reverse['A=H' if a.kind == h.kind else 'A!=H', reason] += 1
        rows.append(Return(h, a, y, f if reason == 'kept' else None, run, base))
    print('candidates', len(candidates), 'excluded', dict(forward), 'ordered', len(rows))
    for name in ('A=H', 'A!=H'):
        print('  F', name, 'missing/gap/untyped or suspect/kept:',
              *(reverse[name, reason] for reason in ('missing', 'gap', 'untyped or suspect', 'kept')))
    assert len(candidates) == forward.total() + len(rows)
    return rows


def compare(rows, label, examples=False):
    diff = [r for r in rows if r.h.kind != r.a.kind]
    print(label, 'n, A hits, H hits, Y differs from A:', len(rows), sum(r.y.kind == r.a.kind for r in rows),
          sum(r.y.kind == r.h.kind for r in rows), sum(r.y.kind != r.a.kind for r in rows))
    for name, sample in [('H!=A', diff), ('of these, prior run', [r for r in diff if r.run])]:
        own = sum(r.y.kind == r.h.kind for r in sample)
        copy = sum(r.y.kind == r.a.kind for r in sample)
        print(' ', name, 'n/own/copy/third:', len(sample), own, copy, len(sample) - own - copy)
    paired = [r for r in rows if r.f]
    split = [r for r in paired if r.a.kind != r.f.kind]
    strongest = [r for r in split if r.h.kind not in (r.a.kind, r.f.kind)]
    print('  paired, A=F, A!=F:', len(paired), len(paired) - len(split), len(split))
    strict = [r for r in strongest if min(r.a.t - r.h.end, r.y.t - r.a.end, r.f.t - r.y.end) >= .5]
    for name, sample in [('A!=F', split), ('A=H only', [r for r in split if r.a.kind == r.h.kind]),
                         ('F=H only', [r for r in split if r.f.kind == r.h.kind]),
                         ('neither=H', strongest), ('also half-second margins', strict)]:
        a = sum(r.y.kind == r.a.kind for r in sample)
        f = sum(r.y.kind == r.f.kind for r in sample)
        print(' ', name, 'past/future/neither:', a, f, len(sample)-a-f)
    if examples:
        print('  S01 lines H,A,Y,F (0 absent); type indices, 1-based (0 absent):')
        for r in rows:
            if (r.f and r.a.kind != r.f.kind) or r.y.kind != r.h.kind:
                c = r.h, r.a, r.y, r.f
                print(' ', r.y.day, *(x.line if x else 0 for x in c), ':', *(x.kind+1 if x else 0 for x in c))


def best_map(rows):
    changes = Counter((r.a.kind, r.y.kind) for r in rows if r.y.kind not in (r.h.kind, r.a.kind))
    blocks = defaultdict(set)
    for r in rows:
        if r.y.kind not in (r.h.kind, r.a.kind):
            blocks[r.a.kind, r.y.kind].add(DAY_BLOCK[r.y.day])
    choices = [[j for j in KINDS if j != i] for i in KINDS]
    hits = Counter(sum(changes[i, j] for i, j in enumerate(m)) for m in product(*choices))
    print('81 non-copy maps: changes neither H nor A, best hindsight hits, tied best maps:',
          changes.total(), max(hits), hits[max(hits)])
    for (a, y), count in sorted(changes.items()):
        print(' ', events.TYPES[a], '->', events.TYPES[y], count, 'blocks', *sorted(blocks[a, y]))


def choice(votes, h, x):
    scores = [(votes[j], j) for j in KINDS if j != h and j != x]
    scores.sort(reverse=True)
    return scores[0][1] if scores[0][0] > scores[1][0] else None


def predictions(row, by_cue, pooled):
    h, x, y = row.h.kind, row.a.kind, row.y.kind
    guesses = {'base': None, 'copy': x if x != h else None,
               'map': choice(by_cue[x], h, x), 'pool': choice(pooled, h, x)}
    if row.f:
        f = row.f.kind
        guesses.update(next_copy=f if f != h else None, next_map=choice(by_cue[f], h, f))
    scores = {k: log2(row.base[y] if guess is None else .9 * row.base[y] + .1 * (guess == y))
              for k, guess in guesses.items()}
    return guesses, scores


CONTRASTS = [('copy', 'base'), ('map', 'base'), ('map', 'pool'),
             ('copy', 'next_copy'), ('map', 'next_map')]


def evaluate(rows, group, detail=False):
    by_group = defaultdict(list)
    for r in rows:
        by_group[group(r)].append(r)
    gains = defaultdict(list)
    support_counts = defaultdict(set)
    hits, tries = Counter(), Counter()
    for key, test in sorted(by_group.items()):
        by_cue = defaultdict(Counter)
        pooled = Counter()
        for r in rows:
            if group(r) != key and r.y.kind not in (r.h.kind, r.a.kind):
                by_cue[r.a.kind][r.y.kind] += 1
                pooled[r.y.kind] += 1
        local = defaultdict(list)
        for r in test:
            guesses, scores = predictions(r, by_cue, pooled)
            for k, g in guesses.items():
                if g is not None:
                    tries[k] += 1
                    hits[k] += int(g == r.y.kind)
            for contrast in CONTRASTS:
                left, right = contrast
                if right not in scores:
                    continue
                if guesses[left] != guesses[right]:
                    support_counts[contrast].add(key)
                local[contrast].append(scores[left] - scores[right])
        if detail:
            print(' ', key, 'n, common, past/future gains in header order:', len(test), sum(bool(r.f) for r in test),
                  *(f'{mean(local[c]):+.6f}' if local[c] else '-' for c in CONTRASTS))
        for c, values in local.items():
            if values:
                gains[c].append(values)
    if detail:
        print('  hits/supported, no updates on abstentions:',
              *(f'{k}={hits[k]}/{tries[k]}' for k in ('copy', 'map', 'pool', 'next_copy', 'next_map')))
    return {c: (mean(map(mean, v)), mean(x for block in v for x in block), len(support_counts[c]))
            for c, v in gains.items()}


def scores(rows, linked=False):
    def group(r):
        day = r.y.day
        return ('linked' if day not in ('061', '106', '115') else day) if linked else DAY_BLOCK[day]

    names = ['-'.join(c) for c in CONTRASTS]
    print('Shared wearers' if linked else 'Calendar blocks', *names)
    full = evaluate(rows, group, detail=True)
    deletions = [evaluate([r for r in rows if group(r) != key], group) for key in sorted({group(r) for r in rows})]
    for name, c in zip(names, CONTRASTS):
        if c not in full:
            print(' ', name, 'no cases')
            continue
        equal, pooled, informative = full[c]
        values = [d[c][0] for d in deletions if c in d]
        span = f'{min(values):+.6f}..{max(values):+.6f}' if values else 'none'
        print(f'  {name} equal={equal:+.6f} pooled={pooled:+.6f} informative={informative} '
              f'drop={span} ({len(values)}/{len(deletions)})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('dialogues', 'catalogue', 'retag'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    dialogues, catalogue, direct = events.inputs(args.dialogues, args.catalogue, args.retag)
    training = [r for r in catalogue if r['Clan'] == 'EC1' and r['CodaType'] in events.TYPES]
    original = events.classify(training, dialogues)
    calls = list(events.timeline(dialogues, original, direct))
    secondary, bad = events.screens(calls, direct)
    parent = [p for p in events.adjacent(calls) if not (p.a.line in secondary and p.b.line in secondary)]
    partition = inventory(parent)
    assert len(parent) == 1095 and sum(partition) == 140
    old = ordered(parent, pieces_of(calls, bad), bad, parent=True)
    compare(old, 'Parent ordered')

    early = [r for r in training if 2005 <= int(r['Date'][-4:]) <= 2012 and r['nClicks'] == '5'
             and all(float(r[f'ICI{i}']) >= .001 for i in range(1, 5))]
    kinds = events.classify(early, dialogues)
    print('\nEarly training, typed rows:', len(early), len(kinds))
    calls = [replace(c, kind=kinds.get(c.line, events.OTHER)) for c in calls]
    pieces = pieces_of(calls, bad)
    candidates = [(a, y, None) for a, y in pairwise(calls) if a.file == y.file and a.role != y.role
                  and events.OTHER not in (a.kind, y.kind) and -2 <= y.t - a.end <= 5]
    rows = ordered(candidates, pieces, bad)
    assert check(calls, bad, rows, parent) == partition
    print('Independent parent partition and ordered locators agree.')
    compare(rows, 'Early fit ordered', examples=True)
    best_map(rows)
    scores(rows)
    scores(rows, linked=True)
    support(pieces, bad, rows)
    selection(pieces, bad, rows, dialogues, DAY_BLOCK)


if __name__ == '__main__':
    main()
