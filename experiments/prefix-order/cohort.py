"""Match catalogue keys across releases. No historical row order is used."""
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, pairwise
from hashlib import sha256

import openpyxl

import screen as s

s.FILES['old.csv'] = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
BOOK = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


def catalogue(root):
    rows = list(s.read(root, 'old.csv'))
    by_key = {int(v['codaNUM2018']): v for v in rows}
    assert len(by_key) == len(rows)
    labels = sorted({r['CodaType'] for r in rows[:4930] if 'NOISE' not in r['CodaType']})
    assert len(labels) == 25
    assert all(r['CodaType'] in labels or 'NOISE' in r['CodaType'] for r in rows)
    path = root / 's82.xlsx'
    assert sha256(path.read_bytes()).hexdigest() == BOOK
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    it = book['allcodas'].iter_rows(values_only=True, max_col=62)
    head = next(it)
    historical, timed = {}, {}
    for row in it:
        r = dict(zip(head, row))
        if not r['codaNUM2018']:
            continue
        key = int(r['codaNUM2018'])
        if key <= 4930:
            vintage = by_key[key]
            day = datetime.strptime(vintage['Date'], '%d/%m/%Y').date()
            assert 2005 <= day.year <= 2012 and day == r['Date'].date() and r['REC']
            n = int(vintage['nClicks'])
            assert n == r['nClicks'] and all(vintage[k] == str(r[k]) for k in ('IDN', 'Unit'))
            gaps = tuple(round(float(vintage[f'ICI{j}']) * 1e6) for j in range(1, n))
            assert gaps[0] == round(r['ICI1'] * 1e6) and gaps[0] > 0
            assert key not in historical
            historical[key] = day, vintage['IDN'], vintage['Unit'], gaps, vintage['CodaType']
        elif r['Tag'] and r['TsTo'] is not None:
            assert key not in timed
            timed[key] = r
    book.close()
    assert len(historical) == 4930
    return labels, by_key, historical, timed


def frequencies(historical, people, labels, audit):
    units, groups, prior = defaultdict(set), defaultdict(list), defaultdict(Counter)
    for day, w, unit, gaps, label in historical.values():
        if len(w) == 4 and w.isdigit() and w != '9999':
            units[w].add(unit)
    known = {k: row for k, row in historical.items() if len(units.get(row[1], ())) == 1}
    for k, (day, w, unit, gaps, label) in known.items():
        if len(gaps) >= 3:
            groups[day, gaps].append((w, k))
    bad = set()
    for group in groups.values():
        for (x, a), (y, b) in combinations(group, 2):
            if x != y:
                bad.update([a, b])
    for k, (day, w, unit, gaps, label) in known.items():
        if k not in bad and label in labels and people.get(w) == unit:
            prior[w][label] += 1
    audit.update(historical=len(historical), plain_single_unit=len(known), duplicate_credit=len(bad),
                 prior_wearers=len(prior), prior_calls=sum(c.total() for c in prior.values()))
    return prior


def build(root, out):
    labels, lookup, historical, timed = catalogue(root)
    marks, pairs, audit = s.load(root, out)
    raw = {int(v['codaNUM2018']): v for v in s.read(root, 'retag.csv')}
    extras = [v for k, v in timed.items() if k not in raw]
    people, counts = {}, Counter()
    audit['extra_marks'] = len(extras)
    for m in marks:
        v, t = raw[m.key], timed[m.key]
        assert (t['Tag'], t['REC'], t['nClicks']) == (m.tag, v['REC'], m.n)
        assert abs(s.ns(t['TsTo'])-m.t) <= 1000 and abs(s.ns(t['Duration'])-m.duration) <= 1000
        assert int(t['Whale']) == int(m.role) and int(t['Bout']) == int(m.bout)
        assert (t['Focal'] == 1) == m.focal
        if m.focal:
            assert t['Name'] == m.name and str(t['IDN']) == m.who and t['Unit'] == v['Unit']
        if m.reason:
            continue
        people.setdefault(m.who, v['Unit'])
        assert people[m.who] == v['Unit']
        counts['screened'] += 1
        counts['recovered_section'] += int(m.rec != v['REC'])
        r = lookup.get(m.key)
        if r is None:
            m.reason = 'missing_key'
        elif (m.who != r['IDN'] or v['Unit'] != r['Unit'] or m.n != int(r['nClicks']) or
              datetime.strptime(r['Date'].replace('/', '-'), '%d-%m-%Y').date().isoformat() != m.day or
              abs(s.ns(r['ICI1'])-m.gaps[0]) > s.MS):
            m.reason = 'mismatch'
        elif r['CodaType'] not in labels:
            m.reason = 'noise'
        else:
            counts['relabeled'] += int(m.kind != r['CodaType'])
            m.kind = r['CodaType']
        counts[m.reason or 'eligible'] += 1
    audit.update(counts)
    prior = frequencies(historical, people, labels, audit)
    s.write(out/'private_inventory.csv', (dict(row=m.row, key=m.key, status=m.reason or 'kept',
                                             section=m.rec, name=m.name) for m in marks))

    def veto(a, b):
        if int(timed[a.key]['Coda']) + 1 != int(timed[b.key]['Coda']):
            return 'number_gap'
        if any(v['Tag'] == a.tag and s.ns(v['TsTo']) <= b.end and
               s.ns(v['TsTo']) + s.ns(v['Duration']) >= a.t for v in extras):
            return 'extra_mark'
        return ''

    panels = {}
    for strict in (False, True):
        runs, breaks = s.segments(marks, pairs, strict, veto)
        tag = 'strict' if strict else 'expanded'
        panels[tag] = runs
        audit[tag+'_breaks'] = breaks
        audit[tag+'_edges'] = sum(len(run)-1 for run in runs)
        audit[tag+'_mixed'] = sum(len({m.kind for m in run}) > 1 for run in runs)
        s.write(out/('private_'+tag+'_pairs.csv'), (
            dict(previous=a.key, target=b.key, row_a=a.row, row_b=b.row, name=b.name,
                 date=b.day, old=a.kind, new=b.kind, gap=(b.t-a.end)/s.S,
                 file=b.rec, position=i) for run in runs for i,(a,b) in enumerate(pairwise(run),2)))
    return panels, prior, labels, audit
