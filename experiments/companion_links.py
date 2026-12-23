"""Trace #539 D2 and test support with #297 directed links. See companion-links-plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
import hashlib
from itertools import accumulate, combinations, product, takewhile
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pair_range as pr

# Keep the original tag iteration order when reproducing D2.
TAGS = ('106a 106b 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b '
        '114a 091a 091b 097a 100a 100b 115b 133a').split()


def sensors(root):
    pins = {'S06/sw14_114aprh10.mat':
            'f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51'}
    for name in ['inputs.sha256', 'recipient/inputs.sha256', 'pair-range.sha256']:
        for line in (HERE / name).read_text().splitlines():
            if 'S06/' in line:
                digest, path = line.split()
                pins[path] = digest
    out = {}
    for tag in TAGS:
        path, = [p for p in pins if p.endswith('_'+tag+'prh10.mat')]
        with (root / path).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != pins[path]:
                raise ValueError(path)
        day = date(2000+int(Path(path).name[2:4]), 1, 1)+timedelta(days=int(tag[:3])-1)
        data = loadmat(root / path, squeeze_me=True, variable_names=['fs', 'p', 'pitch'])
        if data['fs'] != 10:
            raise ValueError(path)
        p = np.array(data['p'], dtype=float)
        p[0] = p[1]
        d = np.roll(median_filter(p, 5, mode='nearest'), 2)
        d[:4] = np.nan
        stop = max(np.flatnonzero(d > 10), default=-1)+1
        out[tag] = day, d[:stop], np.degrees(data['pitch'][:stop].astype(float))
    return out


def state(traces, tag, seconds):
    _, depth, angle = traces[tag]
    i = round(seconds*10)
    if i < 64 or i >= len(depth):
        return 'missing'
    speed = (depth[i-10]-depth[i-60])/5
    pitch = np.nanmean(angle[i-50:i])
    if speed >= .5 and pitch <= -20:
        return 'D'
    if abs(speed) < .3 and abs(pitch) < 20:
        return 'L'
    return 'other'


def regular(row):
    gaps = row['gaps'][:4]
    return all(.2 <= g/sum(gaps) <= .3 for g in gaps)


def contexts(rows, traces, scoped=False):
    """In original wearer order, then input order within REC."""
    def key(r):
        t = round(r['t'], 1)
        return (r['rec'], t) if scoped else t

    carriers, others = defaultdict(set), defaultdict(list)
    for r in rows:
        if r['wearer']:
            carriers[key(r)].add(r['tag'])
        elif r['n'] >= 5:
            others[r['rec']].append(r)
    veto = [r['row'] for r in rows if r['wearer'] and len(carriers[key(r)]) > 1]
    panel = [r['row'] for r in rows if r['wearer'] and r['tag'] in traces and r['n'] >= 5]
    omitted = sorted(set(panel) & set(veto))
    print('carrier veto, REC key', scoped, 'all', len(veto), 'in panel before motion',
          omitted, 'kept', len(panel)-len(omitted), '/', len(panel))
    for tag in TAGS:
        for w in rows:
            if w['tag'] != tag or not w['wearer'] or w['n'] < 5:
                continue
            if len(carriers[key(w)]) != 1:
                continue
            if state(traces, tag, w['t']) in ('D', 'L'):
                for o in others[w['rec']]:
                    if abs(o['t']-w['t']) <= 60:
                        yield w, o


def h8(context, traces):
    best = {}
    for w, o in context:
        k = o['row']
        if k not in best or abs(w['t']-o['t']) < abs(best[k][0]['t']-o['t']):
            best[k] = (w, o)
    cells = defaultdict(lambda: defaultdict(list))
    for w, o in best.values():
        cells[w['tag']][state(traces, w['tag'], w['t'])].append(regular(o))
    for s in 'DL':
        values = [v for d in cells.values() for v in d[s]]
        print('H8', s, sum(values), '/', len(values))
    diffs = [mean(d['D'])-mean(d['L']) for d in cells.values() if min(map(len, d.values())) >= 3]
    print('H8 tags', len(diffs), 'mean difference', mean(diffs))
    return best


def by_date(best, traces):
    """Descriptive two-sided sign reference. Keep shared dates together."""
    cells = defaultdict(lambda: {'D': [], 'L': []})
    for w, o in best.values():
        cells[w['tag']][state(traces, w['tag'], w['t'])].append(regular(o))
    days = defaultdict(list)
    for tag, groups in cells.items():
        d, l = groups['D'], groups['L']
        if min(len(d), len(l)) >= 3:
            delta = Fraction(sum(d), len(d))-Fraction(sum(l), len(l))
            days[traces[tag][0]].append(delta)
    effects = {day: mean(v) for day, v in sorted(days.items())}
    for day, v in effects.items():
        print('date', day, 'tags', len(days[day]), 'mean', float(v))
    for label in ('all', 'early', 'later'):
        v = [x for day, x in effects.items()
             if label == 'all' or (day < date(2015, 4, 1)) == (label == 'early')]
        if len(v) < 2:
            print(label, 'insufficient dates')
            continue
        omit = [(sum(v)-x)/(len(v)-1) for x in v]
        extreme = sum(abs(sum(a*s for a, s in zip(v, signs))) >= abs(sum(v))
                      for signs in product((-1, 1), repeat=len(v)))
        print(label, 'dates', len(v), 'mean', float(mean(v)), 'omit', float(min(omit)),
              float(max(omit)), 'sign reference', extreme, '/', 2**len(v))


def assignments(best, traces):
    return {(k, w['row'], state(traces, w['tag'], w['t']), regular(o),
             o['t'] < w['t'], o['t'] == w['t']) for k, (w, o) in best.items()}


def directed(rows, pairs, marks, shift):
    windows = {}
    for key, (anchor, original, _) in pairs.items():
        if not shift:
            windows[key] = (anchor, original, 0)
            continue
        # Rebuild eligible windows around the original mode for the two decoys.
        a, b = key
        left = [x for x in rows if x['tag'] == a and x['n'] >= 3 and min(x['gaps']) > 0]
        right = [x for x in rows if x['tag'] == b and x['n'] >= 3 and min(x['gaps']) > 0]
        keep = [(x, y) for x in left for y in right if x['n'] == y['n']
                and abs(y['t']-x['t']-anchor-shift) <= pr.WINDOW
                and all(abs(u-v) < pr.TOL for u, v in zip(x['gaps'], y['gaps']))]
        windows[key] = (anchor+shift, keep, 0)
    links, _ = pr.direct(windows, marks)
    ids = [(l['ra'], l['rb']) if l['s'] < 0 else (l['rb'], l['ra'])
           for group in links.values() for l in group]
    count = Counter(i for pair in ids for i in pair)
    print('shift', shift, 'directed', len(ids), 'reused rows', sum(n > 1 for n in count.values()))
    return ids, {a: b for a, b in ids if count[a] == count[b] == 1}


def d2(context, rows, traces, pairs, ids, full):
    seen, states = set(), Counter()
    lines = set()
    date_ok = supported = 0
    for w, o in context:
        if o['row'] in seen:
            continue
        a = w['tag']
        for b in TAGS:
            same = traces[a][0] == traces[b][0]
            if a == b or not (same if full else a[:2] == b[:2]):
                continue
            candidates = [x for x in rows if x['tag'] == b and x['wearer']
                          and abs(o['t']-x['t']) < .2]
            own = state(traces, b, o['t'])
            if not candidates or own == 'missing':
                continue
            seen.add(o['row'])
            st = state(traces, a, w['t'])
            states[st, own, int(regular(o))] += 1
            date_ok += int(same)
            supported += int(any((o['row'], c['row']) in ids for c in candidates))
            key = tuple(sorted((a, b)))
            anchor = pairs[key][0]*(1 if a < b else -1) if key in pairs else None
            for c in candidates:
                lines.update((o['row'], c['row']))
                print('D2', 'date' if full else 'original', w['row'], st, own, int(regular(o)),
                      'B-A', c['t']-o['t'], 'anchor', anchor)
                for x in (o, c):
                    print(x['row'], x['tag'], traces[x['tag']][0], x['t'], x['n'], x['gaps'][:4])
            break
    print('D2', 'date' if full else 'original', len(seen), 'same date', date_ok,
          'directed', supported, 'cells', dict(states))
    return lines


def calendar(root, index, traces, lines):
    """Check dates via the #297 crosswalk without silently resolving ambiguous keys."""
    keys, dates, timing = defaultdict(set), defaultdict(set), defaultdict(list)
    path = root/'S19A/roles.csv'
    if not path.exists():
        path = root/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    if hashlib.sha256(path.read_bytes()).hexdigest() != pr.HASHES['S19A/dswp-2014-2016-retagged-maor-2025.csv']:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            keys[r['REC'], round(float(r['TsTo']), 3), int(r['nClicks'])].add(r['codaNUM2018'])
            timing[r['Tag'], Decimal(r['TsTo']), int(r['nClicks'])].append(r)
    with pr.checked(root, 'S01/DominicaCodas.csv').open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            dates[r['codaNUM2018']].add(r['Date'].replace('/', '-'))
    with pr.checked(root, 'S01/sperm-whale-dialogues.csv').open(newline='') as f:
        source = {i: r for i, r in enumerate(csv.DictReader(f), 2) if i in lines}
    for i in sorted(lines):
        r = index[i]
        ids = keys[r['rec'], round(r['t'], 3), r['n']]
        values = dates[next(iter(ids))] if len(ids) == 1 else set()
        day = traces[r['tag']][0].strftime('%d-%m-%Y')
        print('calendar', i, day, sorted(values), 'abstain' if len(values) != 1 else day in values)
        if len(values) != 1:
            # Post hoc metadata diagnostic only. Preserve the strict-key abstention.
            s = source[i]
            options = timing['sw'+r['tag'], Decimal(s['TsTo']), r['n']]
            exact = [c['codaNUM2018'] for c in options if all(
                Decimal(s[f'ICI{k}']) == Decimal(c[f'ICI{k}']) for k in range(1, r['n']))]
            print('post hoc', i, 'options', len(options), 'exact', exact,
                  sorted(dates[exact[0]]) if len(exact) == 1 else 'abstain')


