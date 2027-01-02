"""Order-only challenge to the click-four forecast. See order-plan.md."""

import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as base
from early import Mark, PROMPTS, S, motion, streams, trials
from check_order import verify
from mirror import support
from order_score import MS, arm, category, relative, score


def extra_views(raw, may):
    # These are other instruments or overlapping/disputed excerpts, never extra votes.
    blocks = defaultdict(list)
    for i, row in raw.items():
        tag = row['Tag']
        if tag in base.ROSTER or tag == 'sw133b':
            continue
        start = round(float(row['TsTo'])*S)
        if tag == 'sw078c' and start >= 16346*S:
            continue
        role = row['Whale']
        if row['Focal'] != ('1.0' if role == '1' else '0.0'):
            role = None
        times = [start]
        for k in range(1, min(4, int(row['nClicks']))):
            v = row[f'ICI{k}'].strip()
            if v in ('', 'NA') or float(v) <= 0:
                break
            times.append(times[-1]+round(float(v)*S))
        split = tag == 'sw091a' and start >= 6432*S
        blocks[tag, row['REC'], row['Bout'], split].append(Mark(i, role, tuple(times)))
    checks = base.checked(HERE.parent/'sensor-shape.sha256',
                          'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac')
    for name in ('sw140b_Coda_19', 'sw140b_Coda_21', 'sw140b_Coda_26',
                 'sw140b_Coda_27', 'sw143a_Coda_8'):
        path = may/(name+'.xls')
        # The two disputed sheets were hashed by streams() before exclusion.
        if name not in ('sw140b_Coda_27', 'sw143a_Coda_8'):
            pin = next(line.split()[0] for line in checks.read_text().splitlines() if line.endswith(path.name))
            base.checked(path, pin)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(1, sheet.nrows):
            n, role = sheet.row_values(j, 0, 2)
            if n and role != '':
                times = tuple(round(v*S) for v in sheet.row_values(j, 4, 4+min(int(n), 4)))
                blocks[name, '', '', 0].append(Mark(j+1, str(int(role)), times))
    print('Extra views (unpooled): qualifying interior, LSS hits/n, SSL hits/n')
    print('  sw133b: no Focal; not scored')
    for name, keys in groupby(sorted(blocks), key=lambda k: k[0]):
        counts = Counter()
        for key in keys:
            calls = sorted(blocks[key], key=lambda c: (c.t, c.line))
            start = 0
            for i in range(1, len(calls)+1):
                if i < len(calls) and calls[i].t-calls[i-1].t <= 20*S:
                    continue
                for r in trials(key, calls[start:i], defaultdict(Counter)):
                    if r.interior:
                        counts[arm(r)] += 1
                        counts[arm(r), 'hit'] += r.b is not None
                start = i
        print(' ', name, sum(counts[k] for k in (-1, 0, 1)),
              *(f'{counts[k, "hit"]}/{counts[k]}' for k in (1, -1)))


def census(rows, sensors):
    eligible = []
    for source in ('G', 'M'):
        count = defaultdict(Counter)
        for r in rows:
            if not r.group.startswith(source):
                continue
            c = count[category(r)]
            if source == 'G':
                lo, hi = sensors[r.piece[0]][2:4]
                if r.a.t/S < lo or r.a.clicks[3]/S+1 > hi:
                    c['wear'] += 1
                    continue
            eligible.append(r)
            if prompted(r):
                c['prompt'] += 1
            elif r.concurrent:
                c['concurrent'] += 1
            elif r.edge:
                c['edge'] += 1
                c['edge hits'] += r.b is not None
            else:
                c['scored'] += 1
                c['hits'] += r.b is not None
        print(source, 'wear prompt concurrent edge edge-hits scored hits')
        for label, c in sorted(count.items()):
            print(' ', label, *(c[k] for k in ('wear', 'prompt', 'concurrent', 'edge', 'edge hits', 'scored', 'hits')))
    return eligible


