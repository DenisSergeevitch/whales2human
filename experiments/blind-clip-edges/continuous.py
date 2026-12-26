import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt


def detect(rate, audio):
    """Return click candidates in seconds, using only the whole waveform.

    Abstain below 32 samples. Subtract each channel's mean and apply a
    zero-phase Butterworth bandpass (order parameter 3, forward and backward)
    from min(1800 Hz, 0.12 * rate) to min(16000 Hz, 0.44 * rate).
    Average squared amplitude over channels and smooth with a centered
    0.5 ms box. Keep local maxima at least 12 dB above median power and
    within 28 dB of the strongest power. Require 18 ms between peaks,
    favoring taller peaks to suppress repeated pulses within a click.
    Round both windows to the nearest sample, with a one-sample minimum.
    The first and last retained peaks bound one candidate group per clip.
    Peaks mark energy centers, not verified direct arrivals or callers.
    """
    if len(audio) < 32:
        return []
    x = np.asarray(audio, dtype=float).reshape(len(audio), -1)
    band = [min(1800, 0.12 * rate), min(16000, 0.44 * rate)]
    sos = butter(3, band, btype="bandpass", fs=rate, output="sos")
    y = sosfiltfilt(sos, x - x.mean(axis=0), axis=0)
    power = uniform_filter1d((y * y).mean(axis=1), max(1, round(rate * 0.0005)))
    threshold = max(np.median(power) * 10**1.2, power.max() * 10**-2.8)
    peaks, _ = find_peaks(power, height=threshold, distance=max(1, round(rate * 0.018)))
    return (peaks / rate).tolist()
import numpy as np
from scipy import signal


def observe(rate, mono):
    """Return sorted click times in seconds for a 1-D float signal at 60 or 96 kHz.

    rate is the sample rate in Hz. mono is the continuous waveform. Measure
    first-difference energy in the 3–22 kHz band over two adjacent ~0.10 ms
    bins. Require 9 dB above local median energy and a 6 dB rise relative
    to the preceding 3 ms. Retain the strongest front within 15 ms to
    suppress secondary pulses. Times refer to maximum absolute slope.
    """
    step = round(rate * 0.0001)
    width = round(rate * 0.1 / step)
    if len(mono) < 8 * step:
        return []
    sos = signal.butter(3, [3000, 22000], fs=rate, btype="bandpass", output="sos")
    block = 100 * width * step
    margin = 2 * width * step
    clicks = []
    for start in range(0, len(mono), block):
        left = max(0, start - margin)
        x = mono[left:start + block + margin]
        slope = np.diff(signal.sosfiltfilt(sos, x))
        z = np.pad(slope, (0, -len(slope) % step)).reshape(-1, step)
        energy = np.mean(z * z, axis=1)
        power = 0.5 * (energy[1:] + energy[:-1])
        # Local medians are robust to occasional high-amplitude impulses.
        n = len(power)
        edges = np.arange(0, n, width)
        floor = [np.median(power[i:i + width]) for i in edges]
        centers = (edges + np.minimum(edges + width, n) - 1) / 2
        noise = np.interp(np.arange(n), centers, floor)
        peaks = signal.find_peaks(power, height=np.maximum(8 * noise, 1e-24),
                                  distance=0.015 * rate / step)[0]
        for p in peaks:
            before = energy[max(0, p - 32):max(0, p - 2)]
            if before.size and power[p] < 4 * np.median(before):
                continue
            sample = left + p * step + np.argmax(np.abs(z[p:p + 2])) + 1
            if start <= sample < start + block:
                clicks.append(float(sample / rate))
    return clicks


def intervals(ts, gap):
    parts = np.split(np.asarray(ts),np.flatnonzero(np.diff(ts)>gap)+1)
    return [(g[0],g[-1]) for g in parts if len(g)>=3 and g[0]>=gap and g[-1]<=30-gap]


def match(a,b,delta):
    return sum(any(max(abs(x-u-delta),abs(y-v-delta))<=.005 for u,v in b) for x,y in a)


if __name__=='__main__':
    from pathlib import Path
    import sys
    import hashlib
    import subprocess

    for filename,rate,sha in zip(sys.argv[1:],(60000,96000),(
            '04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636',
            'da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801'),strict=True):
        assert hashlib.sha256(Path(filename).read_bytes()).hexdigest()==sha
        raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',filename,'-f','f32le','-'])
        x = np.frombuffer(raw,dtype='<f4').astype(float)[:30*rate]
        a,b = detect(rate,x),observe(rate,x)
        print(rate,'Hz energy / slope peaks',len(a),len(b))
        for gap in (.15,.25,.4):
            u,v = intervals(a,gap),intervals(b,gap)
            print('gap',gap,'groups',len(u),len(v),'both edges matched at 0/+50/-50 ms',
                  *(match(u,v,t) for t in (0,.05,-.05)))
