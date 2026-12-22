"""T-912. Arrival timing and onset of a new bank on the same recorder."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat, wavfile
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from entry_motion import EXTRA, S, TAGS, calls, ns, verified

DATES = ('106a', '114b', '061b', '085a', '103a')


def audio(root, series):
    hashes = {p: h for h, p in map(str.split, (HERE/'lead-runs/clips.sha256').read_text().splitlines())}
    seqs = {line: seq for _, line, _, _, seq in series}
    with (HERE/'recipient/wham.csv').open() as f:
        for r in csv.DictReader(f):
            if not 1414 <= int(r['clip']) <= 1418:
                continue
            name = 'S07/'+r['file']
            assert hashlib.sha256((root/name).read_bytes()).hexdigest() == hashes[name]
            fs, raw = wavfile.read(root/name)
            assert fs == 120000 and raw.shape[1] == 2
            filt = butter(4, (2000, 18000), fs=fs, btype='bandpass', output='sos')
            x = abs(sosfiltfilt(filt, raw.astype(float), axis=0))
            line = int(r['timing_anchor'])
            centers = np.rint((np.array(seqs[line][:3])/S-float(r['start_s']))*fs).astype(int)
            def weakest(shift):
                return x[centers[:, None]+shift+np.arange(-60, 61)].max(axis=1).min(axis=0)
            peaks = x[centers[:, None]+np.arange(-60,61)].argmax(axis=1)-60
            print('peak offsets in samples', line, peaks.tolist())
            control = [weakest(i*600) for i in range(-10, 11) if i]
            print('audio', line, 'shifts matching or beating', (control >= weakest(0)).sum(axis=0))


def labels(root):
    flags = defaultdict(list)
    with verified(root, EXTRA).open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['Tag'][2:] in DATES and int(float(r['nClicks'])) >= 3:
                key = (r['Tag'][2:], ns(r['TsTo']), ns(r['ICI1']), ns(r['ICI2']))
                flags[key].append(float(r['Focal']) == 0 and float(r['Whale']) != 1)
    return flags


def select(tag, series, flags):
    counts = Counter()
    last = -6*S
    for t, line, _, focal, seq in sorted(series):
        if focal:
            counts['wearer'] += 1
            continue
        if len(seq)<3 or seq[2]-t > 1.5*S:
            counts['prefix'] += 1
            continue
        g, h = np.diff(seq[:3])
        if flags[tag,t,g,h] != [True]:
            counts['labels'] += 1
            continue
        other = [s for u, i, _, _, s in series if i != line and u <= seq[2]]
        clash = any(abs(x-y)<=2_000_000 for s in other for x in s
                    if t-2_000_000 <= x <= seq[2] for y in seq[:3])
        copy = any(len(s)>=3 and s[2]<=seq[2] and abs(s[0]-t)<=S
                   and max(abs(np.diff(s[:3])-[g,h]))<=2_000_000 for s in other)
        if clash or copy:
            counts['competing'] += 1
        elif seq[2]-last < 6*S:
            counts['spacing'] += 1
        else:
            last = seq[2]
            counts['kept'] += 1
            yield line, t*10//S-20, (last*10+S-1)//S
    print(tag, len(series), sum(len(s[-1]) for s in series), counts)


def window(trace, start, end):
    if start < 0 or end+50 >= len(trace):
        return 'coverage'
    x = trace[start:end+51]
    if not np.isfinite(x).all() or max(abs(x[:,1])) >= 60:
        return 'quality'
    angle = (x[:,0]-x[0,0]+180)%360-180
    if max(abs(angle[:-50])) > 5:
        return 'prior'
    w = np.lib.stride_tricks.sliding_window_view(angle[-50:], 3)
    hits = np.flatnonzero((w.min(axis=1)>=10) | (w.max(axis=1)<=-10))
    return int(hits[0]+1) if len(hits) else 0


def run(root):
    data = calls(root)
    audio(root, data['061b'])
    flags = labels(root)
    results = defaultdict(list)
    for tag in DATES:
        year, release = TAGS[tag]
        m = loadmat(verified(root, f'S06/sw{year}_{tag}prh10.mat'),
                    variable_names=['roll','pitch','fs','p'], squeeze_me=True)
        assert m['fs'] == 10
        trace = np.degrees(np.column_stack((m['roll'],m['pitch'])))
        if release:
            trace = trace[:10*(release-30)]
        if tag == '061b':
            for t, line, _, _, seq in data[tag]:
                if line in (206,207,211,213,215):
                    i, j = t*10//S-20, (seq[2]*10+S-1)//S
                    roll = trace[i:j+51,0]
                    outside = np.flatnonzero(abs((roll-roll[0]+180)%360-180)>5)
                    first = (i+outside[0])/10-t/S if len(outside) else None
                    # Post hoc diagnostic independent of roll at steep pitch.
                    k = i+20
                    print('pre-depth', line, 'two seconds ending 0.3 s before',
                          m['p'][k-3]-m['p'][k-23], 'max pitch',
                          max(abs(trace[i:j+51,1])))
                    print('clip audit', line, 'first excursion vs click one', first,
                          'third', (seq[2]-t)/S, 'window', window(trace,i,j))
        trials = list(select(tag, data[tag], flags))
        for shift, delay in [(0,150),(-2,150),(2,150),(0,300)]:
            counts = Counter()
            for line, i, j in trials:
                a, b = [window(trace, i+k, j+k) for k in (shift,shift-delay)]
                if (shift,delay) == (0,150):
                    print('case', tag, line, i, j, a, b)
                if isinstance(a,str):
                    counts[a] += 1
                elif isinstance(b,str):
                    counts['control_'+b] += 1
                else:
                    counts['pairs'] += 1
                    counts['after'] += bool(a)
                    counts['earlier'] += bool(b)
                    counts['both'] += bool(a and b)
            print('score', tag, shift, delay, dict(counts))
            if counts['pairs']:
                results[shift,delay].append((counts['after']-counts['earlier'])/counts['pairs'])
    for key, values in results.items():
        print(key, 'mean', np.mean(values), 'omit', [np.delete(values,i).mean()
              for i in range(len(values)) if len(values)>1])


if __name__ == '__main__':
    run(Path(sys.argv[1]))