def prompted(row):
    return row.group.startswith('G') and row.a.line in PROMPTS


def check_hits(rows, starts, flags, rule):
    # Reuse the complete hit audit, not a stereo subset chosen by direction.
    file = base.checked(HERE/'early.txt', '55597f5f6f769a0e79199a8a4903f10dd72177ae074403c61d92a26a467f30fd')
    screen = {}
    for line in file.read_text().splitlines():
        fields = line.split()
        if fields and fields[0].isdigit() and len(fields) == 13:
            screen[int(fields[0]), int(fields[1])] = int(fields[-1])
    assert len(screen) == 10
    for source in ('G', 'M'):
        for side in (1, -1):
            hits = [r for r in rows if r.group.startswith(source) and rule(r) == side and r.b is not None]
            delays = [starts[r.piece[0], r.b]-r.a.clicks[3] for r in hits]
            pair = [(r.a.line, r.b) for r in hits if source == 'G']
            stereo = [screen[k] for k in pair if k in screen]
            print(source, 'first' if side == 1 else 'last', 'hits', len(hits),
                  'within 4ms of either boundary', sum(x <= 4*MS or x > 996*MS for x in delays),
                  'flagged B', sum(b in flags for _, b in pair) if source == 'G' else 'NA',
                  'strong/joined', f'{sum(stereo)}/{len(stereo)}' if source == 'G' else 'NA')
            if rule == arm:
                for r, dt in zip(hits, delays):
                    print(f'  {r.piece[0]} {r.a.line}->{r.b} {dt/MS:.4f}ms')


def main(retag, dialogues, folder, may):
    raw, _, flags, sensors, _ = base.inputs(retag, dialogues, folder)
    pieces = dict(streams(raw, may))
    starts = {(p[0], c.line): c.t for p, calls in pieces.items() for c in calls}
    counts = defaultdict(Counter)
    rows = [r for p, calls in pieces.items() for r in trials(p, calls, counts)]
    for source, details in counts.items():
        print(source, 'no qualifying first four:', details['prefix unavailable'])
    worn = census(rows, sensors)
    eligible = [r for r in worn if not prompted(r)]
    primary = [r for r in eligible if r.interior]
    observed = {r.key: (arm(r), r.b) for r in primary}
    assert len(observed) == len(primary)
    verify(raw, may, sensors, observed)
    earlier = [r for r in primary if r.group.startswith('G')]
    extra = {r.key: x for r in earlier if (x := motion(r, sensors)) is not None}
    for rule in (arm, relative):
        print('Direction:', rule.__name__, '(first vs last)')
        check_hits(primary, starts, flags, rule)
        support(primary, rule)
        support(earlier, rule, extra)
        score('Ordered versus unordered', primary, rule, detail=True)

    score('Including prompts', [r for r in worn if r.interior])
    score('Including edges as listings', [r for r in eligible if not r.concurrent])
    score('Including concurrent', [r for r in eligible if not r.edge])
    score('Without sw140b', [r for r in primary if not r.piece[0].startswith('sw140b')])
    score('Unflagged A', [r for r in earlier if r.a.line not in flags])
    screened = [r for r in earlier if not any(c.line in flags and r.a.t-20*S <= c.t <= r.a.clicks[3]+S
                                              for c in pieces[r.piece])]
    score('Unflagged window', screened)
    covered = [r for r in earlier if r.key in extra]
    print('Pressure available:', len(covered), 'of', len(earlier))
    score('Same pressure subset, history only', covered)
    score('Plus pressure', covered, extra=extra)
    before = [r for key, block in pieces.items() for r in trials(key, block, counts, 'before')
              if r.key in observed]
    paired = {r.key for r in before}
    score('Same rows after', [r for r in primary if r.key in paired])
    score('Before: future order diagnostic', before, before=True)
    extra_views(raw, may)


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit('usage: order.py S19A.csv dialogues.csv S06 S04')
    main(*map(Path, sys.argv[1:]))
