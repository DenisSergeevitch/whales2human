"""T-3333. Could the original lower bound have passed, even with perfect scores?"""
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / 'forward-pace'))
import tracks  # Original T-2930 issue rule, without changes.

SECOND = {'2022': '2022', '2023': '2023', '2024': '2024', 'georges2023': 'AE22023-705'}
POSSIBLE = D('0.1055')
CERTAIN = D('0.0945')  # Only with respect to rounding, never identity.


def verify():
    lines = (HERE / 'inputs.sha256').read_text().splitlines()
    assert len(lines) == 11
    for line in lines:
        sha, path = line.split()
        assert hashlib.sha256((EXP / path).read_bytes()).hexdigest() == sha, path
    tracks.verify()


@dataclass(frozen=True)
class Second:
    t: datetime
    line: int
    spacing: D
    bearing: D
    first: int
    last: int
    kind: str
    interval: str  # Open for scoring only after the links are frozen.


@dataclass
class Case:
    i: tracks.Issue
    status: str
    old: tracks.Track | None
    old_time: datetime | None
    stage: str = 'outside'
    guard: str = 'unchecked'
    target: Second | None = None

    @property
    def day(self):
        return self.i.t.date().isoformat()

    @property
    def L(self):
        h, q = self.i.forecasts()[:2]
        return 100 * abs(h - q)

    def losses(self, y):
        return [100 * abs(y - x) if x is not None else None for x in self.i.forecasts()]

    def gain(self, y):
        h, q = self.losses(y)[:2]
        return h - q


def baseline():
    records = list(tracks.rows('forward-pace/results/decisions.csv'))
    saved = {(r['deployment'], int(r['B'])): r for r in records}
    assert len(saved) == len(records) == 386
    cases = []
    for name in tracks.FILES:
        files = tracks.read(name)
        times = {w.line: t for t, group in files.items() for w in group}
        for i in tracks.issue(name, files)[0]:
            status, y = tracks.match(i, files)
            c = Case(i, status, y, times[y.line] if y else None)
            row = saved.pop(i.key)
            assert (i.a.line, c.day, status) == (int(row['A']), row['date'], row['status'])
            assert abs(c.L - float(row['leverage'])) < 1e-8
            if y:
                assert y.line == int(row['target'])
                assert abs(c.gain(y.log) - float(row['gain'])) < 1e-8
            else:
                assert not row['target'] and not row['gain']
            cases.append(c)
    assert not saved
    return cases


def table(folder, site):
    with gzip.open(EXP / 'whale-minutes' / folder / (site + '.csv.gz'), 'rt', newline='') as f:
        yield from csv.DictReader(f)


def extract(name):
    site = SECOND[name]
    days = {r['day']: r['kind'] for r in tracks.rows('whale-minutes/days.csv')
            if r['recorder'] == site}
    fit = {r['recording']: int(r['fit'] or 0) for r in table('recordings', site)}
    data = defaultdict(list)
    flow = Counter()
    for line, row in enumerate(table('whales', site), 2):
        rec = row['recording']
        kind = days[rec[:8]]
        if fit.get(rec, 0) < 70:
            flow['fit'] += 1
        elif kind == 'other':
            flow['other'] += 1
        elif int(row['steady'] or 0) < 60 or D(row['interval'] or 0) <= 0:
            flow['pace'] += 1
        elif not D('0.5') <= D(row['uneven'] or 0) < 10:
            flow['uneven'] += 1
        elif not D('4.3') < D(row['pulses'] or 0) < 9:
            flow['peak'] += 1
        else:
            t = datetime.strptime(rec, '%Y%m%dT%H%M%SZ')
            data[t].append(Second(t, line, D(row['pulses']), D(row['bearing']),
                                  int(row['first']), int(row['last']), kind, row['interval']))
            flow['usable'] += 1
    return dict(sorted(data.items())), flow


def one(group, peak):
    hits = [w for w in group if abs(w.spacing - peak) < POSSIBLE]
    if not hits:
        return 'none', None
    if len(hits) != 1:
        return 'multiple', None
    if abs(hits[0].spacing - peak) >= CERTAIN:
        return 'rounding', None
    return 'unique', hits[0]


def search(data, t0, peak, shift=0, known=False):
    for t, group in data.items():
        if 720 < (t - t0).total_seconds() + shift < 5400:
            available = [w for w in group if not known or w.kind == 'sperm']
            result = one(available, peak)
            if result[0] != 'none':
                return result
    return 'none', None


def check_pair(i, group):
    a, b = (one(group, w.best[0])[1] for w in (i.a, i.b))
    if not a or not b or a == b:
        return 'index_peaks'
    if not 15 <= abs(a.bearing-b.bearing) % 360 <= 345:
        return 'index_bearing'
    if min(a.last, b.last) - max(a.first, b.first) < 60:
        return 'index_overlap'
    return 'pair'


