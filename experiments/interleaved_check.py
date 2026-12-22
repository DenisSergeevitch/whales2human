"""Recount from decimal times, then reassign whole A openings preserving eligibility."""
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import accumulate
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

N = 10**9
MS = 10**6
DEV = {'061', '078', '085', '090', '106', '114', '119'}


def ns(x):
    return round(Decimal(str(x))*N)


def load(root, later):
    pins = {}
    for filename in ['inputs.sha256', 'paired-opening.sha256', 'may-audio.sha256']:
        for line in Path(__file__).with_name(filename).read_text().splitlines():
            h, k = line.split()
            pins[k] = h

    def checked(k):
        file = root/k
        assert hashlib.sha256(file.read_bytes()).hexdigest() == pins[k]
        return file

    full = defaultdict(set)
    with checked('S01/sperm-whale-dialogues.csv').open() as fp:
        for r in csv.DictReader(fp):
            if r['REC'].startswith('sw061b'):
                full[ns(r['TsTo'])].add(r['REC'])
    pre, data, blocked, owners = defaultdict(list), {}, set(), defaultdict(set)
    with checked(next(k for k in pins if k.startswith('dswp-'))).open() as fp:
        for i, row in enumerate(csv.DictReader(fp), 2):
            k = row['REC'], i
            day = row['Tag'][2:5]
            if not later and day not in DEV:
                continue
            n = int(row['nClicks'])
            g = [ns(row[f'ICI{j}']) for j in range(1, 41)]
            dt = [x for x in g if x > 0][:n-1]
            if n < 2 or len(dt) != n-1 or abs(sum(dt)-ns(row['Duration'])) > 100 or not row['Focal']:
                blocked.add(k)
            start = ns(row['TsTo'])
            if k[0] == 'sw061b00':
                rec, = full[start]
                pre[rec].append(start)
            data[k] = row['Whale'] == '1', list(accumulate(dt, initial=start))
            if data[k][0]:
                owners[day].add(row['Tag'])
    spans = sorted((min(v), max(v)) for v in pre.values())
    gaps = [(b[0]-a[1])/N for a, b in zip(spans, spans[1:])]
    assert min(gaps) > 30
    print('061b sections', sum(map(len, pre.values())), len(spans), *gaps)
    if later:
        for key in pins:
            if key.startswith(('S04/', 'Remote/')) and key.endswith('.xls'):
                file = checked(key)
                w = xlrd.open_workbook(str(file)).sheet_by_index(0)
                tag = key.startswith('S04/')
                if tag and (file.stem in ('sw143a_Coda_8', 'sw140b_Coda_27')
                            or any(w.cell_value(i, 1) not in [0, 1] for i in range(1, w.nrows))):
                    continue
                for i in range(int(tag), w.nrows):
                    v = w.row_values(i)
                    t = [ns(x) for x in v[4 if tag else 0:] if x != '']
                    k = file.stem, i+1
                    data[k] = tag and v[1] == 1, t
                    if len(t) < 2 or sorted(set(t)) != t:
                        blocked.add(k)
        with checked('S05/Haifa_annotations.csv').open() as fp:
            for i, r in enumerate(csv.DictReader(fp), 2):
                k = r['Recording'], i
                dt = [ns(r[f'ICI{j}']) for j in range(1, 40)]
                while dt and dt[-1] == 0:
                    dt.pop()
                assert k not in data and all(g >= 0 for g in dt)
                if not dt or min(dt) == 0:
                    print('irregular', i, k[0], len(dt))
                    if not dt or '--strict' in sys.argv:
                        blocked.add(k)
                dt = [g for g in dt if g]
                data[k] = False, list(accumulate(dt, initial=ns(r['TfS'])))
    seen, groups = defaultdict(list), defaultdict(list)
    for (rec, line), (b, t) in data.items():
        key = rec, line
        if b:
            dt = np.diff(t)
            for tag, a, g in seen[rec[2:5]]:
                if tag == rec[:6]:
                    continue
                full_match = len(dt) == len(g) and np.all(abs(dt-g) <= 2*MS)
                prefix = min(len(dt), len(g)) >= 3 and np.all(abs(dt[:3]-g[:3]) <= MS)
                if full_match or prefix:
                    blocked.update((a, key))
            seen[rec[2:5]].append((rec[:6], key, dt))
        if rec[2:5] not in owners or rec[:6] == min(owners[rec[2:5]]):
            groups[rec].append(key)
    return data, blocked, groups, checked, {v: k for k, ts in pre.items() for v in ts}


