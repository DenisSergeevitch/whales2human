"""Reconstruct the nine paired cuts from audio and audit all array link maps."""
from ast import literal_eval
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import signal
import soundfile as sf


def waveform(path):
    x, rate = sf.read(path)
    assert rate == 40960
    num, den = signal.butter(4, 2000/20480, 'highpass')
    v = signal.lfilter(num, den, x)
    power = signal.lfilter(np.ones(20), [1], v*v)
    p = []
    for lo in range(2048, len(x), 2048):
        floor = 25*np.median(power[lo-2048:lo])
        for t in lo+np.flatnonzero(power[lo:lo+2048] > floor):
            if t+327 < len(v) and power[t] == max(power[t-327:t+328]):
                p.append(int(t))
    return v, p


def similarity(v, i, w, j):
    a = v[i-40:i+24]
    b = w[j-64:j+48]
    denom = np.sqrt((a@a)*np.convolve(b*b, np.ones(64), 'valid'))
    return max(abs(np.correlate(b, a))/np.maximum(denom, 1e-30))


def reconstruct(x, y, move):
    v, p = x
    w, q = y
    used = set()
    for i in p:
        if i+1638 >= len(v):
            continue
        scores = sorted((similarity(v, i, w, j), j) for j in q
                        if abs(j+move-i) <= 1024 and 0 <= j+move < len(w))
        if scores:
            best, j = scores[-1]
            if j not in used and best >= .55 and (len(scores) == 1 or best-scores[-2][0] >= .05):
                yield i, j+move
                used.add(j)


def echo(a, b, pairs, audio):
    def marks(t):
        return t, pairs[t]
    fixed = all(abs((marks(a[1])[i]-marks(a[0])[i])-(marks(b[1])[i]-marks(b[0])[i]))
                <= 81 for i in range(2))
    peak = max(min(similarity(v, marks(r)[i], v, marks(s)[i]) for i, (v, _) in enumerate(audio))
               for r, s in product(a, b))
    return fixed, peak


def audit(fs, mapping, extra, move, name, audio, totals):
    lag = {t: u-t for t, u in mapping.items()}
    keys = sorted(lag)
    prior = {}
    counts = Counter(links=len(keys))

    def support(group):
        for sensor in extra:
            if not set(group) <= sensor.keys():
                return False
            diff = [sensor[t]-t for t in group]
            if max(diff)-min(diff) > fs*.002:
                return False
        return True

    for k in keys:
        similar = [t for t in keys if abs(t-k)*100 <= 45*fs and abs(lag[t]-lag[k])*1000 <= fs]
        pos = similar.index(k)
        if not pos or (k-similar[pos-1])*100 < 8*fs:
            continue
        j = similar[pos-1]
        prior[k] = j
        counts['history'] += 1
        choices = []
        for u in keys:
            if u not in prior or (u-j)*50 < fs or (k-u)*50 < fs:
                continue
            if (mapping[u]-mapping[j])*50 < fs or (mapping[k]-mapping[u])*50 < fs:
                continue
            a = prior[u], u
            if min(abs(lag[t]-lag[r]) for r, t in product(a, (j, k)))*200 >= fs:
                choices.append(a)
        if len(choices) > 1:
            counts['ambiguous'] += 1
            continue
        kind = 'cue' if choices else 'alone'
        counts[kind] += 1
        if pos+1 == len(similar):
            counts[kind+'_unknown'] += 1
            if choices and not move:
                totals['possible'] += (k-j)*100/fs
            continue
        t = similar[pos+1]
        if (min(mapping[t], t)-k)*25 <= fs:
            counts[kind+'_early'] += 1
            continue
        a = choices[0] if choices else ()
        b = j, k, t
        ok = support(b) and (not a or support(a))
        old = abs(t-2*k+j)*1000/fs
        new = abs(10*(t-k)-11*(k-j))*100/fs
        if a and not move:
            tight = max(abs(lag[k]-lag[t]), abs(lag[j]-lag[k]),
                        abs(lag[a[0]]-lag[a[1]]))*2000 <= fs
            totals.update({'scored': 1, 'A': int(support(a)), 'B': int(support(b)),
                           'joint': int(ok), 'tight': int(tight), 'tight_win': int(tight and old>new)})
            totals['gain'] += old-new
            if audio:
                fixed, copy = echo(a, b, mapping, audio)
                print('echo', name, k, int(fixed), f'{copy:.5f}', 'tight', int(tight))
        yield kind, int(ok), *(a or (-1, -1)), *b, old, new
    return counts


def verify(root, panel):
    fs = 40000 if panel == 'array' else 40960
    rows = (root/(panel+'.log')).read_text().splitlines()
    cases, totals, flows = defaultdict(list), defaultdict(Counter), defaultdict(Counter)
    count = 0
    for line in rows:
        f = line.split()
        if f[0] == 'input':
            name, date = f[1:3]
            extra = []
            audio = None
            if panel != 'array':
                partner = name[:-1]+chr(ord(name[-1])+1) if name[-1] != '9' else name[:-1]+'A'
                audio = [waveform(root/(n+'.flac')) for n in (name, partner)]
        elif f[0] in ('map', 'extra'):
            table = dict(tuple(map(int, item.split(':'))) for item in f[3:])
            assert len(set(table.values())) == len(table)
            if f[0] == 'extra':
                extra.append(table)
                continue
            move = int(f[2])
            if audio:
                assert table == dict(reconstruct(*audio, round(fs*move/1000)))
            if panel == 'array':
                assert len(extra) == 2
            check = audit(fs, table, extra, move, name, audio, totals[date])
        elif f[0] == 'target':
            got = next(check)
            assert got[:7] == (f[3], *map(int, f[4:10]))
            assert max(abs(u-float(v)) for u, v in zip(got[7:], f[-2:])) < 1e-6
            count += 1
            cases[date, move, got[0], 'raw'].append(got[7:])
            if got[1] and extra:
                cases[date, move, got[0], 'confirmed'].append(got[7:])
        elif f[0] == 'flow':
            try:
                next(check)
                raise AssertionError('missing target')
            except StopIteration as done:
                assert done.value == literal_eval(line.split(' ', 3)[-1])
                flows[date, move].update(done.value)
        elif f[0] == 'date':
            data = cases.pop((f[1], int(f[2]), f[3], f[4]))
            assert len(data) == int(f[5]) and sum(i > j for i, j in data) == int(f[6])
            assert max(abs(np.mean(data, axis=0)-np.array(f[7:9], float))) < 1e-6
    assert not cases
    for (date, move), flow in flows.items():
        if not move:
            print('audit', date, dict(flow), dict(totals[date]))
    print('checked', panel, count)


for part in ('short', 'long', 'array'):
    verify(Path(sys.argv[1]), part)
