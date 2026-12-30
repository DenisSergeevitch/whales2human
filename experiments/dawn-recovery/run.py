"""Replay equal-strength trains through the T-2802 detector. See plan.md."""
import csv
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ranges import ROOT, fetch

FS = 197368
OFFSETS = (-2.1, -1.5, -.6, -.45, -.3, -.15, .75, 1.35)
TIMES = (-1.5, -.3, .75)
STATIONS = ('s3', 's6', 's9')
LEVELS = (-3, 0, 3, 9)
CENTERS = np.rint((.25 + np.arange(24)/6)*FS).astype(int)
LOW, HIGH = (butter(4, band, 'band', fs=FS, output='sos')
             for band in ((3000, 15000), (25000, 80000)))


def tables():
    by_station = {}
    common = None
    for line in (ROOT / 'inputs.sha256').read_text().splitlines():
        sha, name = line.split()
        station = Path(name).stem.split('_')[1]
        path = ROOT.parent / 'twilight' / 'pieces' / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f'changed table {name}')
        days = by_station[station] = {}
        with path.open() as f:
            for row in csv.DictReader(f):
                parts = days.setdefault(row['date'], {})
                o = float(row['offset_h'])
                if o in parts:
                    raise ValueError('duplicate offset')
                parts[o] = row
        full = {k for k, v in days.items() if set(v) == set(OFFSETS)}
        print(station, 'represented', len(days), 'complete', len(full))
        common = full if common is None else common & full
    if len(common) != 98:
        raise ValueError('unexpected coverage')
    levels = {}
    print('isolated gate: passes/98, rounding flags in offset order', OFFSETS)
    for station, days in by_station.items():
        noise = np.array([[float(days[d][o]['noise']) for o in OFFSETS] for d in sorted(common)])
        n = levels[station] = np.median(noise)
        print(station, f'{n:.3f}', (noise <= n).sum(0),
              (abs(noise - n) <= .010000001).sum(0))
    return by_station, levels, [sorted(common)[(2*i+1)*98//16] for i in range(8)]


def decode(data):
    if data[:4] != b'fLaC' or int.from_bytes(data[18:21], 'big') >> 4 != FS:
        raise ValueError('unexpected FLAC')
    stream = data[:4] + bytes([128]) + data[5:42] + data[65536:]
    audio = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'flac', '-i', '-',
                            '-f', 'f32le', '-ac', '1', '-'],
                           input=stream, capture_output=True, check=True)
    return np.frombuffer(audio.stdout, '<f4')[FS//5:].astype(float)


def power(x, filt):
    y = sosfilt(filt, x)
    return (y[:len(y)//98*98].reshape(-1, 98)**2).mean(axis=1)


def smooth(y):
    return np.convolve(y, np.ones(3)/3, mode='same')


def detect(x):
    a, b = power(x, LOW), power(x, HIGH)
    ma, mb = np.median(a), np.median(b)
    peaks, _ = find_peaks(smooth(a), height=20*ma, distance=120)
    accepted = []
    for k in peaks:
        w = slice(max(k-3, 0), k+4)
        if a[w].max()/ma > b[w].max()/mb:
            accepted.append(98*k+49)
    matches = (abs(np.array(accepted)[:, None] - CENTERS) <= .002*FS).any(axis=0)
    return matches, (len(x)/FS, len(accepted), *[10*np.log10(v+1e-20) for v in (ma, mb)])


def pulse(n):
    t = np.arange(-196, 197)/FS
    wave = np.cos(2*np.pi*10000*t)*np.exp(-.5*(t/.0001)**2)
    ref = np.zeros(200*98)
    m = 100*98+49
    ref[m-196:m+197] = wave
    return wave*np.sqrt(20*10**(n/10)/smooth(power(ref, LOW)).max())


def score(x, row, n):
    if len(x) < 4.5*FS or not np.isfinite(x).all() or abs(x).max() >= 1:
        raise ValueError('coverage or clipping')
    sham, raw = detect(x)
    for k, v in zip(('sec', 'sperm', 'noise', 'noise_high'), raw):
        if float(row[k]) != round(float(v), 2):
            raise ValueError(f'{k}: expected {row[k]}, decoded {v}')
    template = pulse(n)
    out = []
    for level in LEVELS:
        y = x.copy()
        for c in CENTERS:
            y[c-196:c+197] += template*10**(level/20)
        if abs(y).max() >= 1:
            raise ValueError('clipping after addition')
        hits = detect(y)[0] & ~sham
        out.append((hits.sum(), int(hits.sum() >= 17),
                    int(min(hits.reshape(8, 3).sum(0)) >= 6), sham.sum()))
    return out


def report(results, days):
    valid = [d for d in days if all((d, s, t) in results for s in STATIONS for t in TIMES)]
    print('verified pieces', len(results), 'complete dates', len(valid))
    if not valid:
        return
    a = np.array([[[results[d, s, t] for t in TIMES] for s in STATIONS] for d in valid])
    print('by station and dB: pulse hits / crowded / all three / sham by time', TIMES)
    for s, station in enumerate(STATIONS):
        for l, level in enumerate(LEVELS):
            print(station, level, *('/'.join(map(str, v)) for v in a[:, s, :, l].sum(0)))
    control = a[:, :, :, 3, 0].mean()/24
    print(f'+9 recovery {control:.4f}', 'FLAG' if control < .9 else 'OK')
    print('primary crowded totals by time', a[:, :, :, :3, 1].sum(axis=(0, 1, 3)))
    if len(valid) < 6:
        print('feasibility only')
        return
    rng = np.random.default_rng(2802)
    draws = rng.integers(len(valid), size=(20000, len(valid)))
    for index, name in [(1, 'crowded'), (2, 'all three'), (0, 'pulses')]:
        v = a[:, :, :, :3, index].mean(axis=-1)/(24 if index == 0 else 1)
        diff = v[:, :, 1, None] - v[:, :, (0, 2)]
        print(name, 'dawn minus earlier, later')
        by_day = diff.mean(axis=1)
        print('mean', by_day.mean(axis=0))
        print('95%', np.percentile(by_day[draws].mean(axis=1), [2.5, 97.5], axis=0))
        if index == 1:
            for axis, labels in enumerate((valid, STATIONS)):
                for i, label in enumerate(labels):
                    print('omit', label, np.delete(diff, i, axis=axis).mean(axis=(0, 1)))


def main(cache):
    if cache.is_relative_to(ROOT.parents[1]):
        raise ValueError('use a cache outside the checkout')
    cache.mkdir(parents=True, exist_ok=True)
    tables_by_station, levels, days = tables()
    with (ROOT / 'ranges.csv').open() as f:
        rows = list(csv.DictReader(f))
    keys = [(r['date'], r['station'], float(r['offset'])) for r in rows]
    if sorted(keys) != sorted((d, s, o) for d in days for s in STATIONS for o in TIMES):
        raise ValueError('unexpected sample')
    results = {}
    print('date station offset sham then hits/crowded/all-three at', LEVELS)
    for (d, s, o), row in zip(keys, rows):
        try:
            x = decode(fetch(row, cache)[0])
            values = score(x, tables_by_station[s][d][o], levels[s])
        except (ValueError, OSError, subprocess.CalledProcessError) as e:
            print(d, s, o, 'EXCLUDED', e)
            continue
        results[d, s, o] = values
        print(d, s, o, values[0][-1], *('/'.join(map(str, v[:3])) for v in values))
    report(results, days)
    if len(results) != len(rows):
        raise SystemExit('incomplete replay')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
