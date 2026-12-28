"""One proposal for two tilts, evaluated on dates excluded from fitting."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean

source = Path('experiments/ble-joint-assignment/assignments.csv')
pin = '1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1'


def same(r, other):
    return all(r['first_'+k] == r[other+'_'+k] for k in ('old', 'new'))


def cell(r):
    return same(r, 'ranked'), same(r, 'L280'), r['L89_real'] == '1'


def options(r):
    return [k for k in ('L280', 'first') if r[k+'_real'] == '1']


def train(rows, day):
    net = Counter()
    for r in rows:
        if r['utc'][:10] != day and r['first'] and len(options(r)) == 2:
            net[cell(r)] += int(r['first'])-int(r['L280'])
    return net


def evaluate(rows, day):
    net = train(rows, day)
    stats = Counter()
    for r in rows:
        if r['utc'][:10] != day:
            continue
        choices = options(r)
        fallback = choices[0] if choices else None
        pick = 'first' if len(choices) == 2 and net[cell(r)] > 0 else fallback
        if not r['first']:
            stats['unlabelled'] += 1
            stats['unknown_'+str(pick)] += 1
            continue
        stats['n'] += 1
        stats['both'] += len(choices) == 2
        stats['issued'] += bool(pick)
        stats['switch'] += pick != fallback
        base = int(r[fallback]) if fallback else 0
        win = int(r[pick]) if pick else 0
        stats['fallback'] += base
        stats['policy'] += win
        stats['miss'] += bool(pick) and not win
        stats['gain'] += win > base
        stats['loss'] += win < base
        stats['union'] += max(int(r[k]) for k in ('first', 'L280'))
        for k in ('first', 'L280'):
            stats[k] += int(r[k])
    return stats


def main():
    raw = source.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == pin
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert len({r['utc'] for r in rows}) == len(rows) == 228
    for r in rows:
        assert bool(r['first']) == bool(r['L280']) == (r['panel'] != 'unlabelled')
        for k in ('first', 'L280', 'L89', 'ranked'):
            assert (r[k+'_real'] == '1') == all(r[k+'_'+s] for s in ('old', 'new'))
            assert r[k] != '1' or r[k+'_real'] == '1'
    daily = {day: evaluate(rows, day) for day in sorted({r['utc'][:10] for r in rows})}
    total = sum(daily.values(), Counter())
    fields = ('n both first L280 fallback union issued policy miss switch gain loss '
              'unlabelled unknown_first unknown_L280 unknown_None').split()
    print('date', *fields)
    for day, stats in [*daily.items(), ('all', total)]:
        print(day, *(stats[f] for f in fields))
    assert (total['n'], total['first'], total['L280'], total['union']) == (143, 29, 50, 62)
    net = total['policy']-total['fallback']
    macro = mean((s['policy']-s['fallback'])/s['n'] for s in daily.values() if s['n'])
    omitted = [net-s['gain']+s['loss'] for s in daily.values() if s['n']]
    print('equal-date gain', round(macro, 7), 'omit net', *omitted)
    print('pass', net >= 5 and macro > 0 and min(omitted) > 0)


if __name__ == '__main__':
    main()
