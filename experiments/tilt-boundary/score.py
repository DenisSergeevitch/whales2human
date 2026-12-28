"""Score a closer competing click. One row per anchored comparison and endpoint."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd


def calls(out):
    files = defaultdict(list)
    for row in json.loads((out/'marks.json').read_text()):
        row['start'], row['end'] = row['marks'][0]['t'], row['marks'][-1]['t']
        for j, mark in enumerate(row['marks'], 1):
            mark.update(line=row['line'], j=j, component=row['component'])
            if row['risk']:
                mark['reason'] = 'view'
        files[row['file']].append(row)
    for seq in files.values():
        seq.sort(key=lambda r: (r['start'], r['line']))
    return files


def role(a, b):
    if a['set'] != 'S62R':
        if None not in (a['role'], b['role']):
            return 'same' if a['role'] == b['role'] else 'different'
    elif None not in (a['spacing'], b['spacing']):
        gap = abs(a['spacing']-b['spacing'])
        if gap <= .05:
            return 'same'
        if gap >= .10:
            return 'different'
    return 'unknown'


def compare(a, b, target, own, other, test):
    row = dict(archive=a['set'], file=a['file'], test=test, role=role(a, b),
               line=a['line'], rival=b['line'], q=target['j'], p=own['j'], r=other['j'],
               own_lag=abs(own['t']-target['t']), other_lag=abs(other['t']-target['t']),
               level=abs(own['level']-other['level']))
    for key in ('tilt', 'left', 'right', 'floor'):
        if key in target:
            row[key+'_own'] = abs(own[key]-target[key])
            row[key+'_other'] = abs(other[key]-target[key])
    return row


def interleaved(seq, stats):
    raw = [m for a in seq for m in a['marks']]
    lookup = {a['line']: a for a in seq}
    for a in seq:
        for p, q in zip(a['marks'], a['marks'][1:]):
            if not .05-1e-9 <= q['t']-p['t'] <= 1+1e-9:
                stats['outside lag'] += 1
                continue
            if 'reason' in p or 'reason' in q:
                stats['masked endpoint'] += 1
                continue
            between = [m for m in raw if p['t'] < m['t'] < q['t']]
            allowed = [m for m in between if m['component'] == p['component']
                       and 'reason' not in m and m['line'] != a['line']
                       and min(m['t']-p['t'], q['t']-m['t']) >= .025-1e-9]
            if not allowed:
                stats['no rival'] += 1
                continue
            stats['scored'] += 1
            for test, donor, target, sign in [('inside', p, q, -1), ('level', p, q, -1),
                                              ('reverse', q, p, 1), ('single', p, q, -1)]:
                if test == 'single' and len(between) != 1:
                    continue
                choices = [m for m in allowed if test in ('inside', 'single') or
                           abs(m['level']-donor['level']) <= 3]
                if choices:
                    r = min(choices, key=lambda m: (sign*m['t'], m['line'], m['j']))
                    yield compare(a, lookup[r['line']], target, donor, r, test)


def separate(seq, stats):
    for i, (a, b) in enumerate(zip(seq, seq[1:])):
        if (b['start']-a['end'] < .025-1e-9 or any(c['end'] >= a['start'] for c in seq[:i])
                or (i+2 < len(seq) and seq[i+2]['start'] <= b['end'])):
            stats['not separate'] += 1
            continue
        if a['component'] != b['component']:
            stats['different clocks'] += 1
            continue
        pool = []
        for u, v in [(a, b), (b, a)]:
            for q, p, r in product(u['marks'], u['marks'], v['marks']):
                s, t = p['t']-q['t'], r['t']-q['t']
                if s*t >= 0 or not .025-1e-9 <= abs(t) <= 1.5+1e-9:
                    continue
                if 1-1e-9 <= abs(s/t) <= 1.25+1e-9:
                    key = (abs(s/t), abs(t), q['t'], p['t'], r['t'], u['line'], q['j'], p['j'], r['j'])
                    pool.append((key, u, v, q, p, r))
        live = [x for x in pool if not any('reason' in m for m in x[3:])]
        if not live:
            stats['masked' if pool else 'geometry'] += 1
            continue
        stats['scored'] += 1
        for name, items in [('boundary', live), ('boundary3', [x for x in live
                              if abs(x[4]['level']-x[5]['level']) <= 3])]:
            if items:
                yield compare(*min(items, key=lambda x: x[0])[1:], name)


def by_file(frame, feature='tilt'):
    cols = [feature+'_own', feature+'_other']
    if frame.test.iloc[0].startswith('boundary'):
        return frame.groupby('file')[cols].mean()
    return frame.groupby(['file', 'line'])[cols].mean().groupby(level=0).mean()


def summary(frame, feature='tilt'):
    loc = by_file(frame, feature)
    gain = loc.iloc[:, 1]-loc.iloc[:, 0]
    big = frame.groupby('file').size().idxmax()
    ci = np.percentile(np.random.default_rng(3208).choice(
        gain.values, (10000, len(gain))).mean(axis=1), [2.5, 97.5])
    delta = frame[feature+'_other']-frame[feature+'_own']
    return dict(n=len(frame), codas=len(frame[['file', 'line']].drop_duplicates()), files=len(loc),
                wins=sum(delta > 0), ties=sum(delta == 0), positive_files=sum(gain > 0),
                own=loc.iloc[:, 0].mean(), other=loc.iloc[:, 1].mean(), gain=gain.mean(),
                lo=ci[0], hi=ci[1], largest=big, drop=gain.drop(big).mean(),
                own_ms=frame.own_lag.median()*1000, other_ms=frame.other_lag.median()*1000)


def main(out):
    audits, scores, data = defaultdict(Counter), [], []
    for name, seq in calls(out).items():
        group = name[:6] if name.startswith('sw14') else seq[0]['set']
        for a in seq:
            audits[group, 'series']['calls'] += 1
            audits[group, 'series']['duplicates'] += a.get('duplicates', 0)
            for m in a['marks']:
                audits[group, 'clicks'][m.get('reason', 'used')] += 1
        data.extend(interleaved(seq, audits[group, 'inside']))
        data.extend(separate(seq, audits[group, 'boundary']))
    for label, counts in sorted(audits.items()):
        print(*label, dict(counts))
    frame = pd.DataFrame(data)
    frame.to_csv(out/'cases.csv', index=False)
    for (archive, test), raw in frame.groupby(['archive', 'test']):
        subset = raw[~raw.file.str.startswith('sw140a')]
        groups = [('all', subset), *subset.groupby('role')]
        if archive == 'S04':
            groups += [('alt', raw[~raw.file.str.startswith('sw140b')]),
                       *subset.groupby(subset.file.str[:5])]
        for name, group in groups:
            for feature in ('tilt', 'left', 'right', 'floor'):
                if len(group) and group[feature+'_own'].notna().all():
                    scores.append(dict(archive=archive, test=test, group=name, feature=feature,
                                       **summary(group, feature)))
    table = pd.DataFrame(scores)
    table.to_csv(out/'results.csv', index=False)
    print(table[(table.group == 'all') & (table.feature == 'tilt')].round(3).to_string(index=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
