"""Rebuild links and bounds independently of coverage.py and its matching code."""
import calendar
import csv
import gzip
import hashlib
import importlib.util
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import accumulate
from math import exp, fsum, log
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('earlier', ROOT/'forward-pace/audit.py')
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
SITES = ('2022', '2023', '2024', 'georges2023')


def read(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt') as f:
        return list(csv.DictReader(f))


def supplementary(name):
    site = 'AE22023-705' if name == 'georges2023' else name
    root = ROOT/'whale-minutes'
    days = [r for r in read(root/'days.csv') if r['recorder'] == site]
    kind = {r['day']: r['kind'] for r in days}
    rows = read(root/'recordings'/(site+'.csv.gz'))
    fit = {r['recording']: int(r['fit'] or -1) for r in rows}
    assert len(kind) == len(days) and len(fit) == len(rows)
    for line, r in enumerate(read(root/'whales'/(site+'.csv.gz')), 2):
        rec = r['recording']
        stamp = datetime.strptime(rec, '%Y%m%dT%H%M%SZ')
        day = kind[stamp.strftime('%Y%m%d')]
        if not (day in ('', 'sperm') and fit[rec] >= 70 and int(r['steady']) >= 60
                and 0.5 <= float(r['uneven']) < 10 and float(r['interval']) > 0):
            continue
        us = Fraction(r['pulses'] or '0') * 1000
        assert us.denominator == 1
        if 4300 < us < 9000:
            yield SimpleNamespace(t=calendar.timegm(stamp.timetuple()), line=line,
                                  x=int(us), known=bool(day), angle=Fraction(r['bearing']),
                                  left=int(r['first']), right=int(r['last']), y=float(r['interval']))


def pick(rows, peak):
    # Flat candidate list, integer µs. Only the earliest group matters.
    candidates = sorted((r.t, r.line, r) for r in rows if abs(r.x-peak) <= 105)
    if not candidates:
        return 'none', None
    if len(candidates) > 1 and candidates[0][0] == candidates[1][0]:
        return 'multiple', None
    r = candidates[0][2]
    return ('unique', r) if abs(r.x-peak) <= 94 else ('rounding', None)


def rebuild():
    result, checks = [], defaultdict(Counter)
    for name, data in earlier.independently_read():
        rows = list(supplementary(name)) if name in SITES else []
        forecasts = list(earlier.forecast(data))
        for b, a, local in forecasts:
            status, old = earlier.find(data, b.t, b.x, 1)
            prior = [(u, v, z) for u, v, z in forecasts if u.t <= b.t - 86400]
            donor = max(prior, key=lambda item: (item[0].t, -item[0].number), default=None)
            h = b.p + .3*(local-b.p)
            delta = (a.p-local)/5
            week = (datetime.fromisoformat(b.date) - timedelta(
                days=datetime.fromisoformat(b.date).weekday())).date().isoformat()
            case = SimpleNamespace(name=name, b=b, a=a, h=h, q=h+delta, L=abs(delta)*100,
                                   late=.7*b.last+.3*local, week=week, status=status, old=old,
                                   new=None, stage='outside', pair=None, d=None)
            if donor:
                case.d = h + (donor[1].p-donor[2])/5
            result.append(case)
            if name not in SITES:
                continue
            future = [w for w in rows if b.t+720 < w.t < b.t+5400]
            case.stage, case.new = pick(future, b.x)
            if old:
                continue
            variants = {'sperm': pick([w for w in future if w.known], b.x)[1]}
            for key, offset in [('earlier', 60), ('later', -60)]:
                t = b.t + offset
                variants[key] = pick([w for w in rows if t+720 < w.t < t+5400], b.x)[1]
            if donor:
                variants['donor'] = pick(future, donor[0].x)[1]
            for key, w in variants.items():
                checks[key][str(int(case.new is not None)) + str(int(w is not None))] += 1
                if key != 'donor' and w and case.new and w.line != case.new.line:
                    checks[key]['different'] += 1
            here = [r for r in rows if r.t == b.t]
            case.pair = [pick(here, v.x)[1] for v in (a, b)]
    return result, checks


def reason(c, cases):
    if c.old:
        return 'parent'
    if not c.new:
        return c.stage
    a, b = c.pair
    if not a or not b or a.line == b.line:
        return 'index_peaks'
    if abs((a.angle-b.angle+180) % 360 - 180) < 15:
        return 'index_bearing'
    if max(a.left, b.left) + 60 > min(a.right, b.right):
        return 'index_overlap'
    others = [u for u in cases if u.name == c.name and u is not c]
    if any(u.new and u.new.line == c.new.line for u in others):
        return 'reused'
    if any(u.old and u.old.t == c.new.t and abs(u.old.x-c.new.x) <= 105 for u in others):
        return 'old_target'
    return 'ambiguous_parent' if c.status == 'ambiguous' else 'added'


def close(a, b):
    assert abs(float(a)-b) < 1e-8, (a, b)


def compare(cases, ledger):
    saved = {(r['deployment'], int(r['B'])): r for r in ledger}
    assert len(saved) == len(cases) == len(ledger) == 386
    for c in cases:
        c.guard = reason(c, cases)
        r = saved.pop((c.name, c.b.line))
        assert (int(r['A']), r['date'], r['week']) == (c.a.line, c.b.date, c.week)
        assert (r['parent'], r['second'], r['guard']) == (c.status, c.stage, c.guard)
        assert r['original_line'] == (str(c.old.line) if c.old else '')
        assert r['second_line'] == (str(c.new.line) if c.new else '')
        close(r['L'], c.L)
        c.y = c.old.p if c.old else log(c.new.y) if c.guard == 'added' else None
        if c.y is None:
            assert r['gain'] == ''
        else:
            c.g = 100*(abs(c.h-c.y)-abs(c.q-c.y))
            close(r['gain'], c.g)
            assert abs(c.g) <= c.L + 1e-10
    assert not saved


def allowed(c, mode):
    return {'original': False, 'guarded': c.guard == 'added',
            'generous': c.stage in ('unique', 'multiple', 'rounding'),
            'all_four': c.name in SITES, 'other_five': c.name not in SITES}[mode]


def ceiling(rows, mode, fixed, by_date=False):
    counts = Counter(c.b.date for c in rows)
    values = []
    for c in rows:
        value = c.g if c.old and fixed else c.L if c.old or allowed(c, mode) else -c.L
        values.append(value / counts[c.b.date] if by_date else value)
    return fsum(values)/(len(counts) if by_date else len(rows))


def inspect_limits(cases, limits):
    mode_keys = ['original', 'guarded', 'generous', 'all_four', 'other_five']
    freq = Counter(c.b.date for c in cases if c.old)
    busiest = min(freq, key=lambda day: (-freq[day], day))
    assert limits['busiest'] == busiest
    for label in ('by_issue', 'by_date', 'omit_busiest'):
        rows = [c for c in cases if label != 'omit_busiest' or c.b.date != busiest]
        for mode in mode_keys:
            entry = limits[label][mode]
            assert entry['extra'] == sum(not c.old and allowed(c, mode) for c in rows)
            for k in ('fixed', 'perfect'):
                close(entry[k], ceiling(rows, mode, k == 'fixed', label == 'by_date'))
    for mode in mode_keys[:3]:
        need = limits['needed'][mode]
        gaps = [c for c in cases if not c.old and not allowed(c, mode)]
        for unit in ('issues', 'dates'):
            blocks = defaultdict(list)
            for c in gaps:
                blocks[c.b.date if unit == 'dates' else (c.name, c.b.line)].append(c.L)
            keys = sorted(blocks, key=lambda v: (-fsum(blocks[v]), v))
            prefix = list(accumulate([2*fsum(blocks[v]) for v in keys], initial=0))
            for k in ('perfect', 'fixed'):
                margin = ceiling(cases, mode, k == 'fixed') * len(cases)
                idx = bisect_right(prefix, -margin)
                ref = need[unit][k]
                assert idx == ref['units'] and sum(len(blocks[v]) for v in keys[:idx]) == ref['cases']
                close(ref['after'], (prefix[idx]+margin)/len(cases))
                if idx:
                    close(ref['before'], (prefix[idx-1]+margin)/len(cases))
    print('Minimum issues to cross zero, perfect / retaining measured gains:',
          *(limits['needed']['original']['issues'][k]['units'] for k in ('perfect', 'fixed')))


def inspect_group(cases, row):
    assert int(row['n']) == len(cases)
    for mode, prefix in [('original', ''), ('guarded', 'guarded_'), ('generous', 'generous_')]:
        for k in ('perfect', 'fixed'):
            close(row[prefix+k], ceiling(cases, mode, k == 'fixed'))
    for key, supp in [('old', False), ('supp', True)]:
        known = [c for c in cases if c.old or (supp and c.guard == 'added')]
        for name, sign in [('lo', -1), ('hi', 1)]:
            total = fsum(c.g if c.old or (supp and c.guard == 'added') else sign*c.L
                         for c in cases)
            close(row[key+'_'+name], total/len(cases))
        if known:
            close(row[key+'_mean'], fsum(c.g for c in known)/len(known))


def check(folder):
    for pin in (ROOT/'pace-coverage/inputs.sha256').read_text().splitlines():
        sha, name = pin.split()
        with (ROOT/name).open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == sha
    cases, tests = rebuild()
    compare(cases, read(folder/'cases.csv'))
    result = json.loads((folder/'summary.json').read_text())
    assert dict(tests) == result['tests']
    assert Counter(c.guard for c in cases if not c.old) == result['guard']
    ctrl = result['positive_control']
    covered = [c for c in cases if c.old and c.name in SITES]
    hits = [c for c in covered if c.new]
    same = [c for c in hits if c.new.t == c.old.t]
    assert [len(covered), len(hits), len(same)] == [ctrl[k] for k in ['covered','unique','same_file']]
    for group, key in [(hits, 'close'), (same, 'same_file_close')]:
        assert sum(.98*exp(c.old.p) <= c.new.y <= 1.02*exp(c.old.p) for c in group) == ctrl[key]
    print('Rebuilt', len(cases), 'issues, parent links, second assignments and guards')
    old = [c for c in cases if c.old]
    added = [c for c in cases if c.guard == 'added']
    later = [c for c in cases if c.name in ('2023', '2024') and c.y is not None]
    for key, group in [('original', old), ('additions', added), ('combined', old+added),
                       ('later_entrance', later)]:
        target = result[key]
        assert len(group) == target['n']
        counts = Counter(c.b.date for c in group)
        close(target['equal_measured_date'], fsum(c.g/counts[c.b.date] for c in group)/len(counts))
        assert len({(c.name, c.b.t) for c in group}) == target['issue_files']
        assert len({(c.name, (c.old or c.new).t) for c in group}) == target['target_files']
        assert sum(c.g > 1e-10 for c in group) == target['wins']
        assert sum(c.g < -1e-10 for c in group) == target['misses']
        close(target['gain'], fsum(c.g for c in group)/len(group))
        donors = [c for c in group if c.d is not None]
        assert len(donors) == target['donor_n']
        for part, attrs, field in [(group, ['h','q','b','late'], 'H_Q_B_late'),
                                   (donors, ['h','q','d'], 'H_Q_displaced')]:
            for attr, val in zip(attrs, target[field], strict=True):
                loss = fsum(abs(c.y-(c.b.p if attr == 'b' else getattr(c, attr))) for c in part)
                close(val, 100*loss/len(part))
        print(key, len(group), 'mean gain', f"{target['gain']:+.6f}")
    inspect_limits(cases, result['limits'])
    inspect_group(cases, result['totals'])
    stats = read(folder/'groups.csv')
    groups = {'date': lambda c: c.b.date, 'week': lambda c: c.week, 'deployment': lambda c: c.name}
    for row in stats:
        test = groups[row['unit'].removeprefix('omit_')]
        omit = row['unit'].startswith('omit_')
        inspect_group([c for c in cases if (test(c) == row['group']) != omit], row)
    print(len(stats), 'groups and omissions checked')
    for m in ('original', 'guarded', 'generous'):
        print(m, 'ceiling', f'{ceiling(cases, m, False):+.9f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    check(Path(sys.argv[1]))
