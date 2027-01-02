"""Minimum clean checks for the published advance-warning contrast. Python 3.11+."""
import csv
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'runs/2026-12-20-w01-advance-warning/by-date.csv'
SHA = '2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f'
D, P, C = '2015-03-02', '2000-08-05', '1992-10-02'


def read():
    data = DATA.read_bytes().replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != SHA:
        raise ValueError('Input changed')
    days = {}
    for r in csv.DictReader(data.decode().splitlines()):
        source, day = r['source'], r['date']
        if source not in ('S01', 'S02'):
            continue
        n, a, t, e, b = [int(r[k]) for k in ('eligible', 'advance', 'terminal', 'early', 'abstain')]
        assert n == a + t + e + b and n > 0 and day not in days
        days[day] = source, n, a, t, e
    assert len(days) == 61
    return days


def exposure(days, early):
    counts = Counter(r[0] for r in days.values())
    options, fixed = [], F()
    for day, (s, n, a, t, e) in days.items():
        w = F(1, n * counts[s])
        if s == 'S01':
            options.extend([(w, day, 'A')] * a)
        else:
            fixed += w * a
            options.extend([(w, day, 'T')] * t)
            if early:
                options.extend([(w, day, 'E')] * e)
    # Before checking anything Dominica can fall to zero.
    floor = -fixed - sum(w for w, _, k in options if k != 'A')
    return floor, sorted(options, key=lambda x: (-x[0], x[1], x[2] == 'E'))


def key(day, loss):
    return day[:4] if loss == 'year' else day


def margins(order, floor, loss):
    credit, high, total = Counter(), F(), floor
    for i, (w, date, _) in enumerate(order, 1):
        total += w
        block = key(date, loss)
        credit[block] += w
        if loss != 'none':
            high = max(high, credit[block])
        yield i, total - high


def solve(order, floor, loss):
    running, caps = Counter(), set()
    for w, day, _ in order:
        block = key(day, loss)
        running[block] += w
        caps.add(running[block])
    best = {0: floor}
    witnesses = {}
    for cap in sorted(caps) if loss != 'none' else [max(caps)]:
        used, kept = Counter(), []
        for item in order:
            w, day, _ = item
            block = key(day, loss)
            used[block] += w
            if used[block] <= cap:
                kept.append(item)
        for size, gap in margins(kept, floor, loss):
            if gap > best.get(size, floor):
                best[size] = gap
            if gap > 0:
                witnesses.setdefault(size, kept[:size])
                break
    full = list(margins(order, floor, loss))[-1][1]
    greedy = next((n for n, v in margins(order, floor, loss) if v > 0), None)
    if not witnesses:
        assert full <= 0
        return None, full, full, greedy, []
    n = min(witnesses)
    selected = witnesses[n]
    win = list(margins(selected, floor, loss))[-1][1]
    assert best[n-1] <= 0 < win
    return n, best[n-1], win, greedy, selected


def report():
    raw = read()
    schedules = {}
    print('omit early loss min best_short_pp witness_pp greedy D P only_P_pp')
    for omit in [(), (D,), (P,), (D, P), (C,)]:
        days = {d: r for d, r in raw.items() if d not in omit}
        for early in [False, True]:
            floor, order = exposure(days, early)
            only = [row for row in order if row[2] != 'A']
            for loss in ['none', 'date', 'year']:
                n, short, gap, rival, schedule = solve(order, floor, loss)
                pac_gap = list(margins(only, floor, loss))[-1][1]
                dc = sum(k == 'A' for _, _, k in schedule)
                print('+'.join(omit) or 'full', int(early), loss, n,
                      *(f'{float(v*100):.6f}' for v in (short, gap)), rival,
                      dc, len(schedule)-dc, f'{float(pac_gap*100):.6f}')
                if not omit and n:
                    schedules[f'{loss}{int(early)}'] = Counter((d, k) for _, d, k in schedule)
    print('date,kind,' + ','.join(schedules))
    for d, k in sorted(set().union(*schedules.values())):
        print(d, k, *(c[d, k] for c in schedules.values()), sep=',')


if __name__ == '__main__':
    report()