def rebuild(data, blocked, rec, keys):
    ordered = sorted(keys, key=lambda k: (data[k][1][0], k[1]))
    tagged = rec.startswith('sw')
    for key in ordered:
        b, times = data[key]
        start = times[0]
        if (tagged and not b) or key in blocked:
            continue
        past = [j for j in ordered if start-30*N <= data[j][1][0] <= start and j != key]
        if blocked.intersection(past) or any(start-2*MS <= v <= start for j in past for v in data[j][1]):
            continue
        own = [data[j][1] for j in past if data[j][0]]
        if not tagged:
            own = [data[j][1] for j in past if data[j][1][1] < start]
        if not own or (tagged and any(a[-1] >= v[0] for a, v in zip(own, own[1:]+[times]))):
            continue
        other = [j for j in past if not data[j][0]]
        lone = [j for j in other for t in data[j][1] if 0 < start-t <= N//2]
        if len(lone) != 1:
            continue
        a, = lone
        first, second = data[a][1][:2]
        if not 25*MS <= start-first <= 500*MS or not 25*MS <= second-start <= 500*MS:
            continue
        wait, lead, y = second-start, start-first, times[1]-start
        floor = wait+20*MS
        if y <= floor:
            continue
        past_gaps = [v[1]-v[0] for v in own]
        older = [data[j][1][1]-data[j][1][0] for j in other if data[j][1][1] < start]
        feasible = [v for v in past_gaps if v > floor]
        pool = feasible+([older[-1]] if tagged and older and older[-1] > floor else [])
        base = median(past_gaps[-3:])
        hold = max(floor, base)
        last = max(floor, past_gaps[-1])
        new = second-first
        alt = max(floor, older[-1]) if older else hold
        values = [lead, wait, y, hold, (new+hold)/2, new, max(floor, hold-(new-hold)/2),
                  last, median(feasible or [hold]), median(pool or [hold])]
        echo = abs(new-y) <= 2*MS
        hit = any(abs(v-times[1]) <= 2*MS for j in keys if j != key for v in data[j][1])
        extra = [base, (new+last)/2, (alt+hold)/2]
        yield key, a, [hit, echo], np.array(values+extra)/MS


def scramble(slots):
    # Longest wait first. Every previous choice still fits all shorter waits.
    rng = np.random.default_rng(448)
    gains = np.zeros((2, 999))
    actual = 0.
    varying = 0
    for name in sorted(slots):
        x = np.array(slots[name])
        lead, wait, y, hold, half = x[:, :5].T
        actual += sum(abs(y-hold)-abs(y-half))
        available = np.ones((999, len(y)), dtype=bool)
        index = np.empty_like(available, dtype=int)
        for j in np.argsort(-wait, kind='stable'):
            choices = available & (y-wait[j] > 20+1e-8)
            counts = choices.sum(1)
            assert min(counts) == max(counts) and min(counts) > 0
            rank = rng.integers(counts[0], size=999)
            i = np.argmax(choices.cumsum(1) > rank[:, None], axis=1)
            index[np.arange(999), i] = j
            available[np.arange(999), i] = False
        assert not available.any()
        varying += (index != np.arange(len(y))).any(axis=0).sum()
        base = np.maximum(wait[index]+20, x[:, 10])
        for k, shift in enumerate((lead, lead[index])):
            gains[k] += (abs(y-base)-abs(y-(base+shift+wait[index])/2)).sum(1)
    print('changed rows, tails wait and pair', varying,
          *((1+(gains >= actual-1e-7).sum(1))/1000))


def audio(checked, rec, pairs):
    x, rate = sf.read(checked('S04/'+rec+'.flac'))
    assert rate == 60000 and x.ndim == 1
    w = xlrd.open_workbook(str(checked('S04/'+rec+'.xls'))).sheet_by_index(0)
    power = abs(np.diff(x))

    def peak(t):
        j = round(t*rate)
        assert j >= 3720 and j+3720 < len(power)
        return max(power[j-120:j+121]) > max(
            max(power[k-120:k+121]) for k in (j+1200*v for v in [-3, -2, -1, 1, 2, 3]))

    for a, b, delta in pairs:
        u, v = w.row_values(a-1), w.row_values(b-1)
        sharp = all(peak(t) for t in (u[4], v[4], u[5], v[5]))
        separated = abs(Decimal(str(u[3]))-Decimal(str(v[3]))) >= Decimal('.2')
        print('audio', rec, a, b, int(sharp), int(separated), delta)
        yield sharp, separated, delta


def bound(x):
    y, h, c = x[:, 2], x[:, 3], x[:, 5]
    points = sorted(((u-v)/(w-v), abs(w-v)) for u, v, w in zip(y, h, c) if abs(w-v) > 1e-8)
    half = sum(weight for _, weight in points)/2
    alpha = 0.
    for pos, weight in points:
        half -= weight
        if half <= 1e-8:
            alpha = max(0., min(1., pos))
            break
    return abs(y-((1-alpha)*h+alpha*c)).mean()


def compare_last(panel, slots):
    """Post-review diagnosis. Keep record and date resampling separate."""
    records = sorted(slots)
    rec = np.repeat(records, [len(slots[k]) for k in records])
    date = np.array([k[2:5] for k in rec])
    x = np.vstack([slots[k] for k in records])
    err = abs(x[:, 2, None]-x[:, [3, 4, 7]])
    saving = err[:, [0, 2]]-err[:, 1, None]
    hit = x[:, 3] > x[:, 10]+1e-8
    print('floor', panel, hit.sum(), np.median(x[:, 2]), *saving.mean(0))
    for label, rows in [('bind', hit), ('free', ~hit)]:
        if rows.any():
            print(label, panel, rows.sum(), *err[rows].mean(0), *saving[rows].sum(0))
    for label, keys in [('record', rec), ('date', date)]:
        rng = np.random.default_rng(448)
        units = sorted(set(keys))
        blocks = np.array([[sum(keys == k), *saving[keys == k].sum(0)] for k in units])
        totals = blocks[rng.integers(len(units), size=(20000, len(units)))].sum(1)
        draws = totals[:, 1:]/totals[:, :1]
        print('resample', panel, label, len(units), *np.quantile(draws, [.025, .975], axis=0).T.ravel(),
              *np.mean(draws <= 0, axis=0))
        if label == 'date':
            for key, block in zip(units, blocks):
                print('contribution', panel, key, *block)


def main(root, log):
    published, may, oracles = {}, defaultdict(list), {}
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'oracle':
            oracles[p[1]] = float(p[3])
        if p[0] == 'case':
            key = p[3], int(p[4])
            assert key not in published
            published[key] = p
    data, blocked, groups, checked, sections = load(root, any(p[1] != 'dev' for p in published.values()))
    scores = defaultdict(lambda: defaultdict(list))
    split, minute = defaultdict(list), defaultdict(list)
    for rec, keys in groups.items():
        for key, a, flags, row in rebuild(data, blocked, rec, keys):
            r = published.pop(key)
            assert int(r[5]) == a[1] and list(map(int, r[6:8])) == flags
            assert np.allclose(row[:10], list(map(float, r[8:])), rtol=0, atol=1e-8)
            scores[r[1]][rec].append(row)
            if r[1] == 'dev':
                t = data[key][1][0]
                section = sections[t] if rec == 'sw061b00' else rec
                split[section].append(row)
                minute[section, t//(60*N)].append(row)
            if r[1] == 'May':
                may[rec].append((a[1], key[1], abs(row[2]-row[3])-abs(row[2]-row[4])))
    assert not published
    for panel, slots in sorted(scores.items()):
        x = np.vstack(list(slots.values()))
        err = abs(x[:, 2, None]-x[:, [3, 4, 7, 11, 12]])
        print('independent', panel, len(x), *err.mean(0))
        assert abs(bound(x)-oracles[panel]) < 1e-8
        if panel in ('dev', 'later', 'May'):
            compare_last(panel, slots)
        scramble(slots)
        slack = x[:, 2]-x[:, 1] >= 100-1e-8
        if slack.any():
            print('slack', panel, int(slack.sum()), *err[slack, :2].mean(0))
    for label, blocks in [('sections', split), ('minute', minute)]:
        print('blocks', label, len(blocks))
        scramble(blocks)
    if may:
        hits = [v for rec, pairs in may.items() for v in audio(checked, rec, pairs)]
        for label, rows in [('peaks', [v for v in hits if v[0]]),
                            ('both', [v for v in hits if v[0] and v[1]])]:
            print('wave', label, len(rows), sum(v[2] > 0 for v in rows),
                  np.mean([v[2] for v in rows]) if rows else None)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