def prefixes(root):
    """Reconstruct the #513 match using only the first four marks per row."""
    tags, times, gaps, bad = defaultdict(list), {}, {}, set()
    tol = Decimal('.002')
    with pr.checked(root, 'S01/sperm-whale-dialogues.csv').open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tags[r['REC'][2:6]].append(i)
            times[i] = Decimal(r['TsTo'])
            gaps[i] = tuple(takewhile(lambda x: x > 0, (Decimal(r[f'ICI{j}']) for j in (1, 2, 3))))
    for rows in tags.values():
        marks = sorted((t, i) for i in rows for t in accumulate(gaps[i], initial=times[i]))
        for k, (t, i) in enumerate(marks):
            for j in range(k+1, len(marks)):
                u, other = marks[j]
                if u-t > tol:
                    break
                if i != other:
                    bad.update((i, other))

    def unique(links):
        count = Counter(i for pair in links for i in pair)
        return [(i, j) for i, j in links if count[i] == count[j] == 1]

    pool = []
    for a, b in combinations(sorted(tags), 2):
        if a[:3] != b[:3]:
            continue
        candidates = [(i, j) for i, j in product(tags[a], tags[b])
                      if len(gaps[i]) == len(gaps[j]) == 3 and
                      all(abs(u-v) < tol for u, v in zip(gaps[i], gaps[j]))]
        votes = Counter(round(times[j]-times[i]) for i, j in candidates).most_common(2)
        if not votes or votes[0][1] < 5 or len(votes) == 2 and votes[0][1] == votes[1][1]:
            continue
        window = [(i, j) for i, j in candidates if abs(times[j]-times[i]-votes[0][0]) <= Decimal('1.5')]
        pool.extend((i, j) for i, j in unique(window) if i not in bad and j not in bad)
    locked = sorted(unique(pool))
    digest = hashlib.sha256(''.join(f'{i}/{j}\n' for i, j in locked).encode()).hexdigest()
    if digest != 'aa0c29073e0c9b87f5cc99d099703eea31385df81435da2b5ee33810b6349e65':
        raise ValueError('Check #513 prefix links')
    print('prefix lock', len(locked), digest)
    return locked


