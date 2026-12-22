"""Verify the selection, stereo lags, Pm times and possible earlier arrivals."""
from bisect import bisect_left
from collections import defaultdict
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d
import soundfile as sf

from .drift_stereo import energy, R, WAIT
from .late_clicks import catalog, day, stereo

TABLE = '4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386'
USED = {'DASBR4_20160909_054400.flac', '1677758505.160904200434.flac',
        '1677758505.160905105434.flac', '1678532634.160923203441.flac'}


# Omit #279's 15 files at CCES drifts 4 and 17.
CC_USED = {'SM3-3_0_1_2018'+s+'00.flac' for s in (
    '0801_0036', '0802_0416', '0809_2236', '0810_0232', '0812_1704',
    '0813_2008', '0816_0428', '0818_0156', '1107_1720', '1109_0728',
    '1110_0700', '1113_0000', '1114_0424', '1116_0508', '1120_0116')}


def start(n):
    if n.startswith('SM3'):
        t = datetime.strptime(n[-20:-5], '%Y%m%d_%H%M%S')
        assert int(t.strftime('%Y%m%d')) == day(n)
        return (t-datetime(2016, 9, 1)).total_seconds()
    if n.startswith('DASBR'):
        t = datetime.strptime(n[7:22], '%Y%m%d_%H%M%S')
    else:
        t = datetime.strptime(n.split('.')[1], '%y%m%d%H%M%S')
    assert t.day == day(n) and t.month == 9
    return (t-datetime(2016, 9, 1)).total_seconds()


def selection(times, cc):
    endpoint = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
    files = set()
    survey = 'cces' if cc else 'pascal'
    for d in ((4, 17) if cc else (18, 21, 22)):
        params = dict(prefix=f'swfsc/audio/{survey}/swfsc-{survey}_{d}/', maxResults=1000,
                      fields='items(name),nextPageToken')
        while True:
            with urllib.request.urlopen(endpoint+urllib.parse.urlencode(params), timeout=90) as fp:
                data = json.load(fp)
            for obj in data['items']:
                n = Path(obj['name']).name
                if n.endswith('.flac') and n not in USED | CC_USED:
                    t = start(n)
                    if bisect_left(times[d], t+60)-bisect_left(times[d], t) >= (50 if cc else 25):
                        files.add((d, n))
            if 'nextPageToken' not in data:
                break
            params['pageToken'] = data['nextPageToken']
    assert files == {(d, n) for split in ((2,) if cc else (0, 1)) for d, n, *_ in catalog(split)}
    print('selected', len(files))


def marks(folder):
    table = folder/'AllDetections_wGPS.csv'
    assert hashlib.sha256(table.read_bytes()).hexdigest() == TABLE
    times = defaultdict(list)
    with table.open() as f:
        for r in csv.DictReader(f):
            if r['species'] == 'Pm' and r['DriftName'] in ('PASCAL_018', 'PASCAL_021', 'PASCAL_022', 'CCES_004', 'CCES_017'):
                sec = (datetime.fromisoformat(r['UTC'])-datetime(2016, 9, 1)).total_seconds()
                times[int(r['DriftName'][-2:])].append(sec)
    return {d: sorted(ts) for d, ts in times.items()}


