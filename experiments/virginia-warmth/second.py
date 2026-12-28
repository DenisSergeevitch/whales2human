"""Second program for the test of the plan, written from its text alone, first from an earlier one, blind to the other.

python second.py FOLDER          the three *-measured.csv and the two *-floor.csv in one folder
python second.py TRAINS FLOOR    the same in two folders
"""
import sys
from csv import DictReader
from datetime import datetime, timedelta

import numpy as np

YEARS = {'VAC2018-510': '2019', 'VAC2019-510': '2020'}


def hours(text, form):
    return (datetime.strptime(text, form) - datetime(2019, 1, 1, 12)) / timedelta(hours=1)


def load(trains, floor):
    seen = {}
    for name in ('virginia', 'listed', 'fresh'):
        for row in DictReader(open(f'{trains}/{name}-measured.csv')):
            if row['role'] != 'usual' and float(row['twin']) > 0.2 and float(row['third']) < 0.1:
                key = row['recorder'], row['recording'], int(row['first']), float(row['bearing'])
                seen[key] = float(row['twin_ms']), float(row['interval'])
    out = []
    for name, year in YEARS.items():
        rows = np.array(sorted((hours(start, '%Y%m%dT%H%M%SZ') + first / 120, bearing, *values)
                               for (recorder, start, first, bearing), values in seen.items()
                               if recorder == name and year + '03' <= start[:6] <= year + '07'))
        water = np.array(sorted((hours(row['hour'], '%Y%m%d%H') + int(row['minute']) / 60, float(row['celsius']))
                                for row in DictReader(open(f'{floor}/{name}-floor.csv'))))
        time, night = rows[:, 0], np.floor(rows[:, 0] / 24).astype(int)
        apart, turn = night - night[:, None], np.abs((rows[:, 1] - rows[:, 1:2] + 180) % 360 - 180)
        i, j = np.nonzero((apart >= 1) & (apart <= 7) & (turn <= 5 + 1e-9))
        days = np.arange(np.ceil((water[0, 0] - time[0]) / 24), np.floor((water[-1, 0] - time[-1]) / 24) + 1)
        out.append(dict(name=name, time=time, night=night - night[0], hour=time / 24 % 1, water=water, i=i, j=j,
                        moves=days[np.abs(days) >= 7], gap=np.log(rows[:, 2]), pace=np.log(rows[:, 3])))
    return out


def warmth(rec, later=0):
    return np.interp(rec['time'] + later, *rec['water'].T)


def terms(rec, begin=None):
    """The hour with a curve over the nights, or with levels of 14 nights that begin on night `begin`."""
    night, group = rec['night'] / rec['night'].max(), (rec['night'] - (begin or 0)) // 14
    levels = night[:, None] ** [0, 1, 2] if begin is None else group[:, None] == np.unique(group)
    return np.column_stack([rec['hour'], levels])


def clean(recs, what, begin=None, later=0):
    """Per recorder what is left of the temperature and of the gap, and the weight."""
    for rec in recs:
        columns = terms(rec, begin)
        x, y = (v - columns @ np.linalg.lstsq(columns, v, rcond=None)[0] for v in (warmth(rec, later), rec[what]))
        yield x, y, (len(y) - columns.shape[1]) / (y @ y)