def report(matches, traces, label, offsets=None):
    cells = defaultdict(lambda: defaultdict(list))
    for w, o, b in matches:
        tag = w['tag']
        delta = (offsets or {}).get(tag, 0)
        at = o['t'] if label == 'at companion' else w['t']
        first = state(traces, tag, at+delta)
        own = state(traces, b['tag'], b['t']+(offsets or {}).get(b['tag'], 0))
        cells[traces[tag][0]][first, own].append(regular(o))
        if label == 'native':
            print('rows', w['row'], o['row'], b['row'], tag, b['tag'], first, own,
                  'regular', int(regular(o)), int(regular(b)), 'wearer minus companion', w['t']-o['t'])
    diffs = []
    for day, d in sorted(cells.items()):
        print(label, day, {k: (sum(v), len(v)) for k, v in d.items()})
        if label == 'native':
            print('later wearer', day, sum(w['t'] > o['t'] for w, o, _ in matches
                                           if traces[w['tag']][0] == day))
        if min(len(d['D', 'L']), len(d['L', 'L'])) >= 3:
            diffs.append(mean(d['D', 'L'])-mean(d['L', 'L']))
    print(label, 'eligible dates', len(diffs), 'differences', diffs)
    if len(diffs) >= 2:
        print('mean', mean(diffs), 'retained', mean(diffs) >= .20 and min(diffs) > 0)
    else:
        print('inconclusive')