def arrivals(x):
    p, bp = energy(x)
    ix = np.flatnonzero(p == maximum_filter1d(p, 385))
    ix = ix[(ix > R//4+800) & (ix < len(x)-800)]
    return ix[p[ix] >= 18*bp[ix//(R//4)]]


def near(times, pool):
    return np.searchsorted(pool, times-288000) < np.searchsorted(pool, times+288000, side='right')


def align(n, raw, peaks):
    t = start(n)
    pool = np.array([round((s-t)*96000000) for s in raw if t <= s < t+120])
    train = pool[(pool >= 96e6) & (pool < 59*96e6)]
    test = pool[(pool >= 61*96e6) & (pool < 117*96e6)]
    shifts = np.arange(-1000, 1001)*48000
    hits = near(train[:, None]+shifts, peaks*1000).sum(0)
    fit = min(shifts[hits == hits.max()], key=lambda v: (abs(v), v))
    controls = np.array([0, fit, fit-48000000, fit-24000000, fit+24000000, fit+48000000])
    print("clock", n, fit/96000, len(train), max(hits), len(test),
          *near(test[:, None]+controls, peaks*1000).sum(0), flush=True)
    return pool+fit


def native(f, t):
    fs = f.samplerate
    mid = fs//50
    f.seek(round(t*fs/R)-mid)
    filt = signal.butter(4, [6000, 24000], fs=fs, btype="bandpass", output="sos")
    x, y = signal.sosfiltfilt(filt, f.read(2*mid), axis=0).T
    h, k = fs//2000, round(fs*.0069)
    ref = x[mid-h:mid+h]
    search = y[mid-h-k:mid+h+k]
    norm = np.sqrt(np.correlate(search**2, np.ones(2*h)))
    return (np.argmax(abs(np.correlate(search, ref))/np.maximum(norm, 1e-14))-k)*R/fs


def rivals(x, y, powers, peaks, lag, times):
    a, b, z = times[:4], times[4:8], times[8]
    cut = b[-1]+round(.8*np.median(np.diff(b)))+WAIT
    lo = int(np.ceil(lag[b[-1]]-16))
    hi = int(np.floor(lag[b[-1]]+16))
    p, base = powers
    for t in peaks[bisect_left(peaks, cut+1):bisect_left(peaks, z)]:
        ref, search = x[t-48:t+48], y[t-48+lo:t+48+hi]
        norm = np.sqrt((ref@ref)*np.correlate(search**2, np.ones(96)))
        scores = abs(np.correlate(search, ref))/np.maximum(norm, 1e-12)
        for k in np.flatnonzero(scores >= .60):
            q = t+lo+k
            if p[q-19:q+20].max() >= 5*base[q//24000]:
                yield t
                break


def audit(folder, cache, source):
    times, trials, names = marks(folder), defaultdict(list), []
    for line in source.read_text().splitlines():
        p = line.split()
        if p[0] == 'audio':
            names.append(p[1])
        if p[:2] == ['trial', '1'] and p[3] == 'scored':
            trials[p[2]].append((int(p[4]), list(map(int, p[5:14])), np.array(p[14:], float)))
    splits = (2,) if names[0].startswith('SM3') else (0, 1)
    sites = {n: d for split in splits for d, n, *_ in catalog(split)}
    for n in names:
        raw, fs = sf.read(folder/n)
        x, y = stereo(raw, fs)
        del raw
        peaks = arrivals(x)
        pool = align(n, times[sites[n]], peaks)
        if not trials[n]:
            continue
        ly = energy(y)
        lag, corr = {}, {}
        with (cache/(n+'.txt')).open() as f:
            next(f)
            for line in f:
                i, l, c, _ = line.split()
                lag[int(i)], corr[int(i)] = float(l), float(c)
        with sf.SoundFile(folder/n) as f:
            confirmed = {i: abs(native(f, i)-lag[i]) <= 2.4
                         for i in sorted({i for _, times9, _ in trials[n] for i in times9})}
        print("lag", n, len(confirmed), sum(confirmed.values()))
        for w, ts, loss in trials[n]:
            ok = near(np.array(ts)*1000, pool)
            verify = all(confirmed[i] for i in ts)
            strong = all(lag[i]*lag[ts[0]] > 0 and corr[i]*corr[ts[0]] > 0 and abs(corr[i]) >= .85
                         for i in ts)
            g = loss[3]-loss[4]
            steep = all(lag[i] <= -R*9.1*np.sin(np.deg2rad(20))/1500 for i in ts)
            gains = [g]
            if w:
                h = np.median(np.diff(ts[4:8]))
                center = ts[7]+(h+ts[7]-ts[6])/2+(ts[2]-2*ts[1]+ts[0])/8
                for r in rivals(x, y, ly, peaks, lag, ts):
                    gains.append((abs(r-center)-abs(r-center-WAIT))/96)
                    print("rival", n, ts[7], r, ts[8], round(gains[-1], 6))
            print("audit", n, ts[7], w, int(verify), int(strong), int(ok[3]), int(ok[8]),
                  int(ok.all()), len(gains)-1, g, min(gains), max(gains), *loss[1:5], int(steep))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    if '--select' in sys.argv:
        selection(marks(root), '--cces' in sys.argv)
    else:
        audit(root, Path(sys.argv[2]), Path(sys.argv[3]))
