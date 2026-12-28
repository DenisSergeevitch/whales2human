"""T-3464 independent counts via the pinned T-3447 selection."""
import sys
import csv
from collections import Counter
from pathlib import Path
from fractions import Fraction

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / 'middle-click-order'))
import study

path = Path(sys.argv[2])
_, pairs = study.build(path)
assert len(pairs) == 68 and all(p.agreement == 1 for p in pairs)
with path.open(encoding='utf-8-sig') as f:
    data = dict(enumerate(csv.DictReader(f), 2))


def shape(i):
    a, b, c, d = [Fraction(data[i]['ICI' + str(j)]) * 1000 for j in range(1, 5)]
    return ((b - c) / 2,), (a, (b + c) / 2, d)


def distance(i, j, feature):
    return max(abs(u - v) for u, v in zip(shape(i)[feature], shape(j)[feature]))


with Path(__file__).with_name('id-midordercheck.csv').open() as f:
    summary = {(r['scope'], r['rule']): r for r in csv.DictReader(f) if r['subset'] == 'all'}

for date in sorted({p.date for p in pairs}):
    for feature in (0, 1, 2):
        outcomes = Counter()
        for pair in pairs:
            if pair.date != date:
                continue
            x, u, y, v = pair.ids
            for query, linked, other in [(x, y, v), (u, v, y)]:
                a = distance(query, linked, min(feature, 1))
                b = distance(query, other, min(feature, 1))
                if feature == 2:
                    # All intact masked choices were correct. Apply the veto after ranking.
                    assert a < b and a <= 2
                    outcomes['linked'] += distance(query, linked, 0) <= 2
                    outcomes['wrong'] += 0
                    outcomes['withheld'] += distance(query, linked, 0) > 2
                    outcomes['deletion'] += b <= 2 and distance(query, other, 0) <= 2
                    continue
                outcomes['linked'] += a < b and a <= 2
                outcomes['wrong'] += b < a and b <= 2
                outcomes['withheld'] += a == b or min(a, b) > 2
                outcomes['deletion'] += b <= 2
        rule = ('middle_gate', 'masked_gate', 'masked_veto')[feature]
        row = summary[date, rule]
        expected = tuple(int(row[k]) for k in ('linked', 'wrong', 'held', 'substitute'))
        assert tuple(outcomes.values()) == expected, (date, rule, outcomes, expected)
        print(date, rule, *expected)