def fit(recs, parts):
    """Slope and half width of its interval in % per degree, with the middle one of the 7 errors."""
    parts, errors = list(parts), []
    top, bottom = sum(w * np.array([x @ y, x @ x]) for x, y, w in parts)
    slope = top / bottom
    for begin in range(7):
        sums = [np.bincount(np.unique((rec['night'] - begin) // 7, return_inverse=True)[1], w * x * (y - slope * x))
                for rec, (x, y, w) in zip(recs, parts)]
        errors.append(np.sqrt(sum(s @ s for s in sums) / (1 - 1 / sum(map(len, sums)))) / bottom)
    return 100 * slope, 196 * np.median(errors)


def shares(recs, sums):
    """Slope, shares of the wrong dates with a correlation as low and as high (squares of the gap cancel), number."""
    (t1, b1), (t2, b2) = (np.array([sums(k, 24 * d) for d in rec['moves']]).reshape(-1, 2).T
                          for k, rec in enumerate(recs))
    wrong, (top, bottom) = np.add.outer(t1, t2) / np.sqrt(np.add.outer(b1, b2)), np.add(sums(0, 0), sums(1, 0))
    low, high = (np.mean(side * wrong >= side * top / np.sqrt(bottom)) if wrong.size else 1 for side in (-1, 1))
    return 100 * top / bottom, low, high, wrong.size


def score(recs, what):
    parts = list(clean(recs, what))
    curve, alone = fit(recs, parts), [fit([rec], [part]) for rec, part in zip(recs, parts)]
    levels = np.median([fit(recs, clean(recs, what, begin)) for begin in range(14)], axis=0)
    tops, bottoms = ([slope + side * half for slope, half in (curve, levels)] for side in (1, -1))
    takers = [np.eye(len(rec['time'])) - terms(rec) @ np.linalg.pinv(terms(rec)) for rec in recs]

    def step(k, later):
        x, (_, y, w) = takers[k] @ warmth(recs[k], later), parts[k]
        return w * (x @ y), w * (x @ x)

    def pair(k, later):
        x, y = (v[recs[k]['j']] - v[recs[k]['i']] for v in (warmth(recs[k], later), recs[k][what]))
        return x @ y, x @ x

    (_, low, high, tries), (pairs, pairs_low, *_), verdict = shares(recs, step), shares(recs, pair), 'unclear'
    if max(tops) < 0 and low < 0.05 and max(a[0] for a in alone) < 0:
        verdict = 'it follows, closer together when warmer'
    elif min(bottoms) > 0 and high < 0.05 and min(a[0] for a in alone) > 0:
        verdict = 'the other way round'
    elif min(bottoms) > -3.0:
        verdict = 'less than in fish, if at all'
    left = [[np.std(t @ warmth(rec, 24 * d), ddof=4) for d in (0, *rec['moves'])] for rec, t in zip(recs, takers)]
    return dict(slopes=(curve, levels, *alone), low=low, high=high, tries=tries, verdict=verdict, pairs=pairs,
                pairs_low=pairs_low, left=left, touches=bottoms[0] <= -3.0 and tops[0] >= -5.5,
                earlier=[fit(recs, clean(recs, what, later=-h))[0] for h in (6, 12, 24)])


def main(trains, floor):
    recs = load(trains, floor)
    gap, pace = score(recs, 'gap'), score(recs, 'pace')
    for rec, left in zip(recs, gap['left']):
        print(f'{rec["name"]}: {len(left) - 1} moves, {len(rec["time"])} trains, {len(set(rec["night"]))} nights, '
              f'degrees left {left[0]:.2f}, middle of the wrong dates {np.median(left[1:] or np.nan):.2f}')
    for what, got in (('GAP', gap), ('PACE', pace)):
        print(f'{what}, % per degree')
        for name, (slope, half) in zip(('step 2', 'step 3', *YEARS), got['slopes']):
            print(f'  {name:14} {slope:+.2f} [{slope - half:+.2f}, {slope + half:+.2f}]')
        print('  6, 12, 24 h earlier  ' + '  '.join(f'{slope:+.2f}' for slope in got['earlier']))
        print(f'  pairs          {got["pairs"]:+.2f}, {sum(len(rec["i"]) for rec in recs)} pairs')
    same = 'also' if gap['pairs'] < 0 and gap['pairs_low'] < 0.05 else 'not shown'
    print(f'VERDICT, gap     {gap["verdict"]}\n'
          f'  wrong dates    {100 * gap["low"]:.4f}% as low, {100 * gap["high"]:.4f}% as high, of {gap["tries"]}\n'
          f'  -3.0 to -5.5%  {"touches" if gap["touches"] else "misses"} step 2\n'
          f'  second test    {100 * gap["pairs_low"]:.4f}% as low, {same} among callers of one place (only for a yes)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[-1])
