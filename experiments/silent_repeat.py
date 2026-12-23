"""W01-2. See silent-repeat-plan.md. The label join follows #1071."""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked import T, DAYS, checked, data, matches, read_table


def types(folder):
    key = 'Assayag/roles.csv'
    by_tag = defaultdict(list)
    with checked(folder, key).open(encoding='utf-8-sig', newline='') as f:
        labels = {f'retag:{i}': r['guy_coda_type'].strip()
                  for i, r in enumerate(csv.DictReader(f), 2)}
    for rec, call in read_table(folder, key, 'retag', DAYS, 2):
        by_tag[rec[:6]].append(call)

    def lookup(rec, c):
        hits = [a for a in by_tag[rec[:6]]
                if abs(a.start-c.start) <= 1000 and matches(a, c, 2, 1000)]
        return labels[hits[0].key] if len(hits) == 1 else ''
    return lookup


def collect(records, label):
    groups = defaultdict(list)
    counts = Counter()
    for (day, rec), seq in records.items():
        counts.update(files=1, calls=len(seq), clicks=sum(len(c.us) for c in seq))
        for a in seq:
            if a.role != 1:
                continue
            counts['wearer'] += 1
            lo, end = a.start - 10*T, a.us[-1]
            mark, hi = end + 3*T, end + 10*T
            if seq[0].start > lo or seq[-1].start < hi:
                counts['edge'] += 1
                continue
            window = [c for c in seq if lo <= c.start <= hi and c != a]
            kind = label(rec, a)
            if not (a.good and kind and all(c.good for c in window)):
                counts['qc'] += 1
                continue
            if any(c != a and c.start <= end+2000 and c.us[-1] >= a.start-2000
                   for c in seq):
                counts['overlap'] += 1
                continue
            b = next((c for c in window if c.role == 1 and c.start > end), None)
            if b and b.start <= mark:
                counts['early'] += 1
                continue
            if b and not label(rec, b):
                counts['untyped'] += 1
                continue
            past = [c for c in window if c.start < a.start]
            own = sum(c.role == 1 for c in past)
            key = day, rec, kind, len(a.us), min(own, 2), min(len(past)-own, 2)
            prompt = any(end < c.start <= mark for c in window)
            outcome = 'absent' if not b else (
                'repeat' if label(rec, b) == kind and len(a.us) == len(b.us) else 'switch')
            groups[key].append((prompt, outcome, a.key, b.key if b else '-'))
            counts['eligible'] += 1
    print(counts)
    return groups


def contrast(flags, outcomes):
    return sum(sign * mean(y == 'repeat' for x, y in zip(flags, outcomes) if x == arm)
               for arm, sign in ((False, 1), (True, -1)))


def report(groups):
    totals = Counter()
    dates = defaultdict(list)
    for key, rows in groups.items():
        flags, outcomes, _, _ = zip(*rows)
        if len(set(flags)) < 2:
            totals['unmatched', flags[0]] += len(rows)
            continue
        half = len(rows)//2
        dates[key[0]].append((contrast(flags, outcomes),
                              contrast(flags[half:]+flags[:half], outcomes)))
        for flag, result, a, b in rows:
            totals[flag, result] += 1
            print(*key, int(flag), result, a, b)
    print(totals)
    scores = []
    for day in DAYS:
        pairs = dates[day]
        print(day, len(pairs), *map(mean, zip(*pairs)))
        if pairs:
            scores.append(tuple(map(mean, zip(*pairs))))
    print('equal dates', *map(mean, zip(*scores)))
    if len(scores) > 1:
        print('omit each', [mean(x[0] for x in scores[:i]+scores[i+1:])
                            for i in range(len(scores))])


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    report(collect(data(folder, False), types(folder)))
