"""One forecast per ascent. See surface-budget-plan.md for the frozen decisions."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import NamedTuple

import numpy as np
import rdata

TRAIN = {'199': ('199a', '199b', '199c'), '182': ('182a', '182b'), '186': ('186a', '186b')}
TEST = {'241': ('241a', '241b'), '244': ('244a', '245a'),
        '255': ('255b', '255c'), '259': ('259a', '259b')}
STOP = {'182': '2017-07-01T22:18', '186': '2017-07-06T04:12'}
PINS = [('S148M/Manuscript_mtab_etab.Rd',
         '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
        ('S160W/Supplementary_data.Rdata',
         'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')]


class Tag(NamedTuple):
    row: np.ndarray
    time: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray
    valid: np.ndarray
    mask: np.ndarray


def inputs(folder):
    tags = {}
    for transfer, (name, pin) in enumerate(PINS):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f'Unexpected file for {name}')
        raw = rdata.read_rda(path)
        table = raw['mtab']
        if transfer:
            table['keep'] = raw['fitBool_baseline']
            key, cols = 'ind', ['datetime', 'depth_first', 'fluken', 'BUZZ_pres']
        else:
            table['keep'] = table.Session == 'Baseline'
            key, cols = 'Tag_ID', ['Start_UTC', 'depth_first', 'fl_rate', 'nBUZZ']
        for group, labels in (TEST if transfer else TRAIN).items():
            prefix = 'sw19_' if transfer else ('sw05_' if group == '199' else 'sw17_')
            for label in labels:
                m = table[table[key] == prefix + label].sort_values(cols[0])
                t, z, f, x = m[cols].to_numpy(dtype=float, na_value=np.nan).T
                if not len(t) or not np.all(np.diff(t) == 60) or not m.index.is_unique:
                    raise ValueError(f'Check clock and rows for {label}')
                observed = x[np.isfinite(x)]
                if np.any(observed < 0) or (transfer and np.any(observed > 1)):
                    raise ValueError(f'Check buzz labels for {label}')
                mask = m.keep.to_numpy(dtype=bool, na_value=False)
                use = mask & np.isfinite(z)
                if group in STOP:
                    stop = datetime.fromisoformat(STOP[group]).replace(tzinfo=UTC)
                    use &= t + 60 <= stop.timestamp()
                buzz = np.where(np.isfinite(x), (x > 0).astype(float), np.nan)
                tags[label] = Tag(m.index.to_numpy(), t, z, f, buzz, use, mask)
    return tags


def ascents(b):
    # Index left is the first observed depth >10 since the last shallow
    # observation or the first valid depth after a break in coverage.
    left, deep, truncated = 0, False, True
    for i, z in enumerate(b.depth):
        if not b.valid[i]:
            left, deep, truncated = i + 1, False, True
        elif z <= 10:
            if deep:
                yield i, left, truncated
            left, deep, truncated = i + 1, False, False
        elif z >= 100:
            deep = True


def history(tag, k):
    s = slice(k-5, k)
    return (k >= 5 and tag.valid[s].all() and np.isfinite(tag.buzz[s]).all()
            and np.isfinite(tag.strokes[s]).all())


def select(tags, groups, guard=30, swap=False, verbose=False):
    rows = []
    for group, labels in groups.items():
        count = Counter()
        for b_id in labels:
            b = tags[b_id]
            for i, left, truncated in ascents(b):
                count['ascents'] += 1
                if i < 5 or i+15 >= len(b.time) or not b.valid[i-5:i+16].all():
                    count['depth or mask'] += 1
                    continue
                if not history(b, i):
                    count['own history'] += 1
                    continue
                choices = []
                for a_id in labels:
                    if a_id == b_id:
                        continue
                    a = tags[a_id]
                    k = int(np.searchsorted(a.time, b.time[i]-guard-60, side='right'))
                    if history(a, k):
                        lead = b.time[i] - (a.time[k-1] + 60)
                        if guard <= lead < guard+60:
                            choices.append((lead, a_id, k))
                if not choices:
                    count['no donor'] += 1
                    continue
                lead, a_id, k = sorted(choices)[-1 if swap else 0]
                a = tags[a_id]
                follow = b.depth[i+1:i+16] <= 10
                rows.append(dict(group=group, b=b_id, row=int(b.row[i]), a=a_id,
                                 last=int(a.row[k-1]), lead=lead, donors=len(choices),
                                 duration=i-left, maximum=max(b.depth[left:i]),
                                 truncated=int(truncated), depth=b.depth[i],
                                 rise=b.depth[i]-b.depth[i-5], strokes=b.strokes[i-5:i].mean(),
                                 own=b.buzz[i-5:i].sum(), other_depth=a.depth[k-1],
                                 change=a.depth[k-1]-a.depth[k-5], effort=a.strokes[k-5:k].mean(),
                                 x=a.buzz[k-5:k].sum(), y=int(follow.sum()),
                                 returned=int(np.any(~follow[:-1] & follow[1:])), index=i))
                count['paired'] += 1
        if verbose:
            print('coverage', group, dict(count))
    return rows


OWN = ['duration', 'maximum', 'truncated', 'depth', 'rise', 'strokes', 'own']
JOINT = OWN + ['other_depth', 'change', 'effort']
METHODS = ['constant', 'self', 'joint', 'adjusted', 'reverse', 'rotated']


def column(rows, key):
    return np.array([r[key] for r in rows], dtype=float)


def predict(train, test):
    n = Counter(r['group'] for r in train)
    w = np.array([1/(len(n)*n[r['group']]) for r in train])

    def ridge(keys, target):
        f = np.column_stack([column(train + test, key) for key in keys])
        center = w @ f[:len(train)]
        scale = np.sqrt(w @ (f[:len(train)] - center)**2)
        keep = np.ptp(f[:len(train)], axis=0) > 0
        design = (f[:, keep] - center[keep]) / scale[keep]
        a = design[:len(train)]
        y = column(train, target)
        intercept = w @ y
        lhs = (a.T * w) @ a + 0.2*np.eye(a.shape[1])
        slopes = np.linalg.solve(lhs, a.T @ (w * (y-intercept)))
        return intercept + design[len(train):] @ slopes

    mu = w @ column(train, 'y')
    self_only = ridge(OWN, 'y')
    base = ridge(JOINT, 'y')
    expected = np.clip(ridge(JOINT, 'x'), 0, 5)
    residual = column(test, 'x') - expected
    forecasts = []
    for i, row in enumerate(test):
        forecasts.append(dict(row, expected=expected[i], residual=residual[i],
                              raw=base[i], constant=mu, self=np.clip(self_only[i], 0, 15),
                              joint=np.clip(base[i], 0, 15),
                              adjusted=np.clip(base[i]-.5*residual[i], 0, 15),
                              reverse=np.clip(base[i]+.5*residual[i], 0, 15)))
    for group in split(forecasts, 'b').values():
        for r, previous in zip(group, group[-1:]+group[:-1]):
            r['rotated'] = np.clip(r['raw']-.5*previous['residual'], 0, 15)
    return forecasts


def split(rows, key):
    by = defaultdict(list)
    for r in rows:
        by[r[key]].append(r)
    return by


def gains(rows):
    y = column(rows, 'y')
    return (column(rows, 'joint')-y)**2 - (column(rows, 'adjusted')-y)**2


def score(rows):
    losses = [np.mean((column(rows, key)-column(rows, 'y'))**2) for key in METHODS]
    return np.array([*losses, gains(rows).mean()])


def rotations(primary):
    totals = np.zeros(1)
    for rows in split(primary, 'b').values():
        raw, x, y = (column(rows, k) for k in ('raw', 'residual', 'y'))
        base = np.sum((np.clip(raw, 0, 15)-y)**2)
        parts = [base-np.sum((np.clip(raw-.5*np.roll(x, j), 0, 15)-y)**2)
                 for j in range(len(rows))]
        totals = np.add.outer(totals, parts).ravel()
    observed = gains(primary).mean()
    if abs(totals[0]/len(primary) - observed) > 1e-10:
        raise ValueError('Incorrect identity rotation')
    return np.count_nonzero(totals/len(primary) >= observed-1e-12), len(totals)


def disjoint(rows):
    last = defaultdict(lambda: -16)
    for r in rows:
        if r['index'] >= last[r['b']] + 15:
            last[r['b']] = r['index']
            yield r


def report(label, rows):
    scores = []
    for name, group in split(rows, 'group').items():
        scores.append(score(group))
        print(label, name, len(group), 'with buzz', int(sum(r['x'] > 0 for r in group)),
              'returns', sum(r['returned'] for r in group), scores[-1])
    print(label, 'equal group', np.mean(scores, axis=0))


def components(tags, rows):
    """Connected outcome intervals (t, t + 900] on either tag."""
    def start(r):
        return tags[r['b']].time[r['index']]

    blocks = []
    end = -np.inf
    for r in sorted(rows, key=start):
        if start(r) >= end:
            blocks.append([])
        blocks[-1].append(r)
        end = start(r)+900
    return blocks


def checks(tags, results):
    # Additional descriptive checks in surface-budget-checks.md.
    for group, rows in split(results, 'group').items():
        blocks = components(tags, rows)
        print('blocks', group, dict(Counter(map(len, blocks))))
        if group != '241':
            continue
        amount = gains(rows).sum()
        deleted = []
        for block in blocks:
            remaining = (amount-gains(block).sum()) / (len(rows)-len(block))
            deleted.append(remaining)
            if remaining * amount < 0:
                print('sign reversal', [r['row'] for r in block], remaining)
            if any(r['row'] == 28766 and r['b'] == '241a' for r in block):
                print('component', [(r['b'], r['row']) for r in block])
        print('equal block gain', np.mean([gains(b).mean() for b in blocks]),
              'omit range', min(deleted), max(deleted))
        r = next(r for r in rows if r['row'] == 28766 and r['b'] == '241a')
        b, i, a = tags[r['b']], r['index'], tags[r['a']]
        k = np.flatnonzero(a.row == r['last']).item()+1
        print('donor', a.row[k-5:k], a.buzz[k-5:k])
        for other in rows:
            t = tags[other['b']].time[other['index']]
            if other['b'] != r['b'] and abs(t-b.time[i]) < 900:
                print('other start', other['row'], 'offset seconds', t-b.time[i],
                      'other donor last row', other['last'])
        for j in range(i+1, min(i+61, len(b.time))):
            if not b.valid[j]:
                print('coverage ends before', j-i)
                break
            if b.depth[j] > 10 and np.all(b.depth[i+1:j] <= 10):
                print('next >10', b.row[j], j-i, round(b.depth[j], 2))
            if b.depth[j] >= 100:
                print('next >=100', b.row[j], j-i, round(b.depth[j], 2))
                break
        else:
            print('no further >=100 within available follow-up')
    initial = {}
    for labels in TEST.values():
        for tag in labels:
            a = tags[tag]
            first = np.flatnonzero(a.mask).min()
            end = next((i for i in range(first, len(a.mask)) if not a.mask[i]), len(a.mask))
            initial[tag] = set(a.row[first:end])

    def early(r):
        b, i = tags[r['b']], r['index']
        # Both histories and outcome are contiguous and wholly inside valid blocks.
        return b.row[i] in initial[r['b']] and r['last'] in initial[r['a']]

    report('first block', [r for r in results if early(r)])
    report('complete dive', [r for r in results if not r['truncated']])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--details', type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=7, linewidth=140)
    tags = inputs(args.data)
    train = select(tags, TRAIN, verbose=True)
    test = select(tags, TEST, verbose=True)
    result = predict(train, test)
    if args.details:
        with args.details.open('x', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=result[0], delimiter='\t')
            writer.writeheader()
            writer.writerows(result)
    print('MSE', *METHODS, 'gain')
    report('test', result)
    for name, rows in split(result, 'b').items():
        print('tag', name, len(rows), sum(r['x']>0 for r in rows), score(rows))
    primary = split(result, 'group')['241']
    g = gains(primary)
    omit = (g.sum()-g)/(len(g)-1)
    tail, total = rotations(primary)
    print('primary rotations', tail, total, 'deletion range', omit.min(), omit.max())
    directions = split(primary, 'b')
    supported = (len(primary) >= 20 and set(directions) == set(TEST['241'])
                 and all(len(rr) >= 5 and min(column(rr, 'x')) == 0 < max(column(rr, 'x'))
                         for rr in directions.values()))
    losses = dict(zip(METHODS, score(primary)))
    passed = (all(losses['adjusted'] < losses[k] for k in ['constant', 'self', 'joint', 'reverse'])
              and all(gains(rr).mean() > 0 for rr in directions.values())
              and min(omit) > 0 and tail/total <= .05)
    print('decision', ('pass' if passed else 'retire') if supported else 'inconclusive')
    print('primary better, same, worse', int(sum(g > 0)), int(sum(g == 0)), int(sum(g < 0)))
    print('test shallow readings', sum(r['y'] for r in result), 'of', 15*len(result))
    print('test depth windows with all 15 shallow', sum(r['y'] == 15 for r in result))
    for i in (np.argmin(g), np.argmax(g)):
        r = primary[i]
        print('gain', g[i], r['b'], r['row'], 'X, expected, joint, adjusted, Y',
              r['x'], r['expected'], r['joint'], r['adjusted'], r['y'])
    print('overlapping outcomes removed', len(test)-len(list(disjoint(test))))
    report('disjoint', list(disjoint(result)))
    for key in TRAIN:
        report('omit '+key, predict([r for r in train if r['group'] != key], test))
    report('swap', predict(select(tags, TRAIN, swap=True), test))
    report('guard 90', predict(select(tags, TRAIN, guard=90), select(tags, TEST, guard=90)))
    checks(tags, result)


if __name__ == '__main__':
    main()
