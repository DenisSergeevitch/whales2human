"""Recount elapsed and future clicks in the 200 ms forecast of #5825."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

WORDS = '779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9'
CALLS = ['654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f',
         'ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5']
WAITS = [200, 100, 125, 150, 175, 250, 300]


def read(path, expected):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError('need the version in plan.md')
    for line, r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()), 2):
        if r['deployment'] == 'dep04_s9' and r['file'][:8] >= '20200402':
            print('Excluded repeated file row', Path(path).name, line)
            continue
        r['line'] = f'{Path(path).name}:{line}'
        r['start_us'] = int(Decimal(r['start'])*1000000)
        yield r


def index(data):
    by_file = defaultdict(list)
    for r in data:
        by_file[r['sea'], r['deployment'], r['file']].append(r)
    return by_file


def nearby(indexed, r):
    return [q for q in indexed[r['sea'], r['deployment'], r['file']]
            if abs(q['start_us']-r['start_us']) <= 2100]


def blocks(rows):
    parent = {}

    def root(d):
        while d != parent.setdefault(d, d):
            d = parent[d]
        return d

    for r in rows:
        d, key = root(r['file'][:8]), root('enc-'+r['encounter'])
        parent[max(d, key)] = min(d, key)
    return {r['line']:root(r['file'][:8]) for r in rows}


def link(data, words, calls):
    totals = Counter()
    linked = []
    for r in data:
        if r['kind'] != 'table':
            totals[r['kind']] += 1
            continue
        candidates = nearby(calls, r)
        if not any(c['start'] == r['start'] for c in candidates):
            totals['no exact start'] += 1
            continue
        if len(candidates) != 1 or len(nearby(words, r)) != 1:
            totals['ambiguous'] += 1
            continue
        c, = candidates
        g = [int(Decimal(x)*1000) for x in c['gaps_ms'].split()]
        if (c['encounter'] != r['encounter'] or c['clicks'] != r['clicks']
                or len(g)+1 != int(c['clicks']) or min(g) <= 0):
            totals['inconsistent'] += 1
            continue
        times = list(accumulate(g, initial=0))
        linked.append((r, c, times))
        totals['linked'] += 1
    print('Panel', dict(totals))
    return linked


def remaining(times, when):
    delta, bound = [], []
    for i, t in enumerate(times):
        delta.append(t-when)
        bound.append(600 + 50*i)
    return tuple(sum(x > sign*b for x, b in zip(delta, bound)) for sign in (1, 0, -1))


def check(c, r, wait, tol):
    """Independent decimal comparison of absolute file times in seconds."""
    t = Decimal(c['start'])
    times = [t]
    for s in c['gaps_ms'].split():
        t += Decimal(s)/1000
        times.append(t)
    word = Decimal(r['start']) + Decimal(r[f'said_{wait}']) + Decimal(tol)/1000000
    counts = []
    for sign in (1, 0, -1):
        n = 0
        for i in range(len(times)-1, -1, -1):
            limit = word + sign*(Decimal('.0006') + Decimal('.00005')*i)
            if times[i] > limit:
                n += 1
        counts.append(n)
    return tuple(counts)


def score(linked, component, wait, tolerance=0):
    result = defaultdict(Counter)
    examples = set()
    for r, c, times in linked:
        when = int(Decimal(r[f'said_{wait}'])*1000000) + tolerance
        old = int(r[f'left_{wait}'])
        lo, now, hi = remaining(times, when)
        assert (lo, now, hi) == check(c, r, wait, tolerance)
        assert 0 <= lo <= now <= hi <= len(times)
        out = result[component[r['line']]]
        out['n'] += 1
        out['over'] += old > hi
        out['under'] += old < lo
        out['gain'] += old > 2 and hi <= 2
        out['loss'] += old <= 2 and lo > 2
        out['ended'] += old > 0 and hi == 0
        out['ongoing'] += old == 0 and lo > 0
        for key, x in [('print', old), ('nom', now)]:
            out[key+'_hit'] += x <= 2
            out[key+'_end'] += x == 0
            out[key+'_one_two'] += 1 <= x <= 2
        out['min_hit'] += hi <= 2
        out['max_hit'] += lo <= 2
        out['min_end'] += hi == 0
        out['max_end'] += lo == 0
        out['min_one_two'] += lo >= 1 and hi <= 2
        out['max_one_two'] += hi >= 1 and lo <= 2
        if wait != 200 or tolerance or lo <= old <= hi:
            continue
        for reason, flag in [('more printed', old > hi), ('fewer printed', old < lo),
                             ('gain', old > 2 >= hi), ('loss', old <= 2 < lo),
                             ('ended', old > 0 and hi == 0)]:
            if flag and reason not in examples:
                examples.add(reason)
                i = len(times) - old if old > hi else len(times)-old-1
                print('Witness', reason, r['line'], c['line'], 'printed', old,
                      'now', (lo, now, hi), 'warning ms', when/1000,
                      'click', i+1, 'ms', times[i]/1000,
                      'slack upper/lower ms', (times[i]-when+600+50*i)/1000,
                      (times[i]-when-600-50*i)/1000)
    total = Counter()
    for v in result.values():
        total.update(v)
    fields = 'n over under gain loss ended ongoing'.split()
    print('Wait/extra ms', wait, tolerance/1000,
          *(f'{k}={total[k]}' for k in fields))
    for k in ('hit', 'end', 'one_two'):
        print(k, 'printed/nominal/min/max',
              *(total[p+'_'+k] for p in ('print', 'nom', 'min', 'max')))
    if wait == 200 and not tolerance:
        print('Blocks: first file date,', ' '.join(fields))
        for d, v in sorted(result.items()):
            print(d, *(v[k] for k in fields))
        if len(result) > 1:
            largest = min(result, key=lambda d: (-result[d]['n'], d))
            for k in fields:
                drops = [total[k]-v[k] for v in result.values()]
                print('omit one', k, min(drops), max(drops), 'without largest',
                      largest, total[k]-result[largest][k])



def ordering(data):
    """Post hoc check within words.csv alone. Even without a linked
    final track, later times cannot have more clicks left on one track.
    Two 1 ms time bins are disjoint if their centers differ by >1 ms.
    """
    for kind in ('table', 'not in table'):
        rows = [r for r in data if r['kind'] == kind]
        bad = []
        for r in rows:
            readings = [(int(Decimal(r[f'said_{w}'])*1000), int(r[f'left_{w}']))
                        for w in WAITS]
            if any(t+1 < u and a < b for t, a in readings for u, b in readings):
                bad.append(r['line'])
        print('Post hoc disjoint times', kind, len(bad), 'of', len(rows),
              'first case', bad[:1])


def main():
    assert remaining([0, 100000, 200000], 100000) == (1, 1, 2)
    assert remaining([0, 100000, 200000], 199300) == (0, 1, 1)
    assert remaining([0, 100000, 200000], 200700) == (0, 0, 0)
    words = list(read(sys.argv[1], WORDS))
    calls = index(r for i, sha in enumerate(CALLS, 1)
                  for r in read(f'experiments/own-clicks/calls-{i}.csv', sha))
    wi = index(words)
    for sea in ('gulf', 'pacific'):
        data = [r for r in words if r['sea'] == sea]
        print(sea, 'table encounters, dates',
              len({r['encounter'] for r in data if r['kind']=='table'}),
              len({r['file'][:8] for r in data if r['kind']=='table'}))
        ordering(data)
        component = blocks([r for r in data if r['kind']=='table'])
        linked = link(data, wi, calls)
        for label, group in [('all', linked), ('paired', [x for x in linked if x[0]['w01_left']])]:
            print(sea, label, 'linked encounters, dates',
                  len({r['encounter'] for r, _, _ in group}),
                  len({r['file'][:8] for r, _, _ in group}))
            for wait in WAITS:
                score(group, component, wait)
            score(group, component, 200, 1600)


if __name__ == '__main__':
    main()
