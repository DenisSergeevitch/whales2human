"""Audit collision opportunities on early S01. Public outputs contain counts only."""
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import mean

source = Path(sys.argv[1])
assert sha256(source.read_bytes()).hexdigest() == '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
limit = Decimal('0.002')
copies = defaultdict(list)
cells, units = defaultdict(list), defaultdict(set)
exclusions, years = Counter(), Counter()
with source.open(encoding='utf-8-sig') as f:
    data = csv.DictReader(f)
    assert set(data.fieldnames) == set('codaNUM2018 Date nClicks Duration CodaType Clan Unit UnitNum IDN'.split() +
                                       [f'ICI{i}' for i in range(1, 10)])
    for idx, row in enumerate(data):
        day = datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date()
        years[day.year, '/' in row['Date']] += 1
        if not 2005 <= day.year <= 2012:
            continue
        n = int(row['nClicks'])
        if not 4 <= n <= 10:
            exclusions['click_count'] += 1
            continue
        gaps = tuple(Decimal(row[f'ICI{i}'] or 0) for i in range(1, n))
        if not all(x.is_finite() and x > 0 for x in gaps):
            exclusions['invalid_gaps'] += 1
            continue
        name, unit, kind = (row[k].strip() for k in ('IDN', 'Unit', 'CodaType'))
        copies[day, gaps].append((idx, name))
        if not re.fullmatch('[1-9][0-9]{3}', name) or name == '9999':
            exclusions['unusable_id'] += 1
        elif not re.fullmatch('[A-Za-z]', unit):
            exclusions['unit'] += 1
        elif not kind or 'NOISE' in kind.upper():
            exclusions['type'] += 1
        else:
            units[name].add(unit)
            cells[unit, kind, n].append((idx, day, name, gaps))

removed = {idx for group in copies.values() if len(group) > 1 for idx, _ in group}
print('Year and slash separator', sorted(years.items()))
print('Sequential exclusions', exclusions, 'IDs', len(units), 'cross-unit', sum(len(v) > 1 for v in units.values()))
print('Exact-copy rows before ID screening', len(removed))
print('Same-day queries with documented recorder and onset', 0)


def assess(query, refs):
    idx, day, name, gaps = query
    names, matches, links = set(), set(), set()
    own = other = hits = false = 0
    for j, _, candidate, v in refs:
        names.add(candidate)
        own += name == candidate
        other += name != candidate
        if all(abs(a - b) <= limit for a, b in zip(gaps, v)):
            matches.add(candidate)
            links.add(tuple(sorted((idx, j))))
            hits += name == candidate
            false += name != candidate
    if not names:
        action = 'empty'
    elif len(names) == 1:
        action = 'one_name'
    elif not matches:
        action = 'none'
    elif len(matches) > 1:
        action = 'ambiguous'
    elif name in matches:
        action = 'correct'
    else:
        action = 'wrong_present' if own else 'wrong_absent'
    return dict(day=day, own=own, other=other, hits=hits, false=false, action=action, links=links)


def comparable(row):
    return bool(row['own'] and row['other'])


results = defaultdict(list)
for key, calls in cells.items():
    clean = [c for c in calls if c[0] not in removed]
    for q in calls:
        def score(pool, prior=False):
            refs = [r for r in pool if ((q[1] - r[1]).days >= 2 if prior else
                                        q[1] == r[1] and q[0] != r[0])]
            return dict(cell=key, **assess(q, refs))

        results['raw'].append(score(calls))
        if q[0] in removed:
            continue
        current, previous = score(clean), score(clean, True)
        results['screened'].append(current)
        results['earlier'].append(previous)
        if comparable(current) and comparable(previous):
            results['common_screened'].append(current)
            results['common_earlier'].append(previous)


def summary(panel, selection, rows):
    pairs = [r for r in rows if comparable(r)]
    links = set().union(*(r['links'] for r in pairs))
    days = {r['day'] for r in pairs if r['links']}
    actions = Counter(r['action'] for r in rows)
    out = dict(panel=panel, target=selection, queries=len(rows))
    for label in ('empty', 'one_name', 'none', 'ambiguous', 'correct', 'wrong_present', 'wrong_absent'):
        out[label] = actions[label]
    out.update(comparable=len(pairs), cells=len({(r['day'], r['cell']) for r in pairs}),
               days=len({r['day'] for r in pairs}), positive_days=len(days), unique_matches=len(links))
    for k in ('own', 'hits', 'other', 'false'):
        out[k] = sum(r[k] for r in pairs)
    for num, den in [('hits', 'own'), ('false', 'other')]:
        local, by_day = defaultdict(list), defaultdict(list)
        for r in pairs:
            local[r['day'], r['cell']].append(r[num] / r[den])
        for (day, _), v in local.items():
            by_day[day].append(mean(v))
        out['balanced_' + den] = mean(mean(v) for v in by_day.values()) if len(days) >= 5 else ''
    return out


report = []
for panel in ('raw', 'screened', 'earlier', 'common_screened', 'common_earlier'):
    rows = results[panel]
    report.append(summary(panel, 'all', rows))
    for target in sorted({r['day'] for r in rows}):
        report.append(summary(panel, target, [r for r in rows if r['day'] == target]))

with Path(__file__).with_name('id-bandcopy-coincide-summary.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=report[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(report)
