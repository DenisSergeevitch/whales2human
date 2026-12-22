"""Rebuild S01 across-date scores independently and run the planned diagnostics."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from math import log, sqrt
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from role_from_voice import LABELS  # historical cohort challenge only

source = Path(sys.argv[1])
assert hashlib.sha256(source.read_bytes()).hexdigest() == (
    '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
by_key, data = defaultdict(list), defaultdict(list)
with source.open(encoding='utf-8-sig', newline='') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        dd, mm, yyyy = r['Date'].replace('-', '/').split('/')
        if '2005' <= yyyy <= '2010':
            g = tuple(Decimal(r[f'ICI{k}']) for k in range(1, int(r['nClicks'])))
            by_key[yyyy+mm.zfill(2)+dd.zfill(2), g].append((line, r))
for (day, gaps), copies in by_key.items():
    if len(copies) > 1 or min(gaps) <= 0:
        continue
    i, row = copies[0]
    who, typ, unit = row['IDN'], row['CodaType'], row['Unit']
    if (len(who) == 4 and who.isdecimal() and int(who) > 0 and len(unit) == 1 and
            unit.isalpha() and typ and 'NOISE' not in typ and float(row['Duration']) > 0):
        data[typ].append((i, day, who, tuple(map(log, gaps))))
assert all(len({len(x[-1]) for x in rows}) == 1 for rows in data.values())

with open(sys.argv[2]) as stream:
    expected = {int(parts[3]): parts[8] for parts in map(str.split, stream) if parts[:2] == ['case', 'all']}


def center(vectors):
    return tuple(map(mean, zip(*vectors)))


def distance(x, y):
    return sqrt(sum((a-b)**2 for a, b in zip(x, y)))


def uniform_reference(x, who, refs):
    # Condition on the true ID's reference. Polynomial coefficient j
    # is the chance that j rivals tie and none is closer.
    wins = []
    for template in refs[who]:
        gap = distance(x, template)
        prob = [1.]
        for w, pool in refs.items():
            if w == who:
                continue
            offsets = [distance(x, other)-gap for other in pool]
            farther = mean(v > 1e-10 for v in offsets)
            tie = mean(abs(v) <= 1e-10 for v in offsets)
            prob = [a*farther+b*tie for a, b in zip(prob+[0], [0]+prob)]
        wins.append(sum(p/(j+1) for j, p in enumerate(prob)))
    return mean(wins)


def check(typ, mode, subset=None):
    rows = data[typ]
    days = defaultdict(lambda: defaultdict(list))
    for _, day, who, values in rows:
        if subset is None or (who, day) in subset:
            days[who][day].append(values)
    gallery = {w: {d: center(v) for d, v in dates.items()} for w, dates in days.items()
               if len(dates) >= (3 if mode == 'three' else 2)}
    hits = defaultdict(lambda: defaultdict(list))
    wrong = Counter()
    for i, day, who, x in rows:
        if who not in gallery or day not in gallery[who]:
            continue
        refs = {}
        for w, dates in gallery.items():
            if mode == 'cohort' and LABELS[who][1:3] != LABELS[w][1:3]:
                continue
            pool = [v for d, v in dates.items() if d != day and (mode != 'earlier' or d < day)]
            if pool:
                refs[w] = pool
        if who not in refs or len(refs) < 2:
            continue
        ranking = sorted((distance(x, center(pool)), w) for w, pool in refs.items())
        chosen = sorted(w for gap, w in ranking if gap-ranking[0][0] <= 1e-10)
        if mode == 'main':
            assert expected.pop(i) == ','.join(chosen)
        if who not in chosen:
            wrong[who, chosen[0]] += 1
        hits[who][day].append(((who in chosen)/len(chosen), 1/len(refs),
                              uniform_reference(x, who, refs)))
    if hits:
        names = [center(center(v) for v in dates.values()) for dates in hits.values()]
        print(typ, mode, sum(len(v) for dates in hits.values() for v in dates.values()),
              len(hits), len(set().union(*hits.values())), *(round(v, 6) for v in center(names)),
              wrong.most_common(1))


for typ in sorted(data):
    for mode in ('main', 'three', 'earlier', 'cohort'):
        check(typ, mode)
assert not expected
print('All main matches verified')
common = set.intersection(*({(w, d) for _, d, w, _ in data[t]} for t in ['1+1+3', '5R1']))
for t in ['1+1+3', '5R1']:
    check(t, 'paired', common)

# Compare the same eligible targets across candidate lists.
if __name__ == '__main__':
    lookup = defaultdict(dict)
    with open(sys.argv[2]) as stream:
        for parts in map(str.split, stream):
            if parts[:3] == ['case', 'unit', '5R1']:
                _, _, _, line, day, unit, who, names, pred, *_ = parts
                candidates = names.split(',')
                peers = [w for w in candidates if LABELS[w][2] == LABELS[who][2]]
                if len(peers) < 2:
                    continue
                days = defaultdict(lambda: defaultdict(list))
                value = None
                for i, d, w, v in data['5R1']:
                    if i == int(line):
                        value = v
                    if w in peers and d != day.replace('-', ''):
                        days[w][d].append(v)
                scores = {w: distance(value, center(center(a) for a in dates.values()))
                          for w, dates in days.items()}
                best = [w for w in scores if scores[w]-min(scores.values()) <= 1e-10]
                chosen = pred.split(',')
                lookup[tuple(peers)].setdefault((who, day), []).append(
                    ((who in chosen)/len(chosen), 1/len(candidates), (who in best)/len(best)))
    for pair, cells in lookup.items():
        print('pair', *pair, sum(map(len, cells.values())),
              *center(center(center(v) for (w, _), v in cells.items() if w == who) for who in pair))
