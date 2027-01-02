"""Check the printed schedules by independent integer dynamic programming."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

HERE = Path(__file__).resolve().parent


def optima(blocks, loss):
    # For each cost track (all verified credit, credit after worst loss).
    # Histories no better on either coordinate are unnecessary.
    states = {0: {(0, 0)}}
    for weights in blocks.values():
        prefix = list(accumulate(sorted(weights, reverse=True), initial=0))
        proposed = defaultdict(dict)
        for cost, frontier in states.items():
            for i, add in enumerate(prefix):
                table = proposed[cost+i]
                for total, safe in frontier:
                    after = min(safe+add, total) if loss else total+add
                    table[total+add] = max(after, table.get(total+add, -1))
        states = {}
        for cost, candidates in proposed.items():
            best, keep = -1, set()
            for total in sorted(candidates, reverse=True):
                if candidates[total] > best:
                    best = candidates[total]
                    keep.add((total, best))
            states[cost] = keep
    return [max(s for t, s in states[c]) for c in range(len(states))]


def retained(protected, loss):
    amount = sum(protected.values())
    return amount - (max(protected.values(), default=0) if loss else 0)


def verify():
    def advance(left):
        return 1 <= left <= 2
    assert all(advance(x) and not advance(y) for x, y in [(1, 0), (2, 3)])
    assert not advance(4-1) and advance(3-1)
    assert optima({'a': [9, 9], 'b': [4]}, True) == [0, 0, 4, 4]
    file = HERE.parent / 'runs/2026-12-20-w01-advance-warning/by-date.csv'
    raw = file.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(raw).hexdigest() == '2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f'
    records = [r for r in csv.DictReader(raw.decode().splitlines()) if r['source'] in ('S01', 'S02')]
    report = (HERE / 'results.txt').read_text().splitlines()
    split = report.index('date,kind,none0,date0,none1,date1')
    schedules = list(csv.DictReader(report[split:]))
    seen = set()
    for line in report[1:split]:
        omit, upper, mode, minimum, short, margin, greedy, a, b, only = line.split()
        assert (omit, upper, mode) not in seen
        seen.add((omit, upper, mode))
        rows = [r for r in records if r['date'] not in omit.split('+')]
        n = Counter(r['source'] for r in rows)
        denominators = {r['date']: int(r['eligible'])*n[r['source']] for r in rows}
        unit = math.lcm(*denominators.values())
        weight = {d: unit//v for d, v in denominators.items()}
        target, limits, blocks = 0, {}, defaultdict(list)
        length = {'none': 10, 'date': 10, 'year': 4}[mode]
        loss = mode != 'none'
        for r in rows:
            d = r['date']
            if r['source'] == 'S01':
                limits[d, 'A'] = int(r['advance'])
            else:
                target += weight[d]*int(r['advance'])
                limits[d, 'T'] = int(r['terminal'])
                limits[d, 'E'] = int(r['early'])*int(upper)
        pacific = Counter()
        for (d, k), number in limits.items():
            blocks[d[:length]].extend([weight[d]]*number)
            if k != 'A':
                pacific[d[:length]] += number*weight[d]
        target += sum(pacific.values())
        def show(x):
            return f'{100*(x-target)/unit:.6f}'
        assert show(retained(pacific, loss)) == only
        best = optima(blocks, loss)
        idx = next((i for i, v in enumerate(best) if v > target), None)
        assert str(idx) == minimum
        assert show(best[-1 if idx is None else idx-1]) == short
        if idx is None:
            assert margin == short
        order = sorted(((-weight[d], d) for (d, k), m in limits.items() for _ in range(m)))
        sel, hit = Counter(), None
        for j, (neg, d) in enumerate(order, 1):
            sel[d[:length]] -= neg
            if retained(sel, loss) > target:
                hit = j
                break
        assert str(hit) == greedy
        if omit == 'full' and idx:
            counts = {(r['date'], r['kind']): int(r[mode+upper]) for r in schedules}
            assert len(counts) == len(schedules) and sum(counts.values()) == idx
            assert sum(x for (d, k), x in counts.items() if k == 'A') == int(a)
            assert idx == int(a)+int(b)
            protected = Counter()
            for (d, k), x in counts.items():
                assert 0 <= x <= limits[d, k]
                protected[d[:length]] += weight[d]*x
            worst = retained(protected, loss)
            assert worst > target and show(worst) == margin
            print(mode, upper, 'worst loss', [d for d in protected if protected[d] == max(protected.values())] if loss else '-')
    assert len(seen) == 30
    print('30 minima or impossibilities, shortfalls and baselines, four full schedules verified')


if __name__ == '__main__':
    verify()
