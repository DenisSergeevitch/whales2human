"""Closed-roster ID from one completed S01 coda, with no test-date training."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from math import dist, log
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

SHA = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
TRANSFER = {'2014-04-16', '2014-04-24', '2015-03-02', '2015-03-19', '2015-03-26'}


class Call(NamedTuple):
    line: int
    day: str
    unit: str
    name: str
    gaps: tuple


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Expected S01 DominicaCodas.csv')
    counts, marks, types = Counter(), defaultdict(list), set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            d = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date().isoformat()
            n, kind = int(r['nClicks']), r['CodaType']
            if kind and 'NOISE' not in kind:
                types.add((kind, n))
            if d[:4] > '2010' and d not in TRANSFER:
                counts['outside'] += 1
                continue
            gaps = tuple(float(r[f'ICI{j}']) for j in range(1, n))
            c = Call(i, d, r['Unit'], r['IDN'], gaps)
            marks[d, n].append((c, kind, float(r['Duration'])))
    old, late = defaultdict(list), defaultdict(list)
    for (d, n), batch in marks.items():
        new = d in TRANSFER
        freq = Counter(c.gaps for c, _, _ in batch)
        for c, kind, duration in batch:
            if len(c.name) != 4 or not c.name.isdigit() or int(c.name) in (0, 9999):
                status = 'ID'
            elif len(c.unit) != 1 or not c.unit.isalpha() or (kind, n) not in types:
                status = 'label'
            elif not 3 <= n <= 10 or min(c.gaps) <= 0 or duration <= 0:
                status = 'timing'
            elif freq[c.gaps] > 1 or (new and any(
                    other != c and max(abs(x-y) for x, y in zip(c.gaps, other.gaps)) < .002
                    for other, _, _ in batch)):
                status = 'copy'
            else:
                status = 'retained'
                (late if new else old)[kind, n].append(c)
            counts[('late ' if new else 'old ')+status] += 1
    print('inventory', counts)
    return sorted(types), old, late


def roster(rows, year=False):
    groups = defaultdict(set)
    for c in rows:
        groups[c.name].add(c.day[:4] if year else c.day)
    return {w for w in groups if len(groups[w]) >= 2}


def mean(rows):
    return tuple(map(fmean, zip(*rows)))


def features(call):
    logs = tuple(map(log, call.gaps))
    center = fmean(logs)
    return logs, (log(sum(call.gaps)),), tuple(x-center for x in logs)


def average(vectors):
    return tuple(map(mean, zip(*vectors)))


def pick(scores):
    best = min(scores.values())
    return tuple(sorted(w for w, s in scores.items() if s-best <= 1e-10))


def classify(rows, year=False, within=False, transfer=None):
    ids = roster(rows, year)
    if len(ids) < 2:
        return []
    units = {c.name: c.unit for c in rows}
    assert all(units[c.name] == c.unit for c in rows)
    groups = defaultdict(list)
    for c in rows:
        if c.name in ids:
            groups[c.name, c.day].append(features(c))
    profiles = {k: average(v) for k, v in groups.items()}
    folds = {}
    decisions = []
    for c in (rows if transfer is None else transfer):
        if c.name not in ids:
            continue
        key = c.day[:4] if year else c.day
        if key not in folds:
            train, counts = defaultdict(list), Counter()
            for (w, day), vector in profiles.items():
                if not day.startswith(key):
                    train[w].append(vector)
                    counts[w] += len(groups[w, day])
            assert train.keys() == ids
            folds[key] = {w: average(v) for w, v in train.items()}, counts
        gallery, freq = folds[key]
        names = sorted(w for w in ids if not within or units[w] == c.unit)
        if len(names) < 2:
            continue
        choices = [pick({w: dist(x, gallery[w][j]) for w in names})
                   for j, x in enumerate(features(c))]
        choices.append(pick({w: -freq[w] for w in names}))
        credit = tuple((c.name in pred)/len(pred) for pred in choices)
        decisions.append((c, names, choices, (*credit, 1/len(names))))
    return decisions


def score(decisions):
    days = defaultdict(list)
    for c, _, _, credit in decisions:
        days[c.name, c.day].append(credit)
    names = {w for w, _ in days}
    return {w: mean(mean(v) for (who, _), v in days.items() if who == w) for w in sorted(names)}


def show(label, decisions, details=False):
    if not decisions:
        print(label, 'unsupported')
        return
    recall = score(decisions)
    by_day = Counter(c.day for c, *_ in decisions)
    hits = [sum(v) for v in zip(*(r[-1] for r in decisions))]
    print(label, len(decisions), len(recall), len(by_day), 'hits', *hits[:4],
          'balanced', *(round(v, 6) for v in mean(recall.values())))
    if details:
        for w, acc in recall.items():
            calls = [r for r in decisions if r[0].name == w]
            print('recall', label, w, len(calls), len({r[0].day for r in calls}), *acc)
        for c, names, choices, _ in decisions:
            print('case', label, c.line, c.day, c.unit, c.name, ','.join(names),
                  *[','.join(v) for v in choices])


def matched(decisions):
    blocks = defaultdict(list)
    for c, _, choices, credit in decisions:
        blocks[c.day, c.unit, c.name].append((choices[0], credit[0]))
    result = []
    for (d, u, w), group in blocks.items():
        present = {other for date, unit, other in blocks if (date, unit) == (d, u)}
        if len(present) >= 2:
            # Under block permutations any present ID is equally likely.
            null = fmean(len(set(pred) & present)/len(pred) for pred, _ in group)/len(present)
            result.append((d, w, fmean(hit for _, hit in group), null))
    if result:
        print('matched', len(result), len({r[0] for r in result}), len({r[1] for r in result}),
              *mean(r[2:] for r in result))


def run(path, details):
    types, old, late = read(path)
    for key in types:
        kind, n = key
        rows = old[key]
        print('type', kind, n, 'labelled', len(rows), 'repeated', len(roster(rows)),
              'late', len(late[key]))
        main = classify(rows)
        if not main:
            continue
        show('all '+kind, main, details)
        unit = classify(rows, within=True)
        show('unit '+kind, unit, details)
        matched(unit)
        show('year '+kind, classify(rows, year=True), details)
        show('late '+kind, classify(rows, transfer=late[key]), details)
        for drop in sorted({x for c, *_ in main for x in (c.day, c.unit)}):
            subset = [c for c in rows if drop not in (c.day, c.unit)]
            show(f'omit {kind} {drop}', classify(subset))
    a, b = old['1+1+3', 5], old['5R1', 5]
    both = roster(a) & roster(b)
    pairs = {(c.name, c.day) for c in a} & {(c.name, c.day) for c in b}
    for typ, rows in [('1+1+3', a), ('5R1', b)]:
        show('common '+typ, classify([c for c in rows if c.name in both]), details)
        show('paired '+typ, classify([c for c in rows if (c.name, c.day) in pairs]), details)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    run(args.catalogue, args.details)
