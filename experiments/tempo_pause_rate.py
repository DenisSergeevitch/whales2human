"""Verify within-buzz rates in the DSWP release. Never score pauses."""
import argparse
from collections import Counter
from decimal import Decimal
import csv
import hashlib
import math
from itertools import pairwise
from pathlib import Path
from statistics import median

EVENTS = '69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a'
CLICKS = '1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75'
TOL = 1e-6  # absolute Hz


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    with path.open(encoding='utf8', newline='') as src:
        yield from csv.DictReader(src)


def check(events, clicks):
    times = {}
    for row in read(clicks, CLICKS):
        k = row['event_id']
        t = times.setdefault(k, [])
        if int(row['click_index']) != len(t)+1:
            raise ValueError(f'Click order for {k}')
        t.append(Decimal(row['click_time_from_buzz_start_s']))
    n = len(times)
    total = sum(map(len, times.values()))
    errors, alt, even = [], [], []
    flagged, spans = {}, []
    max_duration = 0.0
    for row in read(events, EVENTS):
        k = row['event_id']
        precise = times.pop(k)
        cuts = [0]
        for j,(x,y) in enumerate(pairwise(precise),1):
            if y-x >= Decimal('0.2785'):
                spans.append((float(y-x), k, j))
                cuts.append(j)
        if len(cuts) > 1:
            flagged[k] = [b-a for a,b in pairwise(cuts+[len(precise)])]
        t = list(map(float,precise))
        if not (t[0] == 0 and len(t) == int(row['n_clicks']) >= 2 and all(map(math.isfinite, t))):
            raise ValueError(f'Unusable click count or clock for {k}')
        duration = float(row['buzz_duration_s'])
        max_duration = max(max_duration, abs(t[-1] - duration))
        gaps = [y-x for x,y in pairwise(t)]
        if min(gaps) < 0:
            raise ValueError(f'Unordered times for {k}')
        if not row['median_click_rate_hz']:
            print('missing rate', k, 'clicks', len(t), 'zero intervals', gaps.count(0.0))
            continue
        if min(gaps) == 0:
            raise ValueError(f'Zero gap with recorded rate for {k}')
        label = float(row['median_click_rate_hz'])
        errors.append(abs(label - median(1/d for d in gaps)))
        alt.append(abs(label - 1/median(gaps)))
        even.append(len(gaps) % 2 == 0)
    if times:
        raise ValueError('Unmatched click records')
    print('events', n, 'clicks', total, 'first-to-last max duration error (s)', f'{max_duration:.5g}')
    print('median of reciprocal gaps', len(errors), 'max absolute error (Hz)', f'{max(errors):.5g}')
    print('reciprocal of median gap differs by >1e-6 Hz', sum(d > TOL for d in alt),
          'of', sum(even), 'even-gap events,',
          sum(d > TOL and not flag for d, flag in zip(alt, even)), 'odd-gap events')
    if max_duration > 1e-6 or not all(d <= TOL for d in errors):
        raise ValueError('Rate or duration mismatch')
    gap, event, index = max(spans)
    print('gaps >= .2785 s', len(spans), 'events', len(flagged),
          'events with internal gap >6 s', len({k for d,k,i in spans if d > 6}))
    print('longest',event,index,index+1,gap,'blocks',flagged[event])
    print('runs >=30 clicks',sorted(Counter(sum(v >= 30 for v in blocks)
                                            for blocks in flagged.values()).items()))
    return set(flagged)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('events', type=Path, help='data/dswp/buzz_events.csv')
    parser.add_argument('clicks', type=Path, help='data/dswp/buzz_clicks.csv')
    args = parser.parse_args()
    check(args.events, args.clicks)