def assign(cases, data):
    used = Counter()
    old = defaultdict(list)
    tests = {test: Counter() for test in ['donor', 'earlier', 'later', 'sperm']}
    for c in cases:
        i = c.i
        if c.old:
            old[i.name, c.old_time].append(c.old.best[0])
            c.guard = 'parent'
        if i.name not in data:
            continue
        files = data[i.name]
        c.stage, c.target = search(files, i.t, i.b.best[0])
        if c.target:
            used[i.name, c.target.line] += 1
        if c.old:
            continue
        if i.donor:
            decoy = search(files, i.t, i.donor[0])[1]
            tests['donor'][f'{int(bool(c.target))}{int(bool(decoy))}'] += 1
        for test, shift in [('earlier', -60), ('later', 60), ('sperm', 0)]:
            new = search(files, i.t, i.b.best[0], shift, known=(test == 'sperm'))[1]
            tests[test][f'{int(bool(c.target))}{int(bool(new))}'] += 1
            if new and c.target and new != c.target:
                tests[test]['different'] += 1
    for c in cases:
        if c.old:
            continue
        i, w = c.i, c.target
        if not w:
            c.guard = c.stage
            continue
        reason = check_pair(i, data[i.name].get(i.t, ()))
        if reason != 'pair':
            c.guard = reason
        elif used[i.name, w.line] > 1:
            c.guard = 'reused'
        elif any(abs(x-w.spacing) < POSSIBLE for x in old[i.name, w.t]):
            c.guard = 'old_target'
        elif c.status == 'ambiguous':
            c.guard = 'ambiguous_parent'
        else:
            c.guard = 'added'
    return tests


def group_by(cases, key):
    groups = defaultdict(list)
    for c in cases:
        groups[key(c)].append(c)
    return dict(sorted(groups.items()))


def possible(c):
    return c.stage not in ('outside', 'none')


def extras(cases, mode):
    select = {'original': lambda c: False,
              'guarded': lambda c: c.guard == 'added',
              'generous': possible,
              'all_four': lambda c: c.i.name in SECOND,
              'other_five': lambda c: c.i.name not in SECOND}
    return [c for c in cases if not c.old and select[mode](c)]


def gate(cases, mode='original', equal_day=False):
    counts = Counter(c.day for c in cases)

    def weight(c):
        return 1 / counts[c.day] if equal_day else 1

    n = math.fsum(weight(c) for c in cases)
    new = extras(cases, mode)
    x = math.fsum(weight(c) * c.L for c in new)
    measured = math.fsum(weight(c) * c.L for c in cases if c.old)
    missing = math.fsum(weight(c) * c.L for c in cases if not c.old)
    g = math.fsum(weight(c) * c.gain(c.old.log) for c in cases if c.old)
    return dict(n=len(cases), dates=len(counts), checked=sum(bool(c.old) for c in cases),
                extra=len(new), extra_L=x, checked_L=measured, missing_L=missing, observed=g,
                perfect=(measured - missing + 2*x)/n, fixed=(g - missing + 2*x)/n)


def first_positive(start, blocks, n):
    # All blocks cost one unit (either one issue or one date).
    margin, count = start, 0
    for j, (_, block) in enumerate(blocks):
        if margin > 0:
            return dict(units=0, cases=0, after=margin)
        before = margin
        count += len(block)
        margin += 2 * math.fsum(c.L for c in block) / n
        if margin > 0:
            return dict(units=j+1, cases=count, before=before, after=margin)
    return dict(units=None, exhausted=margin)


def needed(cases, mode):
    resolved = {c.i.key for c in extras(cases, mode)}
    gaps = [c for c in cases if not c.old and c.i.key not in resolved]
    start = gate(cases, mode)
    result = {}
    for unit, key in [('issues', lambda c: c.i.key), ('dates', lambda c: c.day)]:
        groups = group_by(gaps, key)
        blocks = sorted(groups.items(), key=lambda p: (-math.fsum(c.L for c in p[1]), p[0]))
        result[unit] = {k: first_positive(start[k], blocks, len(cases))
                        for k in ('perfect', 'fixed')}
    return result


def limits(cases):
    modes = ('original', 'guarded', 'generous', 'all_four', 'other_five')
    busiest = min(group_by(cases, lambda c: c.day).items(),
                  key=lambda pair: (-sum(bool(c.old) for c in pair[1]), pair[0]))[0]
    return dict(by_issue={m: gate(cases, m) for m in modes},
                by_date={m: gate(cases, m, True) for m in modes},
                busiest=busiest,
                omit_busiest={m: gate([c for c in cases if c.day != busiest], m)
                              for m in modes},
                needed={m: needed(cases, m) for m in modes[:3]})


def freeze():
    verify()
    cases = baseline()
    data, flow = {}, {}
    for name in SECOND:
        data[name], flow[name] = extract(name)
    tests = assign(cases, data)
    gaps = [c for c in cases if not c.old]
    return cases, dict(limits=limits(cases), row_flow=flow, tests=tests,
                       stage=Counter(c.stage for c in gaps),
                       guard=Counter(c.guard for c in gaps),
                       from_status={s: Counter(c.guard for c in v)
                                    for s, v in group_by(gaps, lambda c: c.status).items()})


