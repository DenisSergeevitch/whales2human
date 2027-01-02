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


if __name__ == '__main__':
    import csv
    import hashlib
    import sys
    from pathlib import Path
    from scipy.io.wavfile import read

    root, dest = map(Path, sys.argv[1:])
    waves = sorted(root.glob('*.wav'))
    predictions = []
    for wave in waves:
        rate, audio = read(wave)
        peaks = detect(rate, audio)
        predictions.append((wave.stem, rate, len(audio)/rate, len(peaks),
                            peaks[0] if peaks else None, peaks[-1] if peaks else None))
    with dest.open('x') as f:
        csv.writer(f).writerows(predictions)
    names = waves + sorted(root.glob('*_selections.txt'))
    listing = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in names)
    assert hashlib.sha256(listing.encode()).hexdigest() == '8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04'
    results = []
    for key, rate, duration, n, a, b in predictions:
        with (root / (key+'_selections.txt')).open() as f:
            times = [float(r['End Time (s)'])-.010 for r in csv.DictReader(f, delimiter='\t')]
        t, u = min(times), max(times)
        if n < 2:
            first = last = rev = np.inf
        else:
            first, last = abs(a-t), abs(b-u)
            rev = max(abs(duration-b-t), abs(duration-a-u))
        results.append((rate, n < 2, first <= .005, last <= .005,
                        max(first,last) <= .002, max(first,last) <= .005,
                        max(first,last) <= .010, rev <= .005))
        print(key, 'absolute edge errors (ms)', round(first*1000, 3), round(last*1000, 3))
    print('panel n abstain start end both2 both5 both10 reflected5')
    rows = np.array(results)
    for label, group in [('all',rows)] + [(label+str(rate), rows[mask]) for rate in sorted(set(rows[:,0]))
             for label, mask in [('only', rows[:,0]==rate),('omit',rows[:,0]!=rate)]]:
        print(label,len(group),*group[:,1:].sum(axis=0))