def main(root, extra):
    rows, traces = pr.read(root), sensors(root)
    index = {r['row']: r for r in rows}
    context = list(contexts(rows, traces))
    best = h8(context, traces)
    scoped = h8(contexts(rows, traces, scoped=True), traces)
    old, new = assignments(best, traces), assignments(scoped, traces)
    for name, pool in [('original', old), ('REC', new)]:
        print(name, 'companion first, tied, wearer first', sum(x[-2] for x in pool),
              sum(x[-1] for x in pool), sum(not any(x[-2:]) for x in pool))
    print('REC correction, preserved', len(old & new), 'removed', sorted(old-new),
          'added', sorted(new-old))
    for k in sorted(set(best) & set(scoped)):
        if best[k][0]['row'] != scoped[k][0]['row']:
            print('changed', k, 'companion minus wearer (s), old then new',
                  *(round(index[k]['t']-panel[k][0]['t'], 4) for panel in (best, scoped)))
    by_date(scoped, traces)

    def check_mates(name, eligible):
        def triples(mapping):
            return {(k, mapping[k][0]['row'], m) for k, m in eligible
                    if k in mapping and index[m]['tag'] in traces}
        before, after = triples(best), triples(scoped)
        print(name, 'triples unchanged', len(before & after),
              'removed', sorted(before-after), 'added', sorted(after-before))
        if after != before:
            report([(*scoped[k], index[m]) for k, _, m in after], traces, name+' corrected')

    pairs, _, marks = pr.link(rows)
    for shift in (0, -30, 30):
        ids, mates = directed(rows, pairs, marks, shift)
        kept = [(*best[k], index[m]) for k, m in mates.items()
                if k in best and index[m]['tag'] in traces]
        print('H8 matched', len(kept), 'of', len(best))
        if shift:
            continue
        check_mates('full', mates.items())
        print('H8 not linked', len(best)-len(kept), 'by reason',
              dict(Counter('no unique directed link' if k not in mates else 'no second sensor'
                           for k in best if k not in mates or index[mates[k]]['tag'] not in traces)))
        lines = d2(context, rows, traces, pairs, ids, False)
        d2(context, rows, traces, pairs, ids, True)
        original = {(o['row'], b['row']) for w, o, b in kept}
        print('distinct contexts', len({w['row'] for w, o, b in kept}))
        print('later wearer', sum(w['t'] > o['t'] for w, o, _ in kept),
              'regularity disagreement', sum(regular(o) != regular(b) for _, o, b in kept))
        report(kept, traces, 'native')
        report(kept, traces, 'at companion')
        report(kept, traces, '091a +11.27', {'091a': 11.27})
        report(kept, traces, '091b -11.27', {'091b': -11.27})
        report([x for x in kept if not x[0]['tag'].startswith('091')], traces, 'without 091')
    if extra:
        calendar(root, index, traces, lines)
        directed_prefixes = {(k, m) for i, j in prefixes(root) for k, m in ((i, j), (j, i))
                             if not index[k]['wearer'] and index[m]['wearer']}
        check_mates('prefix', directed_prefixes)
        alternate = {(k, m) for k, m in directed_prefixes if k in best and index[m]['tag'] in traces}
        panel = [(*best[k], index[m]) for k, m in sorted(alternate)]
        print('prefix', len(panel), 'shared', len(original & alternate),
              'dropped', sorted(original-alternate), 'added', sorted(alternate-original))
        print('short B', sum(b['n'] < 5 for w, o, b in panel), 'disagree',
              sum(regular(o) != regular(b) for w, o, b in panel if b['n'] >= 5))
        report(panel, traces, 'prefix')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path)
    ap.add_argument('--extra', action='store_true', help='calendar crosswalk and #513 match')
    args = ap.parse_args()
    main(args.data, args.extra)
