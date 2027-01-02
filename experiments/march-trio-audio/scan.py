"""Look for the complete 15-mark geometry anywhere in each S07 channel."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch

HERE = Path(__file__).resolve().parents[2]
TRIO = (363, 364, 365)
FLANKS = (342, 344, 349, 366, 367, 375)


def read_csv(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def calls(root):
    rel = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    pins = (HERE / 'experiments/inputs.sha256').read_text().splitlines()
    pin, = [line.split()[0] for line in pins if line.split()[-1] == rel]
    return dict(enumerate(read_csv(root / rel, pin), 2))


def offsets(row):
    gaps = [float(row[f'ICI{j}'] or 0) for j in range(1, 41)]
    gaps = [g for g in gaps if g > 0]
    if len(gaps) != int(row['nClicks']) - 1:
        raise ValueError('missing gap')
    return np.cumsum([0., *gaps])


def mapped(rows, folder):
    order = {}
    for i in range(2, 220):
        row = rows[i]
        assert row['Tag'] == 'sw061b'
        order.setdefault(row['REC'], len(order))
    lines = sorted(range(2, 220), key=lambda i: (order[rows[i]['REC']], int(rows[i]['Whale']), i))
    mapping = dict(zip([i for i in range(1204, 1423) if i != 1390], lines, strict=True))
    edges = {}
    for n, i in mapping.items():
        info = sf.info(folder / f'{n}.wav')
        assert info.samplerate == 120000 and info.channels == 2 and info.subtype == 'PCM_16'
        assert abs(info.frames - 120000*(1+float(rows[i]['Duration']))) <= 2
        left = float(rows[i]['TsTo']) - .5
        edges[n] = (left, left + info.duration)
    def pcm(n):
        with wave.open(str(folder / f'{n}.wav')) as w:
            assert w.getparams()[:3] == (2, 2, 120000)
            return w.readframes(w.getnframes())
    orphan = pcm(1390)
    pos = pcm(1366).index(orphan)
    assert pos % 4 == 0
    start = edges[1366][0] + pos/480000
    other = pcm(1389)
    tail = other[4*round((start-edges[1389][0])*120000):]
    assert tail and orphan.startswith(tail)
    print('mapped', len(edges), '1390 in 1366 at frame', pos//4, '1390 start', start,
          'overlap frames with 1389', len(tail)//4)
    end = max(b for a, b in edges.values())
    print('latest end', end, 'seconds before event', float(rows[363]['TsTo'])-end)
    return mapping


def detect(x, rate):
    sos = butter(4, [2000, 18000], fs=rate, btype='bandpass', output='sos')
    y = np.abs(sosfiltfilt(sos, x, axis=0))
    for ch in y.T:
        peaks, _ = find_peaks(ch, height=12*np.median(ch), distance=int(np.ceil(.002*rate)))
        yield peaks[ch[peaks] > 0] / rate


def distance(peaks, marks):
    j = np.searchsorted(peaks, marks)
    pad = np.r_[peaks, np.inf]
    return np.minimum(np.abs(pad[j]-marks), np.abs(pad[j-1]-marks))


def search(peaks, pattern, tol, duration, bounds=None, second=None):
    """Score only starts where a hit becomes possible, including the left limit."""
    lo, hi = bounds or (0., duration - pattern.max())
    if hi < lo:
        return None, None
    anchors = peaks if second is None else np.r_[peaks, second]
    left = (anchors[:, None] - pattern.ravel() - tol).ravel()
    t = np.unique(np.r_[lo, left[(left >= lo) & (left <= hi)]])
    hits = distance(peaks, t[:, None, None] + pattern) <= tol + 1e-12
    if second is not None:
        hits &= distance(second, t[:, None, None] + pattern) <= tol + 1e-12
    per = hits.sum(axis=2)
    totals = per.sum(axis=1)
    def best(scores):
        i = scores.argmax()
        return (int(totals[i]), -float(t[i]), tuple(map(int, per[i])))
    gated = np.where(per.min(axis=1) >= 4, totals, -1)
    return best(totals), best(gated) if gated.max() >= 0 else None


def plant(folder, rows, mapping, pattern):
    donors, snippets = [], []
    for n, i in mapping.items():
        if int(rows[i]['nClicks']) != 5:
            continue
        donors.append(n)
        x, fs = sf.read(folder / f'{n}.wav', always_2d=True)
        for t in offsets(rows[i])+.5:
            k = round(t*fs)
            a = x[k-120:k+600]
            assert a.shape == (720, 2) and np.max(np.abs(a)) > 0
            snippets.append(a / np.max(np.abs(a)))
        if len(donors) == 3:
            break
    used, found = 0, Counter()
    for n in range(1204, 1423):
        data, fs = sf.read(folder / f'{n}.wav', always_2d=True)
        scale = np.median(np.abs(data))
        if len(data)/fs < 1.7 or scale == 0:
            continue
        for strength in (0, 15, 50):
            x = data.copy()
            for t, a in zip(pattern.ravel(), snippets, strict=True):
                k = round((t+.1)*fs)
                x[k-120:k+600] += strength*scale*a
            found[strength] += any(search(pk, pattern, .001, len(x)/fs, (.099, .101))[1]
                                   is not None for pk in detect(x, fs))
        used += 1
        if used == 40:
            break
    print('donors', donors, 'backgrounds', used, 'recoveries', dict(found))


def scan(root):
    folder, rows = root / 'S07', calls(root)
    fetch.verify(folder)
    mapping = mapped(rows, folder)
    t0 = float(rows[363]['TsTo'])
    pat = np.array([float(rows[i]['TsTo'])-t0+offsets(rows[i]) for i in TRIO])
    assert np.diff(np.sort(pat.ravel())).min() > .006
    print('event', t0, t0 + pat.max())
    plant(folder, rows, mapping, pat)
    best, passing, formats = {}, set(), Counter()
    known, regular, eligible, chans = Counter(), Counter(), 0, 0
    for n in range(1, 1502):
        data, rate = sf.read(folder / f'{n}.wav', always_2d=True)
        formats[rate, data.shape[1]] += 1
        duration = len(data)/rate
        eligible += duration >= pat.max()
        if duration < pat.max() and n not in mapping:
            continue
        peaks = list(detect(data, rate))
        if n in mapping:
            marks = .5 + offsets(rows[mapping[n]])
            for shift in (0., .03):
                hits = max(np.count_nonzero((distance(pk, marks+shift) <= .001+1e-12)
                                            & (marks+shift < duration)) for pk in peaks)
                known[shift] += int(hits*5 >= 4*len(marks))
                if mapping[n] not in (110, 156, 182):
                    regular[shift] += int(hits*5 >= 4*len(marks))
        if duration < pat.max():
            continue
        chans += len(peaks)
        for ch, pk in enumerate(peaks):
            for direction, pattern in [('forward', pat), ('reverse', pat.max()-pat)]:
                for ms in (1, 3):
                    high, gate = search(pk, pattern, ms/1000, duration)
                    for kind, score in [('any', high), ('four each', gate)]:
                        if score is None:
                            continue
                        k = direction, ms, kind
                        if gate is not None:
                            passing.add((direction, ms, n))
                        item = (score[0], score[1], -n, -ch, score[2])
                        best[k] = max(item, best.get(k, item))
        if len(peaks) == 2:
            for direction, pattern in [('forward', pat), ('reverse', pat.max()-pat)]:
                if (direction, 3, n) in passing:
                    _, joint = search(peaks[0], pattern, .003, duration, second=peaks[1])
                    if joint:
                        i = mapping.get(n)
                        left = float(rows[i]['TsTo']) - .5 if i else None
                        print('joint', direction, n, joint, 'line', i, 'left', left)
    print('formats', formats, 'long enough', eligible, 'channels', chans)
    print('mapped recall', dict(known), 'of', len(mapping), 'without gapped indices', dict(regular), 'of 215')
    for (direction, ms, kind), (total, neg, n, ch, per) in sorted(best.items()):
        print(direction, ms, kind, total, per, 'clip', -n, 'channel', 1-ch, 'start', -neg)
    for direction in ('forward', 'reverse'):
        for ms in (1, 3):
            print('four each', direction, ms, sorted(n for d, m, n in passing if (d, m) == (direction, ms)))


if __name__ == '__main__':
    scan(Path(sys.argv[1]))
