"""Cross-check every effective cutoff with the independent nanosecond parser.

Usage: python -I scope_check.py PACIFIC MEDITERRANEAN DOMINICA PAIRS
"""
from bisect import bisect_right
from fractions import Fraction
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


def scan(calendar, four):
    # 1.323 is a post-hoc illustration of the adverse Dominica result.
    # Adding it cannot change the range over the full interval.
    cutoffs = {Fraction(13,10), Fraction(3,2), Fraction(1323,1000)}
    dates = []
    for day, rows in calendar.items():
        events = []
        for x in rows:
            if min(x) <= 50000000 or (four and len(x) != 4):
                continue
            ratio = max(x)/min(x)
            if ratio > Fraction(3,2):
                continue
            if ratio > Fraction(13,10):
                cutoffs.add(ratio)
            a, b = x[0] == max(x), x[-1] == max(x)
            c = max(x[1:-1]) == max(x)
            m = len(x)
            low = -1 if b else int(not c)
            high = 1 if a else -int(not c)
            events.append((ratio, (low, high, int(not c)-2/m, int(a or b)-2/m,
                                   (a-b)/x.count(max(x)))))
        if events:
            key, total = [], [0.]*5
            means = []
            for n, (ratio, values) in enumerate(sorted(events),1):
                key.append(ratio)
                total = [v+z for v,z in zip(total,values)]
                means.append([v/n for v in total])
            dates.append((key,means))
    views = []
    for threshold in sorted(cutoffs):
        sample = []
        for key, means in dates:
            n = bisect_right(key,threshold)
            if n:
                sample.append(means[n-1])
        views.append(list(map(fmean,zip(*sample))))
        if threshold == Fraction(1323,1000):
            print('illustration at 1.323, least first minus last', f'{views[-1][0]:+.8f}')
    names = ('low','high','least','greatest','fractional')
    print('four only', four, 'bound, at 1.3, at 1.5, minimum, maximum')
    for label, series in zip(names,zip(*views)):
        print(label, *(f'{x:+.8f}' for x in (series[0],series[-1],min(series),max(series))))


if __name__ == '__main__':
    for name, calls in check.read_views(*map(Path,sys.argv[1:])):
        print('archive', name)
        scan(calls, False)
        scan(calls, True)