def pace(c):
    if c.old:
        return c.old.log
    if c.guard == 'added':
        return math.log(float(c.target.interval))
    return None


def control(cases):
    covered = [c for c in cases if c.old and c.i.name in SECOND]
    unique = [c for c in covered if c.target]
    same = [c for c in unique if c.target.t == c.old_time]

    def close(group):
        return sum(abs(float(c.target.interval)/math.exp(c.old.log)-1) <= .02 for c in group)

    return dict(covered=len(covered), stage=Counter(c.stage for c in covered), unique=len(unique),
                close=close(unique), same_file=len(same), same_file_close=close(same))


def score(cases):
    losses = [c.losses(pace(c)) for c in cases]
    donor = [v for v in losses if v[4] is not None]
    gains = [v[0] - v[1] for v in losses]
    days = group_by(cases, lambda c: c.day)
    date_means = [tracks.mean(c.gain(pace(c)) for c in part) for part in days.values()]
    return dict(n=len(cases), dates=len(days), weeks=len({c.i.week for c in cases}),
                issue_files=len({(c.i.name, c.i.t) for c in cases}),
                target_files=len({(c.i.name, c.old_time if c.old else c.target.t) for c in cases}),
                equal_measured_date=tracks.mean(date_means),
                wins=sum(g > 1e-10 for g in gains), misses=sum(g < -1e-10 for g in gains),
                ties=sum(abs(g) <= 1e-10 for g in gains), gain=tracks.mean(gains),
                H_Q_B_late=[tracks.mean(v[j] for v in losses) for j in range(4)],
                donor_n=len(donor), H_Q_displaced=[tracks.mean(v[j] for v in donor)
                                                   for j in (0, 1, 4)])


def outcomes(cases):
    old = [c for c in cases if c.old]
    added = extras(cases, 'guarded')
    return dict(positive_control=control(cases), original=score(old), additions=score(added),
                combined=score(old + added),
                later_entrance=score([c for c in old + added if c.i.name in ('2023', '2024')]))


def limits_and_bounds(cases):
    # Actual completion intervals are separate from the perfect-score calculation.
    row = gate(cases)
    for mode in ('guarded', 'generous'):
        candidate = gate(cases, mode)
        for k in ('extra', 'extra_L', 'perfect', 'fixed'):
            row[mode + '_' + k] = candidate[k]
    for name, mode in [('old', 'original'), ('supp', 'guarded')]:
        added = extras(cases, mode)
        g = row['observed'] + math.fsum(c.gain(pace(c)) for c in added)
        gap = row['missing_L'] - math.fsum(c.L for c in added)
        row[name + '_sum'] = g
        row[name + '_mean'] = g/(row['checked'] + len(added)) if row['checked'] or added else None
        row[name + '_lo'] = (g-gap)/len(cases)
        row[name + '_hi'] = (g+gap)/len(cases)
    return row


def issue_row(c):
    y = pace(c)
    return dict(deployment=c.i.name, date=c.day, week=c.i.week, B=c.i.b.line, A=c.i.a.line,
                parent=c.status, original_line=c.old.line if c.old else None,
                second=c.stage, second_line=c.target.line if c.target else None, guard=c.guard,
                L=c.L, gain=c.gain(y) if y is not None else None)


def breakdown(cases):
    for unit, key in [('date', lambda c: c.day), ('week', lambda c: c.i.week),
                      ('deployment', lambda c: c.i.name)]:
        groups = group_by(cases, key)
        if unit == 'deployment':
            for site in tracks.FILES:
                groups.setdefault(site, [])
        for value, part in sorted(groups.items()):
            if part:
                yield dict(unit=unit, group=value, **limits_and_bounds(part))
            if unit != 'date':
                others = [c for c in cases if key(c) != value]
                yield dict(unit='omit_' + unit, group=value, **limits_and_bounds(others))


def csv_out(path, rows):
    data = list(rows)
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, list(data[0]), lineterminator='\n')
        writer.writeheader()
        for row in data:
            writer.writerow({k: f'{v:.9f}' if isinstance(v, float) else v for k, v in row.items()})


def rounded(x):
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return round(x, 9) if isinstance(x, float) else x


def run(arg):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    cases, result = freeze()
    if arg == '--ceilings':
        print(json.dumps(result, sort_keys=True, indent=2))
        return
    out = Path(arg)
    out.mkdir()
    result.update(outcomes(cases), totals=limits_and_bounds(cases))
    (out/'summary.json').write_text(json.dumps(rounded(result), sort_keys=True, indent=2) + '\n')
    csv_out(out/'cases.csv', map(issue_row, cases))
    csv_out(out/'groups.csv', breakdown(cases))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python3 -IB coverage.py OUT | --ceilings')
    run(sys.argv[1])
