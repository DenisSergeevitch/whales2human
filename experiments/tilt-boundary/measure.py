"""Read original audio and annotations and cache a private mark inventory."""
import argparse
import hashlib
import json
import subprocess
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt


def inputs(may, remote):
    files = {}
    for manifest in ('inputs', 'may-audio', 'paired-opening'):
        for line in Path('experiments', manifest+'.sha256').read_text().splitlines():
            if '  S04/sw' in line or '  Remote/CETI' in line:
                digest, name = line.split()
                p = Path(name)
                base = (may/('labels' if p.suffix == '.xls' else 'data')
                        if name.startswith('S04/') else remote)
                path = base/p.name
                if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError('Wrong input '+p.name)
                files.setdefault(p.stem, {})[p.suffix] = (path, digest)
    if len(files) != 60 or not all(len(g) == 2 for g in files.values()):
        raise ValueError('Expected 60 verified pairs')
    return files


def audio(path):
    meta = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-of', 'json',
        '-show_entries', 'stream=sample_rate,channels', str(path)]))['streams'][0]
    fs, channels = int(meta['sample_rate']), meta['channels']
    if fs < 56000 or channels not in (1, 2):
        raise ValueError((path.name, fs, channels))
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', str(path),
                                   '-f', 'f32le', '-'])
    return np.frombuffer(raw, '<f4').reshape(-1, channels), fs


def marks(path, may):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    seen, rows = {}, []
    for i in range(int(may), sheet.nrows):
        r = sheet.row_values(i)
        t = tuple(float(x) for x in r[4 if may else 0:] if x != '')
        if len(t) < 2 or np.min(np.diff(t)) <= 0 or (may and len(t) != r[0]):
            raise ValueError((path.name, i+1))
        if t in seen:
            seen[t]['duplicates'] += 1
            continue
        role = int(r[1]) if may and r[1] in (0, 1) else None
        row = dict(file=path.stem, line=i+1, t=t, role=role, duplicates=0)
        seen[t] = row
        rows.append(row)
    return sorted(rows, key=lambda r: r['t'][0])


def pulses(y, fs):
    # Local version of the pulse-spacing instrument in #1056.
    sos = butter(4, [2000, 24000], btype='bandpass', fs=fs, output='sos')
    lo, hi = int(np.ceil(fs*.0018)), int(fs*.005)
    curves = []
    for raw in y:
        z = sosfiltfilt(sos, raw)
        i = round(.018*fs)
        k = i+np.abs(z[i:round(.024*fs)+1]).argmax()
        env = np.abs(hilbert(z[k-round(.0005*fs):k+round(.008*fs)+1]))
        env -= np.median(env)
        ac = np.correlate(env, env, 'full')[len(env)-1:][:hi+2]
        if ac[0] > 0:
            curves.append(ac/ac[0])
    if len(curves) < 4:
        return None
    v = np.mean(curves, axis=0)
    peaks = [j for j in range(lo, hi+1) if v[j-1] <= v[j] >= v[j+1]]
    if not peaks:
        return None
    j = max(peaks, key=lambda j: v[j])
    curvature = v[j-1]+v[j+1]-2*v[j]
    k = j + (.5*(v[j-1]-v[j+1])/curvature if curvature else 0)
    stable = [abs(x[lo:hi+1].argmax()+lo-k) <= fs*.00005 for x in curves]
    return float(1000*k/fs) if np.mean(stable) >= .6 else None


def spectrum(sample, fs):
    z = np.fft.rfft((sample-sample.mean())*np.hanning(len(sample)), n=round(fs*.01))
    power = abs(z)**2
    return np.array([power[10:176].sum(), power[180:266].sum()])



