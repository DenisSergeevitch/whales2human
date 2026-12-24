"""Compare marked return waits from a common landmark. See entry-deferral-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from masked import T, data


@dataclass(frozen=True)
class Case:
    keys: tuple
    period: int
    activity: int
    late: bool
    wait: int


def opportunities(seq, counts):
    wearer = [i for i, c in enumerate(seq) if c.role == 1]
    if wearer:
        counts['first'] += 1
    for j, (a, b) in enumerate(zip(wearer, wearer[1:]), 2):
        period = seq[b].start - seq[a].start
        landmark = seq[b].start + period
        if not T <= period <= 6*T:
            counts['pace'] += 1
        elif j == len(wearer):
            counts['no_return'] += 1
        else:
            end = wearer[j]
            rows = seq[a:end+1]
            cues = [c for c in seq[b+1:end] if c.start <= landmark]
            if not all(c.good for c in rows) or len({c.start for c in rows}) < len(rows):
                counts['ambiguous'] += 1
            elif seq[end].start <= landmark:
                counts['already'] += 1
            elif len(cues) != 1:
                counts['zero' if not cues else 'multiple'] += 1
            else:
                cue, = cues
                late = 3*(cue.start - seq[b].start) > 2*period
                counts['late' if late else 'early'] += 1
                yield Case((seq[a].key, seq[b].key, cue.key, seq[end].key),
                           period, min(b-a-1, 2), late, min(2*T, seq[end].start-landmark))


def match(cases):
    edges = [(abs(log(x.period/y.period)), x.keys[1], y.keys[1], x, y)
             for x in cases if x.late for y in cases if not y.late
             and x.activity == y.activity and 4*max(x.period, y.period) <= 5*min(x.period, y.period)]
    used = set()
    for _, _, _, x, y in sorted(edges):
        if x not in used and y not in used:
            used.update((x, y))
            yield x, y


def recount(raw, case):
    """Independently recover timing from four S01 CSV rows in decimal seconds."""
    from decimal import Decimal
    rows = [raw[int(key.split(':')[1])-2] for key in case.keys]
    assert [int(float(r['Whale'])) == 1 for r in rows] == [True, True, False, True]
    assert len({r['REC'] for r in rows}) == 1
    a, b, cue, end = [round(Decimal(r['TsTo'])*T) for r in rows]
    assert (2*b-a-cue < (b-a)/3) == case.late
    assert b < cue <= 2*b-a < end
    return min(end-b-(b-a), 2*T)


def main(root):
    recordings = data(root, False)
    with (root/'S01/sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
        raw = list(csv.DictReader(f))
    by_day = defaultdict(list)
    counts = Counter()
    for (day, rec), seq in recordings.items():
        by_day[day].extend(opportunities(seq, counts))
    print(len(recordings), 'REC', sum(map(len, recordings.values())), 'rows', counts)
    sums, sizes = [], []
    for day, cases in by_day.items():
        pairs = list(match(cases))
        diffs = []
        for x, y in pairs:
            delta = x.wait-y.wait
            assert delta == recount(raw, x)-recount(raw, y)
            print(day, *x.keys, *y.keys, x.wait, y.wait, delta)
            diffs.append(delta)
        print(day, 'late early pairs wins net_us', sum(c.late for c in cases),
              sum(not c.late for c in cases), len(pairs), sum(d > 0 for d in diffs), sum(diffs))
        if pairs:
            sizes.append(len(pairs))
            sums.append(sum(diffs))
    n = sum(sizes)
    if n:
        print(n, 'mean seconds', sum(sums)/n/T, 'tail',
              sum(sum(a*b for a, b in zip(signs, sums)) >= sum(sums)
                  for signs in product([-1, 1], repeat=len(sums)))/2**len(sums))
        print('omit one', [(sum(sums)-s)/(n-k)/T for s, k in zip(sums, sizes) if k < n])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
