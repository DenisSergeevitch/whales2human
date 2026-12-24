"""Check return labels against a spare channel pair. See bombyx-witness-plan.md."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy import ndimage, signal

FS = 256000
FILTER = signal.butter(4, (2500, 18000), 'bandpass', fs=FS, output='sos')


def lag(raw, x, i, left, right):
    a = x[left, i-128:i+128]
    b = x[right, i-384:i+384]
    denom = np.sqrt((a @ a) * np.correlate(b*b, np.ones(256)))
    cc = np.divide(np.correlate(b, a), denom, out=np.zeros(513), where=denom > 0)
    k = int(cc.argmax())
    if cc[k] < .60 or cc[k] - cc[np.abs(np.arange(513)-k) > 16].max() < .05:
        return None
    for channel, centre in ((left, i), (right, i+k-256)):
        v = raw[centre-128:centre+128, channel]
        if v.min() == -32768 or v.max() == 32767:
            return None
    return k-256


def detect(raw, counts):
    x = signal.sosfilt(FILTER, raw.T)
    power = ndimage.uniform_filter1d(x[0]**2, 101)
    peaks = np.flatnonzero((power == ndimage.maximum_filter1d(power, 5121))
                           & (power >= 16*np.median(power[:FS])) & (power > 0))
    witness = ndimage.uniform_filter1d(x[3]**2, 101)
    events, readings = [], []
    for i in map(int, peaks):
        if not (FS <= i < 598*FS//100 or 6*FS <= i < 798*FS//100):
            continue
        if power[i-2560:i].max() == power[i]:
            continue
        counts['peaks'] += 1
        d = tuple(lag(raw, x, i, 0, ch) for ch in (1, 2))
        if None in d:
            continue
        counts['main'] += 1
        j = i - 256 + int(witness[i-256:i+257].argmax())
        events.append((i, d, lag(raw, x, j, 3, 4)))
        z = lag(raw, x, i, 0, 3)
        if z is not None:
            readings.append((i, (*d, z), lag(raw, x, i, 0, 4)))
    return events, readings


def distance(a, b):
    return max(abs(x-y) for x, y in zip(a[1], b[1]))


def fits(a, b):
    return b[0]-a[0] <= 3*FS//2 and distance(a, b) <= 12


def eligible(events, counts):
    tracks = []
    for e in events:
        if e[0] >= 6*FS:
            break
        near = [t for t in tracks if fits(t[-1], e)]
        if len(near) > 1:
            counts['collisions'] += 1
            for t in near:
                tracks.remove(t)
        elif near:
            near[0].append(e)
        else:
            tracks.append([e])
    for t in tracks:
        if regular(t[-4:], counts):
            yield t[-4:]


def regular(t, counts=None):
    if len(t) < 4:
        return False
    if counts is not None:
        counts['four'] += 1
    if 6*FS-t[-1][0] > 13*FS//10:
        return False
    if counts is not None:
        counts['recent'] += 1
    gaps = [y[0]-x[0] for x, y in zip(t, t[1:])]
    if not all(35*FS//100 <= g <= 13*FS//10 for g in gaps):
        return False
    if counts is not None:
        counts['range'] += 1
        print('gaps in samples', gaps, 'last four', t)
    m = median(gaps)
    return all(5*abs(g-m) <= m for g in gaps)


def separated(a, b):
    return (distance(a[-1], b[-1]) >= 40 and
            min(a[-1][0], b[-1][0])-max(a[0][0], b[0][0]) >= FS//2)


def possible_copy(a, b):
    delays = sorted(y[0]-x[0] for x in a for y in b)
    return any(v-u <= 8*FS//1000 for u, v in zip(delays, delays[2:]))


def all_fours(events):
    links = {e: [p for p in events if 35*FS//100 <= e[0]-p[0] <= 13*FS//10
                 and distance(p, e) <= 12] for e in events}
    for d in events:
        if 6*FS-d[0] > 13*FS//10:
            continue
        for c in links[d]:
            for b in links[c]:
                for a in links[b]:
                    if regular((a, b, c, d)):
                        yield (a, b, c, d)


def support(events, detail=False):
    tracks = list(all_fours(events))
    if not tracks:
        return False, False, False
    ends = {t[-1] for t in tracks}
    span = [max(v)-min(v) for v in zip(*(e[1] for e in ends))]
    if detail:
        print('fours', len(tracks), 'ends', len(ends), 'spans', span)
    # Even the widest pair of endpoints must pass the same separation test.
    if max(span) < 40:
        return True, False, False
    pair = False
    for a, b in combinations(tracks, 2):
        if not separated(a, b) or not set(a).isdisjoint(b) or possible_copy(a, b):
            continue
        pair = True
        u, v = stable(a), stable(b)
        if u is not None and v is not None and abs(u-v) >= 32:
            return True, True, True
    return True, pair, False


def missed_bound(past, counts):
    def feasible(a, b, steps):
        return (35*FS*steps//100 <= b[0]-a[0] <= 13*FS*steps//10
                and distance(a, b) <= 12*steps)

    ends, bounded = set(), set()
    for a, b, c in combinations(past, 3):
        if 6*FS-c[0] > 13*FS//10:
            continue
        # Single and doubled gap ranges overlap. At most one gap exceeds 1.3 s.
        lo, hi = sorted((b[0]-a[0], c[0]-b[0]))
        if not (35*FS//100 <= lo <= 13*FS//10 and hi <= 26*FS//10):
            continue
        valid = [e[2] for e in (a, b, c) if e[2] is not None]
        if any(abs(u-v) <= 24 for u, v in combinations(valid, 2)):
            ends.add(c)
            if any(feasible(a, b, n) and feasible(b, c, m)
                   for n, m in ((1, 1), (1, 2), (2, 1))):
                bounded.add(c)
    for key, endpoints in [('missed_bound', ends), ('with_lag_limit', bounded)]:
        possible = any(distance(a, b) >= 40 for a, b in combinations(endpoints, 2))
        counts[key] += int(possible)
        if possible and key == 'with_lag_limit':
            print('possible ends', sorted(endpoints))


def skipped(events, counts):
    past = [e for e in events if e[0] < 6*FS]
    counts['past'] += len(past)
    missed_bound(past, counts)
    keys = ('any_four', 'possible_pair', 'spare_pair')
    counts.update(dict(zip(keys, map(int, support(past, detail=True)))))
    for shift in range(1, len(past)):
        decoy = [(e[0], *past[j-shift][1:]) for j, e in enumerate(past)]
        for key, ok in zip(keys, support(decoy)):
            counts['shift_'+key] += ok/(len(past)-1)


def stable(t):
    values = [e[2] for e in t if e[2] is not None]
    if len(values) >= 3:
        m = median(values)
        if all(abs(v-m) <= 12 for v in values):
            return m
    return None


def follow(t, future):
    return next((e for e in future if fits(t[-1], e)), None)


def vote(event, own, other):
    if event is None:
        return 'missing'
    v = event[2]
    if v is None:
        return 'unclear'
    if abs(v-own) <= 12:
        return 'own'
    return 'swapped' if abs(v-other) <= 12 else 'neither'


def check(events, counts, label):
    histories = sorted(eligible(events, counts), key=lambda t: t[-1][0])
    future = [e for e in events if e[0] >= 6*FS]
    counts['blocks'] += 1
    counts['histories'] += len(histories)
    print(label, 'histories', len(histories))
    for t in histories:
        m = stable(t)
        e = follow(t, future)
        print('track', t, 'median', m, 'first', e)
        if m is not None:
            counts['stable'] += 1
            if e is not None:
                counts['returned'] += 1
                if e[2] is not None and abs(e[2]-m) <= 12:
                    counts['matched'] += 1

    if len(histories) != 2:
        return
    counts['two'] += 1
    a, b = histories
    if distance(a[-1], b[-1]) < 40:
        return
    counts['apart'] += 1
    if not separated(a, b):
        return
    counts['overlap'] += 1
    copy = possible_copy(a, b)
    if copy:
        counts['copy'] += 1
    # Keep the no-veto reading separately.
    key = 'copy_' if copy else ''
    ma, mb = stable(a), stable(b)
    if ma is None or mb is None:
        return
    counts[key+'both_stable'] += 1
    if abs(ma-mb) < 32:
        return
    counts[key+'distinguished'] += 1
    ea, eb = follow(a, future), follow(b, future)
    # Last vectors differ by at least 40, so radius-12 matches cannot overlap.
    assert ea is None or ea != eb
    votes = vote(ea, ma, mb), vote(eb, mb, ma)
    print(label, 'copy' if copy else 'primary', votes)
    for v in votes:
        counts[key+v] += 1
    if votes[0] == votes[1] and votes[0] in ('own', 'swapped'):
        counts[key+'pair_'+votes[0]] += 1


def first_pair(rows):
    for j, b in enumerate(rows):
        for a in reversed(rows[:j]):
            if b[0]-a[0] >= FS//4 and any(abs(a[1][k]-b[1][k]) >= 40 for k in (0, 1)):
                return a, b


def calibration(blocks, omit=None):
    out = Counter()
    for day in sorted({label[:8] for label in blocks} - {omit}):
        train = [(*xyz, 1, w) for label, rows in blocks.items() if label[:8] not in (omit, day)
                 for _, xyz, w in rows if w is not None]
        data = np.asarray(train, float).reshape(-1, 5)
        beta, _, rank, _ = np.linalg.lstsq(data[:, :4], data[:, 4], rcond=1e-10)

        def predict(row):
            return float(beta @ (*row[1], 1))

        c = Counter()
        for label, rows in blocks.items():
            if label[:8] != day:
                continue
            complete = [r for r in rows if r[2] is not None]
            c['four'] += len(rows)
            c['five'] += len(complete)
            if rank == 4:
                for a, b in zip(complete, complete[1:]):
                    c['n'] += 1
                    c['model'] += abs(predict(b)-b[2])
                    c['copy'] += abs(a[2]-b[2])
            pair = first_pair(rows)
            if pair is None:
                continue
            a, b = pair
            c['pair'] += 1
            if a[2] is None or b[2] is None:
                continue
            c['measured'] += 1
            if rank < 4:
                continue
            p, q = map(predict, pair)
            if omit is None:
                print(label, 'peak pair', a, b, 'predicted', round(p, 2), round(q, 2))
            if abs(p-q) >= 32:
                c['apart'] += 1
                va, vb = vote(a, p, q), vote(b, q, p)
                if va == vb and va in ('own', 'swapped'):
                    c[va] += 1
        assert c['own']+c['swapped'] <= c['apart'] <= c['measured'] <= c['pair']
        out.update(c)
        out['better'] += c['model'] < c['copy']
        out['won_dates'] += c['own'] > 0
        if omit is None:
            print(day, 'rank', rank, dict(c), 'errors', errors(c))
    if omit is not None:
        return out['own']-out['swapped']
    deletions = {d: calibration(blocks, d) for d in sorted({s[:8] for s in blocks})}
    print('calibration', dict(out), 'errors', errors(out))
    print('refits', deletions, 'pass', out['better'] >= 3 and out['own'] >= 6
          and out['won_dates'] >= 3 and min(deletions.values()) > 0)


def errors(c):
    if c['n']:
        return [round(c[key]/c['n'], 3) for key in ('model', 'copy')]


def run(folder):
    readings = {}
    by_date = defaultdict(Counter)
    manifest = Path(__file__).with_name('bombyx-witness.sha256')
    for line in manifest.read_text().splitlines():
        digest, start, source = line.split()
        stem = Path(source).name[:15]
        data = (folder/(stem+'.pcm')).read_bytes()
        if len(data) != 40*FS*10 or sha256(data).hexdigest() != digest:
            raise ValueError('Check range for '+source)
        blocks = np.frombuffer(data, '<i2').reshape(5, 8*FS, 5)
        for k, raw in enumerate(blocks):
            c = by_date[stem[:8]]
            label = f'{stem}+{int(start)+8*k}'
            events, readings[label] = detect(raw, c)
            check(events, c, label)
            skipped(events, c)
    total = Counter()
    for date, c in sorted(by_date.items()):
        print(date, dict(c))
        total.update(c)
    assert len(by_date) == 4 and total['blocks'] == 30
    assert total['with_lag_limit'] <= total['missed_bound'] <= total['blocks']
    assert total['spare_pair'] <= total['possible_pair'] <= total['any_four']
    print('total', dict(total))
    wins, losses = total['pair_own'], total['pair_swapped']
    deletions = [wins-losses-c['pair_own']+c['pair_swapped'] for c in by_date.values()]
    days = sum(c['pair_own'] > 0 for c in by_date.values())
    print('own swapped days', wins, losses, days, 'deletions', sorted(deletions),
          'pass', wins >= 6 and days >= 3 and min(deletions) > 0)
    calibration(readings)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