def mono(x, fs, t, times):
    i = round(t*fs)
    if i < .04*fs or i+.02*fs > len(x):
        return 'edge'
    if sum(abs(times-t) <= .015) != 1 or np.any(abs(times-t+.032) <= .015):
        return 'collision'
    start = i-round(.002*fs)
    peak = start + np.abs(x[start:i+round(.004*fs)+1]).argmax()
    a = peak-round(.001*fs)
    offsets = np.arange(a, a+round(.008*fs))
    w = np.array([x[offsets], x[offsets-round(.032*fs)]], dtype=float)
    if abs(w).max() >= .9999:
        return 'rail'
    signal, bg = (spectrum(v, fs) for v in w)
    if np.any(bg <= 0) or np.any(signal < 4*bg):
        return 'noise'
    return dict(level=float(10*np.log10(signal.sum())), tilt=float(10*np.log10(signal[1]/signal[0])),
                peak=int(peak), floor=float(10*np.log10(bg[1]/bg[0])))


def stereo(wavs, csv):
    lib = runpy.run_path(str(Path('experiments/recheck-s07-interchannel-spectral-tilt-locality/score.py')))
    crops, extra, counts = lib['read_inputs'](wavs, csv)
    coords, uncertain, bad, stats = lib['overlap'](crops)
    centers = list(lib['located'](crops, coords))
    duplicates = lib['canonical'](centers)
    recs, lines = defaultdict(list), defaultdict(list)
    roots = {crop.clip: round(crop.origin*120000) for crop in crops}
    for m in centers:
        recs[m.crop.rec].append(m)
        lines[m.crop.line].append(m)
    print('S07', counts, dict(stats), flush=True)
    for crop in crops:
        group = coords[crop.clip][0]
        row = dict(file=crop.rec, line=crop.line, clip=crop.clip, component=group, set='S07',
                   role=int(float(crop.focal)) if crop.focal else None, risk=False, marks=[])
        for m in lines[crop.line]:
            value = lib['measure'](m, recs, extra, uncertain, bad)
            if m.key in duplicates:
                value = 'duplicate'
            mark = dict(frame=m.frame, t=round((roots[group]+m.coordinate)/120000, 10))
            if isinstance(value, str):
                mark['reason'] = value
            else:
                x = np.frombuffer(crop.raw, '<i2', 480, (m.frame-120)*4).reshape(240, 2)
                lo, hi = lib['spectral'](x.astype(float))
                left, right = 10*np.log10(hi/lo)
                mark.update(tilt=value[0], level=value[1], left=float(left), right=float(right))
            row['marks'].append(mark)
        yield row


def continuous(may, remote):
    rows = []
    for name, pair in sorted(inputs(may, remote).items()):
        tag = name.startswith('sw')
        raw, rate = audio(pair['.flac' if tag else '.WAV'][0])
        calls = marks(pair['.xls'][0], tag)
        times = np.array([t for r in calls for t in r['t']])
        for r in calls:
            snippets = [raw[i-round(.02*rate):i+round(.02*rate)].mean(axis=1, dtype=float)
                        for i in (round(t*rate) for t in r['t'])
                        if round(.02*rate) <= i <= len(raw)-round(.02*rate)]
            r.update(set='S04' if tag else 'S62R', risk=False, component=name, marks=[],
                     rate=rate, frames=len(raw), spacing=pulses(snippets, rate) if not tag else None)
            for t in r['t']:
                power = mono(raw[:, 0], rate, t, times)
                r['marks'].append(dict(t=t, reason=power) if isinstance(power, str) else dict(t=t, **power))
            rows.append(r)
        del raw
    a, b = [[r for r in rows if r['file'].startswith(tag)] for tag in ['sw140a', 'sw140b']]
    for v in a:
        for w in b:
            if len(v['t']) == len(w['t']) and max(abs(np.diff(v['t'])-np.diff(w['t']))) < .002:
                v['risk'] = w['risk'] = True
    return rows


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for arg in ('may', 'remote', 'wavs', 'csv', 'out'):
        p.add_argument(arg, type=Path)
    args = p.parse_args()
    data = list(stereo(args.wavs, args.csv)) + continuous(args.may, args.remote)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'marks.json').write_text(json.dumps(data, allow_nan=False))
    print('measured', len(data), 'series')
