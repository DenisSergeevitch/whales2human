"""Measure arrivals, received levels and within-click structure without forecast labels."""
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import signal, ndimage
import soundfile as sf


FILES = {
    '41598_2022_5917_MOESM1_ESM.wav': 'e51b6cae13fa897689dde42bdd70959d52e17686a144454c09fddde54513acbc',
    '41598_2022_5917_MOESM2_ESM.wav': '9da84abf0897127e17d0159729de51ff3b6a027220cb89a0a9d3b9c73843586e',
    'bleik.wav': 'f05fe09a0aaa4d04685f986d94d3483f4cf9e1aa6ed902e1d59ae6ff5fa7f8c4',
}


def inputs(folder, sample):
    if sample in ('cces', 'challenge'):
        manifest = Path(__file__).with_name('beam-cces.sha256')
        if sample == 'challenge':
            manifest = folder/'late-cces.sha256'
            assert hashlib.sha256(manifest.read_bytes()).hexdigest() == '47fbac68d20e8a049bac07b484e374731f318350607ad805cdf51811c14222ce'
        for line in manifest.read_text().splitlines():
            drift, name, _, size, sha = line.split()
            assert (folder/name).stat().st_size == int(size)
            yield folder/name, name[:-5], int(drift), sha, 0, 120
    elif sample == 'bombyx':
        for k, name in enumerate(list(FILES)[:2], 1):
            yield folder/name, 'clip'+str(k), k, FILES[name], 0, 60
    else:
        lo, hi = {'pilot': (0, 300), 'before': (300, 3300), 'after': (6000, 8400)}[sample]
        yield folder/'bleik.wav', sample, 0, FILES['bleik.wav'], lo, hi


def calibrated(x, fs):
    cc = fs == 96000
    size = 19 if cc else round(.0004*fs)
    p = np.maximum(ndimage.uniform_filter1d(x*x, size, axis=0), 1e-20)
    if fs == 50000:
        return p, np.median(p[:20*fs], axis=0)[None, :], len(p)
    unit = fs//4 if cc else fs
    baseline = np.median(p.reshape(-1, unit, 2), axis=1)
    return p, np.vstack([np.full(2, np.inf), baseline[:-1]]), unit


def detect(x, fs, begin, end, counts):
    cc = fs == 96000
    p, base, unit = calibrated(x, fs)
    # Half window, lag search, margin exclusion, second-channel energy tolerance
    h, k, zone, box = {44100: (26, 150, 5, 5), 50000: (30, 66, 4, 5),
                       96000: (48, 672, 19, 19)}[fs]
    radius = 192 if cc else round(.015*fs)
    th = {44100: 16, 50000: 25, 96000: 18}[fs]
    idx = np.flatnonzero(p[:, 0] == ndimage.maximum_filter1d(p[:, 0], 2*radius+1))
    idx = idx[(idx >= begin) & (idx < end)]
    idx = idx[p[idx, 0] >= th*base[idx//unit, 0]]
    counts[0] += len(idx)
    for i in idx:
        a = x[i-h:i+h, 0]
        b = x[i-h-k:i+h+k, 1]
        scores = np.correlate(b, a)/np.sqrt(np.maximum((a@a)*np.correlate(b*b, np.ones(2*h)), 1e-30))
        m = np.argmax(abs(scores))
        corr, lag = scores[m], int(m-k)
        if abs(corr) < (.78 if cc else .65) or (fs == 50000 and corr < 0):
            continue
        j = i+lag
        if p[j-box:j+box+1, 1].max() < (10 if cc else 9)*base[j//unit, 1]:
            continue
        if max(abs(scores[:max(m-zone, 0)]).max(initial=0),
               abs(scores[m+zone+1:]).max(initial=0)) > abs(corr)-(.05 if cc else .10):
            continue
        if cc:
            witness = [np.sign(corr)*(u@v)/max(np.linalg.norm(u)*np.linalg.norm(v), 1e-16)
                       for u, v in zip(np.split(a, 2), np.split(b[m:m+2*h], 2))]
            if min(witness) < .55:
                continue
            if abs(lag) > 662:
                continue
            l, c, r = abs(scores[m-1:m+2])
            lag += .5*(l-r)/(l-2*c+r) if l+r < 2*c else 0
            if abs(lag) > 9.1*fs/1450:
                continue
        counts[1] += 1
        if fs == 44100 and lag == 0:
            counts[2] += 1
            continue
        yield i, j, lag, corr, 10*np.log10(p[i, 0]), 10*np.log10(p[j, 1])


def features(raw, x, fs, rate, i, j):
    a, b = round(.008*fs), round(.020*fs)
    data = np.stack((x[i-a:i+b, 0], x[j-a:j+b, 1]))
    spec = np.fft.rfft(data, n=1 << (2*(a+b)).bit_length())
    ac = np.abs(np.fft.irfft(abs(spec)**2))[:, :round(.011*fs)]
    ac = ndimage.gaussian_filter1d(ac/ac[:, :1], .000026*fs, axis=1)
    clipped = any(np.max(abs(raw[round((t-a)*rate/fs):round((t+b)*rate/fs), ch]))
                  >= 32767/32768 for ch, t in enumerate((i, j)))
    return int(clipped), ac.astype('float32')


def build(folder, cache, sample):
    for path, name, drift, sha, lo, hi in inputs(folder, sample):
        with path.open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == sha
        rate = sf.info(path).samplerate
        fs = 96000 if rate == 256000 else rate
        assert rate in (256000, 44100, 50000)
        coeff = signal.butter(4, [3500, 24000] if fs == 96000 else [2500, 18000],
                              fs=fs, btype='bandpass', output='sos')
        rows, ac, counts = [], [], np.zeros(3, dtype=int)
        for t in range(lo, hi, 60):
            start, end = max(lo, t-1), min(hi, t+61)
            raw, _ = sf.read(path, start=start*rate, frames=(end-start)*rate)
            assert raw.shape == ((end-start)*rate, 2)
            v = signal.resample_poly(raw, 3, 8, axis=0) if rate != fs else raw
            x = signal.sosfilt(coeff, v, axis=0)
            begin = max((t-start)*fs, round(.030*fs))
            stop = min((t+60-start)*fs, len(x)-round(.030*fs))
            for i, j, lag, corr, left, right in detect(x, fs, begin, stop, counts):
                clipped, values = features(raw, x, fs, rate, i, j)
                rows.append([i+start*fs, lag, corr, left, right, clipped])
                ac.append(values)
            del x, v, raw
        pulses = np.array(rows).reshape(-1, 6)
        np.savez(cache/(name+'.npz'), pulses=pulses, ac=np.asarray(ac), fs=fs,
                 drift=drift, lo=lo, hi=hi)
        print('detected', name, fs, *counts, len(rows), int(pulses[:, -1].sum()), flush=True)


if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
