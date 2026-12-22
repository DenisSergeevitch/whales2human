"""T-789. Competing crop centres for clips with single-channel March timing fits."""
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient import wham
from quietjoin_transfer import SHA, SEC

PIN = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
DISPUTED = {493: 7107, 494: 7263}
KNOWN = {1258: 4985, 1260: 4987}
MARCH = '2015-03-31'


def read(path, checksum):
    assert sha256(path.read_bytes()).hexdigest() == checksum
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def ticks(row, column):
    return round(Decimal(row[column])*SEC)


def catalogue(table, retag):
    data = read(table, PIN)
    tags = read(retag, SHA)
    stats = Counter()
    calls = {}
    for row in data:
        n = int(row['nClicks'])
        if not 5 <= n <= 10:
            stats['length'] += 1
            continue
        g = [ticks(row, 'ICI'+str(i)) for i in range(1, n)]
        duration = ticks(row, 'Duration')
        if min(g) <= 0 or abs(sum(g)-duration) > SEC//500:
            stats['gap or duration'] += 1
            continue
        day = datetime.strptime(row['Date'].replace('/', '-'), '%d-%m-%Y').date().isoformat()
        number = int(row['codaNUM2018'])
        assert number not in calls
        calls[number] = day, duration, g
        stats['earlier' if day < '2013' else 'later'] += 1
    print("table", len(data), dict(stats), "March", sum(t[0]==MARCH for t in calls.values()))
    for num, line in ((7107, 2180), (7263, 2330)):
        t = tags[line-2]
        assert int(t['codaNUM2018']) == num and calls[num][0] == MARCH
        assert [ticks(t, 'ICI'+str(i)) for i in range(1, int(t['nClicks']))] == calls[num][2]
    return calls


def powers(x, rate):
    e = wham.energy(x, rate, False)
    width = round(.0002*rate)
    sos = butter(4, [4000/rate, min(.86, 60000/rate)], btype='bandpass', output='sos')
    y = sosfiltfilt(sos, x, axis=0)**2
    pad = [(width//2, (width-1)//2), (0, 0)]
    z = np.column_stack([np.convolve(v, np.ones(width)/width, mode='valid')
                         for v in np.pad(y, pad, mode='symmetric').T])
    np.testing.assert_allclose(e, z, rtol=1e-8, atol=1e-10*max(1, e.max()))
    return np.c_[e.sum(axis=1), e], np.c_[z.sum(axis=1), z]


def test(file, rate, data, matches, candidates, calls):
    power, alt = powers(data, rate)
    median, second = np.median(power, axis=0), np.median(alt, axis=0)
    radius = round(.002*rate)

    def fits(g, ch=0):
        span = round((.5+sum(g)/SEC)*rate)
        if span+radius >= len(power) or median[ch] <= 0:
            return False
        result = wham.fits(power[:, ch], rate, g, median[ch])
        positions = np.rint((.5+np.cumsum([0]+g)/SEC)*rate).astype(int)
        windows = [alt[c-radius:c+radius+1, ch] for c in positions]
        check = min(max(z) for z in windows) >= 100*second[ch]
        check &= np.ptp([z.argmax() for z in windows])*1000 <= rate
        assert result == check
        return bool(result)

    for n in candidates:
        day, length, g = calls[n]
        observed = fits(g)
        special = n == {**DISPUTED, **KNOWN}.get(file)
        if not observed and not special:
            continue
        channels = [int(fits(g, ch)) for ch in range(1, power.shape[1])]
        wrong = [g[::-1]]+[g[i:]+g[:i] for i in range(1, len(g))]
        decoys = sum(fits(other) for other in wrong)
        if file in DISPUTED or special:
            print("check", file, n, day, length/SEC, len(data)/rate,
                  round((len(data)/rate-1-length/SEC)*1000, 6), int(observed), channels, decoys)
        if special and file in KNOWN:
            assert observed and all(channels) and not decoys
        if observed:
            matches[file, n] = (rate, day, sum(channels), decoys)


def main(table, retag, wav):
    calls = catalogue(table, retag)
    wham.check(wav)
    ids = np.array(list(calls))
    spans = np.array([[v, sum(g)] for _, v, g in calls.values()])
    edges = {(source, width): set() for source in ('reported', 'sum') for width in (0, 500)}
    matches = {}
    for file in range(1, 1502):
        rate, data = wham.pcm(wav, file)
        candidates = set()
        distance = np.abs((SEC+spans)*rate-len(data)*SEC)
        independent = np.abs((1+spans/SEC)*rate-len(data))
        for (source, width), pairs in edges.items():
            j = int(source=='sum')
            ix = distance[:, j] <= 2*SEC + width*rate*(SEC//10**6)
            assert np.array_equal(ix, independent[:, j] <= 2+width*rate/1e6+1e-8)
            hits = set(ids[ix].tolist())
            pairs.update((file, k) for k in hits)
            candidates |= hits
        if file in DISPUTED or file in KNOWN:
            candidates.add(DISPUTED.get(file, KNOWN.get(file)))
        if candidates:
            test(file, rate, data, matches, candidates, calls)
    for label, pairs in edges.items():
        fits = pairs & matches.keys()
        clean = {p for p in fits if matches[p][-1] == 0}
        f = Counter(i for i, _ in clean)
        c = Counter(n for _, n in clean)
        unique = sorted((i, n) for i, n in clean if f[i] == c[n] == 1)
        print("summary", label, "edges, pooled, clean, unique", len(pairs), len(fits), len(clean), len(unique))
        print("rates", Counter(matches[p][0] for p in unique))
        print("dates", sorted(Counter(matches[p][1] for p in unique).items()))
        print("March", sum(calls[k][0]==MARCH for _, k in pairs),
              [p for p in sorted(fits) if matches[p][1]==MARCH],
              [p for p in unique if matches[p][1]==MARCH])
        for i in DISPUTED:
            print("disputed", i, "eligible", sorted(k for j,k in pairs if j==i),
                  "unique", [p for p in unique if p[0]==i])
        if label == ('reported', 0):
            assert set(KNOWN.items()) <= set(unique)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
