"""Stereo timing from #423 with additional recorder rates. No target selection."""
from pathlib import Path
import hashlib
import sys

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

FS = 96000


def detect(x):
    power = np.maximum(ndimage.uniform_filter1d(x*x, 19, axis=0), 1e-20)
    base = np.median(power.reshape(-1, FS//4, 2), axis=1)
    base = np.vstack([np.full(2, np.inf), base[:-1]])
    idx = np.flatnonzero(power[:, 0] == ndimage.maximum_filter1d(power[:, 0], 385))
    idx = idx[(idx >= round(.030*FS)) & (idx < len(x)-round(.030*FS))]
    for i in idx[power[idx, 0] >= 18*base[idx//(FS//4), 0]]:
        a = x[i-48:i+48, 0]
        b = x[i-720:i+720, 1]
        scores = np.correlate(b, a)/np.sqrt(np.maximum((a@a)*np.correlate(b*b, np.ones(96)), 1e-30))
        m = np.argmax(abs(scores))
        corr, lag = scores[m], int(m-672)
        if abs(corr) < .78 or abs(lag) > 662:
            continue
        j = i+lag
        if power[j-19:j+20, 1].max() < 10*base[j//(FS//4), 1]:
            continue
        if max(abs(scores[:max(m-19, 0)]).max(initial=0),
               abs(scores[m+20:]).max(initial=0)) > abs(corr)-.05:
            continue
        witness = [np.sign(corr)*(u@v)/max(np.linalg.norm(u)*np.linalg.norm(v), 1e-16)
                   for u, v in zip(np.split(a, 2), np.split(b[m:m+96], 2))]
        if min(witness) < .55:
            continue
        left, mid, right = abs(scores[m-1:m+2])
        lag += .5*(left-right)/(left-2*mid+right) if left+right < 2*mid else 0
        if abs(lag) <= 9.1*FS/1450:
            yield i, j, lag, corr


def shape(raw, x, rate, i, j):
    a, b = 768, 1920
    data = np.stack((x[i-a:i+b, 0], x[j-a:j+b, 1]))
    spec = np.fft.rfft(data, n=8192)
    ac = np.abs(np.fft.irfft(abs(spec)**2))[:, :1056]
    ac = ndimage.gaussian_filter1d(ac/ac[:, :1], .000026*FS, axis=1)
    clip = any(np.max(abs(raw[round((t-a)*rate/FS):round((t+b)*rate/FS), ch]))
               >= 32767/32768 for ch, t in enumerate((i, j)))
    return int(clip), ac.astype('float32')


def build(path, dest):
    info = sf.info(path)
    rate = info.samplerate
    assert rate in (192000, 256000, 288000, 576000) and info.channels == 2
    coeff = signal.butter(4, [3500, 24000], fs=FS, btype='bandpass', output='sos')
    rows, curves = [], []
    # Process in minutes with one second of filter warmup and trailing samples.
    end = info.frames//(rate//4)
    for t in range(0, end, 240):
        lo, hi = max(0, t-4), min(end, t+244)
        raw, _ = sf.read(path, start=lo*rate//4, frames=(hi-lo)*rate//4)
        assert raw.shape == ((hi-lo)*rate//4, 2)
        v = signal.resample_poly(raw, FS, rate, axis=0)
        x = signal.sosfilt(coeff, v, axis=0)
        for i, j, lag, corr in detect(x):
            mark = i+lo*FS//4
            if t*FS//4 <= mark < (t+240)*FS//4:
                clip, curve = shape(raw, x, rate, i, j)
                rows.append([mark, lag, corr, clip])
                curves.append(curve)
        del x, v, raw
    np.savez(dest, pulses=np.array(rows).reshape(-1, 4), ac=np.asarray(curves), hi=end/4)
    print('detected', path.name, rate, end/4, len(rows), flush=True)


if __name__ == '__main__':
    folder, cache = map(Path, sys.argv[1:3])
    cache.mkdir(exist_ok=True)
    for row in Path(sys.argv[3]).read_text().splitlines():
        survey, station, name, generation, size, digest = row.split()
        path = folder/name
        assert path.stat().st_size == int(size)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        build(path, cache/(path.stem+'.npz'))
