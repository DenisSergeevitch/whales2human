"""Recount isolated S04 trains before any addition of background noise."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy import signal

HERE = Path(__file__).resolve().parent
DISPUTED = {'sw140b_Coda_27', 'sw143a_Coda_8'}
FS = 32000
SOS = signal.butter(4, [2800, 5700], btype='bandpass', fs=FS, output='sos')


def verify(folder):
    files = defaultdict(set)
    for manifest in ('inputs.sha256', 'may-audio.sha256'):
        for line in (HERE / manifest).read_text().splitlines():
            if 'S04/' not in line:
                continue
            digest, name = line.split()
            path = folder / Path(name).name
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f'Wrong release for {path.name}')
            files[path.stem].add(path.suffix)
    assert len(files) == 27 and all(v == {'.flac', '.xls'} for v in files.values())
    return sorted(files)


def windows(folder):
    excluded = Counter()
    possible, isolated = [], {}
    for name in verify(folder):
        sheet = xlrd.open_workbook(str(folder / (name+'.xls'))).sheet_by_index(0)
        rows = [sheet.row_values(i) for i in range(1, sheet.nrows)]
        times = [[float(v) for v in row[4:] if v != ''] for row in rows]
        audio = folder / (name+'.flac')
        frames = sf.info(audio).frames
        for i, t in enumerate(times):
            assert len(t) == rows[i][0] and np.all(np.diff(t) > 0)
            if name in DISPUTED:
                excluded['disputed'] += 1
            elif rows[i][1] != 1:
                excluded['other role'] += 1
            elif len(t) < 3:
                excluded['short'] += 1
            else:
                key = name, i
                possible.append((key, np.diff(t)))
                start, end = round((t[0]-.1)*60000), round((t[-1]+.1)*60000)
                if start < 0 or end > frames:
                    excluded['edge'] += 1
                elif any(j != i and u[0] <= t[-1]+.1 and u[-1] >= t[0]-.1
                         for j, u in enumerate(times)):
                    excluded['overlap'] += 1
                else:
                    isolated[key] = audio, start, end, t
    for (a, x), (b, y) in combinations(possible, 2):
        if (a[0][:5] == b[0][:5] and a[0][:6] != b[0][:6] and len(x) == len(y)
                and np.max(abs(x-y)) < .002):
            for key in (a, b):
                if isolated.pop(key, None):
                    excluded['duplicate'] += 1
    print('Exclusions', dict(excluded))
    assert excluded.total() + len(isolated) == 758
    return isolated.values()


def detect(x):
    filtered = signal.sosfiltfilt(SOS, x)
    rms = np.sqrt(np.convolve(filtered**2, np.ones(32)/32, mode='same'))
    peaks, _ = signal.find_peaks(rms, height=np.median(rms)*10**(6/20), distance=480)
    return peaks[(peaks >= 320) & (peaks < len(x)-320)]


def matches(marks, peaks):
    # Earliest available peak in the inclusive 3 ms interval, used once.
    j = hits = 0
    for mark in marks:
        while j < len(peaks) and peaks[j] < mark-96:
            j += 1
        if j < len(peaks) and peaks[j] <= mark+96:
            hits += 1
            j += 1
    return hits


def main(folder):
    assert not len(detect(np.zeros(FS)))
    assert matches([100, 200], [196]) == 1 and matches([100], [197]) == 0
    groups = defaultdict(list)
    for audio, start, end, t in windows(folder):
        raw, rate = sf.read(audio, start=start, stop=end)
        assert rate == 60000 and raw.ndim == 1
        peaks = detect(signal.resample_poly(raw, 8, 15))
        marks = np.rint((np.array(t)-start/rate)*FS).astype(int)
        hits = matches(marks, peaks)
        values = len(t), hits, len(peaks)-hits
        groups['all'].append(values)
        groups[audio.stem[2:5]].append(values)
        if np.all((raw > -1) & (raw < 32767/32768)):
            groups['below-full-scale'].append(values)
    print('Group windows marks hits extras all-matched exact min/median/max-extras')
    for group, rows in groups.items():
        extras = [e for n, h, e in rows]
        print(group, len(rows), *map(sum, zip(*rows)), sum(n == h for n, h, e in rows),
              sum(n == h and e == 0 for n, h, e in rows),
              min(extras), median(extras), max(extras))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
