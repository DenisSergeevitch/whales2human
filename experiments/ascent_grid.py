"""Intersect the pressure screen with #509's original-minute sample. No model fit."""
import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from last_ascent import FLAG, crossing, records, shallow

# Add hundredths of a second to the second clock to obtain the first.
PAIRS = [('119a', '119b', 187017), ('061b', '061c', 383384),
         ('078a', '078c', 246684), ('090a', '090b', 144972), ('091a', '091b', 201147)]
NS = 10**9


def marks(root):
    path = root / 'S429C/clall.txt'
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    if digest != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
        raise ValueError('wrong clall.txt')
    names = {('"sw'+('14_' if tag.startswith('119') else '15_')+tag+'"').encode(): tag
             for a, b, _ in PAIRS for tag in (a, b)}
    times = defaultdict(set)
    with path.open('rb') as stream:
        next(stream)
        for line in stream:
            _, time, name, _ = line.split()
            if name in names:
                times[names[name]].add(round(float(time)*NS))
    return {k: np.array(sorted(v)) for k, v in times.items()}


def window(x, end, duration):
    a, b = np.searchsorted(x, [end-duration*NS, end], side='right')
    return x[a:b]


def shared(x, y):
    for i in range(len(x)-4):
        for j in range(len(y)-4):
            if abs(x[i]-y[j]) > 2_500_000_000:
                continue
            if max(abs(np.diff(x[i:i+5])-np.diff(y[j:j+5]))) <= 2_000_000:
                return True
    return False


def candidates(a, b, offset, sensors, clicks):
    p, pitch = sensors[b]
    other = sensors[a][0]
    for j in range(6000, len(p)-1900, 600):
        time = j*10 + offset
        if not (60_000 <= time < len(other)*10 and shallow(p, pitch, j)):
            continue
        k = (time-500)//10
        if np.median(other[k-9:k+1]) < 30:
            continue
        x = window(clicks[a], (time-500)*10_000_000, 20)
        gaps = np.diff(x)
        if np.count_nonzero((gaps >= NS//4) & (gaps <= 3*NS//2)) < 8:
            continue
        if shared(x, window(clicks[b], j*100_000_000, 60) + offset*10_000_000):
            continue
        span = np.ptp(p[j-300:j+1])
        yield b, j, span, crossing(p, j, 30, 1800)


def report(name, rows, sensors):
    by_crossing = defaultdict(list)
    flat, positives, later = 0, 0, 0
    future_ids = set()
    for tag, j, span, hit in rows:
        if hit is None:
            raise ValueError('missing outcome')
        low = span <= .25
        if hit:
            by_crossing[tag, hit].append(low)
        if low:
            flat += 1
            positives += bool(hit)
            p = sensors[tag][0]
            future = crossing(p, j, 30, len(p)-j-101)
            if future is None:
                raise ValueError('nonfinite future coverage')
            if future:
                later += 1
                future_ids.add((tag, future))
            print('flat', tag, j/10, float(span), 'within 180 s', hit/10, 'ever later', future/10)
        elif tag == '061c':
            print('retained 061c', j/10, float(span))
    changed = {k: v for k, v in by_crossing.items() if any(v)}
    print(name, 'minutes, flat, flat positive, flat with later crossing', len(rows), flat, positives, later)
    print('distinct later crossings for flat minutes', len(future_ids))
    print('positive minutes, crossings, lost some or all, lost all',
          sum(map(len, by_crossing.values())), len(by_crossing), len(changed), sum(map(all, changed.values())))
    for (tag, hit), flags in sorted(changed.items()):
        print('affected', tag, hit/10, 'removed', sum(flags), 'of', len(flags))


def main(root):
    sensors = {}
    for tag, p, pitch, _ in records(root):
        end = min(len(p)//10, FLAG.get(tag, len(p)//10))*10-300
        sensors[tag] = p[:end], pitch[:end]
    clicks = marks(root)
    dev, april = [], []
    for a, b, offset in PAIRS:
        dest = april if a == '091a' else dev
        dest.extend(candidates(a, b, offset, sensors, clicks))
        dest.extend(candidates(b, a, -offset, sensors, clicks))
    if (len(dev), sum(x[2] <= .25 for x in dev), len(april)) != (68, 17, 66):
        raise ValueError('recheck the #509 sample')
    report('development', dev, sensors)
    report('April', april, sensors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    main(parser.parse_args().data)
