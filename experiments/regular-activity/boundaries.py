"""Post-score sensitivity to very short RC marks. See BOUNDARIES.md."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import gzip
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import replay, qr, estimate
from projection import projection
from detector import train, rigid, overlap, starts, hits
from inputs import ref, labels, load, verify, ROOT
import numpy as np

LOW = Decimal('1.2')


def endpoints(row):
    start, d = Decimal(row['sfromtot']), Decimal(row['duration'])
    return row['ind'], round(start*1000), round((start+d)*1000)


def read_rc():
    path = ROOT/'experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz'
    with gzip.open(path, 'rt') as f:
        return {i: row for i, row in enumerate(csv.DictReader(f), 2) if row['label'] == 'RC'}


def compare(folder, raw):
    path = folder/'S299R/Supplement_data.csv'
    verify(path, '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    with path.open(encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['label'] == 'RC']

    def passed(r):
        return 5 < Decimal(r['ClickN']) <= 5*Decimal(r['duration'])

    first = {}
    for r in rows:
        first.setdefault((r['ind'], Decimal(r['sfromtot'])), r)
    unique = list(first.values())
    for name, view in [('all', rows), ('deduplicated', unique)]:
        print(name, 'RC rows, excluded by full rule', len(view), sum(not passed(r) for r in view))
    a = Counter(map(endpoints, unique))
    b = Counter(map(endpoints, raw.values()))
    print('year tags rows unmatched ambiguous matched, matched below 1.2 s fail/pass, remaining fail/pass')
    for year in sorted({r['ind'][:4] for r in unique}):
        subset = [r for r in unique if r['ind'].startswith(year)]
        counts = Counter()
        for r in subset:
            key = endpoints(r)
            if not b[key]:
                counts['unmatched'] += 1
            elif a[key] != 1 or b[key] != 1:
                counts['ambiguous'] += 1
            else:
                counts['matched'] += 1
                counts[Decimal(r['duration']) < LOW, passed(r)] += 1
        print(year, len({r['ind'] for r in subset}), len(subset), counts['unmatched'],
              counts['ambiguous'], counts['matched'],
              *(counts[d, p] for d in (True, False) for p in (False, True)))


    calls = {}
    for r in unique:
        key = endpoints(r)
        assert calls.setdefault(key, passed(r)) == passed(r)
    return calls


def filtered(raw, keep, tags):
    data = defaultdict(list)
    for i, row in raw.items():
        if i in keep and row['ind'] in tags:
            k, a, b = endpoints(row)
            data[k].append((a, b))
    return {k: [(s.start, s.end) for s in ref.merge_spans(
                [ref.Span(a, b, j, j) for j, (a, b) in enumerate(sorted(data[k]))])]
            for k in tags}


def short_cases(events, marks, eligible):
    result = []
    for t in events:
        if np.any(abs(eligible-t) <= 2000):
            continue
        i = min(range(len(marks)), key=lambda j: abs(t-marks[j][0]))
        if i and abs(marks[i][0]-t) <= 2000 and marks[i][0]-marks[i-1][1] < 20000:
            result.append(t)
    return np.array(result, dtype=np.int64)


def measurement(folder, raw, rules):
    rc = labels()
    _, lists = load(folder, rc)
    clicks = {k: np.asarray(ts, dtype=np.int64) for k, ts in lists.items()}
    tags = sorted(rc.keys() & clicks.keys())
    test = [k for k in tags if k[2:4] in ('17', '19')]
    model = train([k for k in tags if int(k[2:4]) <= 16], rc, clicks)
    trials = {name: filtered(raw, keep, test) for name, keep in rules.items()}
    assert trials['all'] == {k: rc[k] for k in test}
    inputs = {}
    counts = defaultdict(Counter)
    for k in test:
        ts = clicks[k]
        bounds = overlap(rc[k], ts)
        expected = starts(rc[k], *bounds)
        learned = starts(estimate(model, ts, ts[-1]+21000), *bounds)
        fixed = starts(rigid(ts), *bounds)
        missing = short_cases(learned, rc[k], expected)
        if k.startswith('sw17'):
            inputs[k] = (bounds, learned, fixed, missing)
        for name, marks in trials.items():
            targets = starts(marks[k], *bounds)
            for year in (k[:4], 'pooled'):
                counts[year, name].update(rc=len(targets), learned=len(learned), rigid=len(fixed),
                                          lt=hits(learned, targets), rt=hits(fixed, targets),
                                          short=len(missing), recovered=hits(missing, targets))
    print('year filter RC learned n/hit/recall/precision rigid n/hit/recall/precision short recovered')
    for (year, name), row in counts.items():
        def ratio(a, b):
            return f'{a/b:.5f}' if b else 'NA'
        def scores(m, n):
            return row[m], row[n], ratio(row[n], row['rc']), ratio(row[n], row[m])
        print(year, name, row['rc'], *scores('learned', 'lt'), *scores('rigid', 'rt'),
              row['short'], row['recovered'])
    r = counts['pooled', 'all']
    assert (r['rc'], r['lt'], r['rt'], r['short']) == (1255, 752, 741, 709)
    return inputs


def forecast(folder, rules):
    path = folder/'Supplementary_data.Rdata'
    source, _ = ref.load_sources(path)
    other, _ = qr.load_all_inputs(path)
    views = {}
    for name, keep in rules.items():
        left = {k: [s for s in v if s.first_row in keep] for k, v in source[0].items()}
        right = {k: [s for s in v if s[2] in keep] for k, v in other[0].items()}
        view, check = (left, *source[1:]), (right, *other[1:])
        fit, alternative = [], []
        for g in ref.COMP_GROUPS:
            rows = ref.collect_group(view, g, 0, True)['scored']
            test = qr.scan_collect_group(check, g, dict(qr.PAIRS)[g], 0, True)[1]
            assert len(rows) == len(test)
            for r, s in zip(rows, test):
                assert all(r[k] == s[k] for k in ('key', 'h', 'c', 'sound', 'y'))
            fit.extend(rows)
            alternative.extend(test)
        views[name] = view, check, fit, alternative

    def summary(name, ev):
        if not ev:
            print(name, 'empty')
            return
        stats = ref.weighted_losses(ev)
        print(name, len(ev), sum(z['sound'] == 'restart' for z in ev),
              *(f'{x:.8f}' for x in (stats['C'], stats['F'], stats['C']-stats['F'])),
              sum((z['p']['C'] >= .5) != (z['p']['F'] >= .5) for z in ev))

    print('fit target train n/restarts common changed')
    print('panel n restarts C F gain flips')
    for fit, target in [('all', 'all')]+[(a, b) for r in ('positive', 'at_least_1.2s')
                                         for a, b in ((r, 'all'), ('all', r), (r, r))]:
        data, check = views[target][:2]
        a, b = views[fit][2:]
        _, ev = replay('241', ref.GROUPS['241'], data, check, a, b)
        if fit == target == 'all':
            gold = ev
        original = {z['key']: z['sound'] for z in gold}
        keys = set(original) & {z['key'] for z in ev}
        print(fit, target, len(a), sum(r['sound'] == 'restart' for r in a), len(keys),
              sum(z['sound'] != original[z['key']] for z in ev if z['key'] in keys))
        summary('target', ev)
        summary('original_shared', [z for z in gold if z['key'] in keys])
        summary('current_shared', [z for z in ev if z['key'] in keys])


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    raw = read_rc()
    rules = {'all': set(raw), 'positive': {i for i, r in raw.items() if Decimal(r['duration']) > 0},
             'at_least_1.2s': {i for i, r in raw.items() if Decimal(r['duration']) >= LOW}}
    calls = compare(folder, raw)
    inputs = measurement(folder, raw, rules)
    forecast(folder, rules)
    projection(inputs, list(map(endpoints, raw.values())), calls)
