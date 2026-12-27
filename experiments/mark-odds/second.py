"""Prefix replay using the pinned T-3462 parser and training tables.

Onsets are integer ticks. The first mark at each time is revealed only
after a decision has been selected and its probability calculated.
"""
from bisect import bisect_right
from csv import DictReader
from hashlib import sha256
from itertools import groupby
from math import exp, fsum, log
from operator import itemgetter
from pathlib import Path
import runpy
import sys

PIN = 'ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b'
T = 10**18
NEAR = T//100
MATCH = T//500


def copy(w, c, now):
    """Compare only clicks in the two visible prefixes."""
    x, y = (row[5][:bisect_right(row[5], now)] for row in (w, c))
    matches = sum(any(abs(a-b) <= MATCH for a in x) for b in y)
    if matches >= 2:
        return True
    return len(x) == len(y) >= 3 and all(
        abs((b-a)-(v-u)) <= MATCH for a, b, u, v in zip(x, x[1:], y, y[1:]))


def select(past, arrival):
    """No field of the incoming mark except its time. No cross-tag veto."""
    for w in reversed(past):  # latest start, largest line first
        s, line, who = w[:3]
        decision = s + T
        if decision >= arrival:
            continue
        if decision < past[-1][0] or arrival > decision+15*T:
            break  # an earlier decision is already spent or expired
        if who != 1:
            continue
        others = [r for r in past if r[2] != 1]
        if not any(NEAR <= s-r[0] <= 15*T for r in others):
            continue
        if any(abs(s-r[0]) < NEAR for r in others):
            continue
        incoming = [r for r in others if s+NEAR <= r[0] <= decision]
        if incoming and all(copy(w, c, decision) for c in incoming):
            continue
        return line, decision, int(bool(incoming))
    return None


def probability(past, decision, arrival, fitted):
    newcomer, curves = fitted
    last, prev = {}, {}
    for start, _, voice, *_ in past:
        assert start <= decision
        if voice in last:
            prev[voice] = (start-last[voice])/T
        last[voice] = start
    rates = [[.01], [.01, newcomer]]
    for v, t in last.items():
        if decision-t > 30*T:
            continue
        cut, table = curves[v == 1]
        gap = prev.get(v)
        band = 2 if gap is None or gap > 15 else int(gap > cut)
        age_bin = min(120, (4*(arrival-t))//T)
        rates[int(v != 1)].append(table[band][age_bin])
    w, c = map(fsum, rates)
    return c/(w+c)


def learn_record(tag, rows, disputed, history, plain):
    """Only after the whole date. The plain rate uses all undisputed plain anchors."""
    before = {}
    for i, (t, line, voice, *_) in enumerate(rows):
        gap = (t-before[voice])/T if voice in before else None
        before[voice] = t
        if line in disputed:
            continue
        other = [r[0] for r in rows if r[2] != voice]
        if all(abs(x-t) > T for x in other):
            nxt = next((r[0] for r in rows[i+1:] if r[2] == voice), None)
            event = nxt is not None and nxt < t+30*T
            end = rows[-1][0] if nxt is None else nxt
            history.append((tag, voice == 1, gap, min(30., (end-t)/T), event))
        if voice != 1 or not any(NEAR <= t-x <= 15*T for x in other):
            continue
        if any(t-NEAR < x <= t+T for x in other):
            continue  # tie or incoming other, including copies
        now = t+T
        active = {r[2] for r in rows if now-30*T <= r[0] <= now}
        first = next((r for r in rows[i+1:] if now < r[0] <= now+15*T), None)
        stop = first[0] if first else min(now+15*T, rows[-1][0])
        wait = max(0, stop-now)/T
        fresh = first is not None and first[2] not in active
        y = int(first[2] != 1) if first else None
        plain.append((tag, line, False, active, wait, y, fresh))


def events(folder, reader):
    if sha256(Path(reader).read_bytes()).hexdigest() != PIN:
        raise ValueError('Use T-3462 check.py at the planned revision')
    api = runpy.run_path(str(reader))
    assert api['T'] == T
    # The cross-tag flags use only views of the same date. They enter
    # learn_record after scoring that date, never select or probability.
    disputed, groups = api['marks'](Path(folder))
    views = api['VIEWS']
    with (Path(folder)/'retagged.csv').open(encoding='utf-8-sig') as f:
        roles = {i: r['Focal'] for i, r in enumerate(DictReader(f), 2)}
    history, plain = [], []
    for index, tag in enumerate(views):
        records = [sorted(groups[key], key=itemgetter(0, 1))
                   for key in sorted(groups) if key[0] == tag]
        if index >= 3:
            fitted = api['train'](tag, history, plain)
            for rows in records:
                past = []
                for arrival, tied in groupby(rows, key=itemgetter(0)):
                    chosen = select(past, arrival)
                    if chosen:
                        anchor, now, joined = chosen
                        p = probability(past, now, arrival, fitted)
                    current = list(tied)
                    assert all(roles[r[1]] in ('0.0', '1.0') for r in current)
                    if chosen:
                        first = current[0]
                        yield 'sw'+tag, anchor, first[1], joined, int(first[2] != 1), p
                    past.extend(current)
        for rows in records:
            assert all(roles[r[1]] in ('0.0', '1.0') for r in rows)
            learn_record(tag, rows, disputed, history, plain)


def report(folder, reader):
    rows = list(events(folder, reader))
    assert len(rows) == len({r[2] for r in rows})
    print('tag joined marks other expected log_product final peak')
    for tag in list(dict.fromkeys(r[0] for r in rows))+['all']:
        for cue in (1, 0):
            bets = [(y, p) for t, _, _, j, y, p in rows if j == cue and tag in (t, 'all')]
            wealth = peak = 1.
            for y, p in bets:
                wealth *= (2-y)/(2-p)
                peak = max(peak, wealth)
            print(tag, cue, len(bets), sum(y for y, _ in bets),
                  *(f'{x:.9f}' for x in (fsum(p for _, p in bets), log(wealth), wealth, peak)))


if __name__ == '__main__':
    report(*sys.argv[1:])
