"""Local direction check for the single scored January 1 close lead, T02 #87."""
import argparse
from pathlib import Path
import hashlib

import numpy as np
from scipy import signal

# Each row gives Top peak times on B, C and D at 100 kHz from HDF5 start.
# A's last three peaks, B's last four and B's next detected peak.
TIMES = np.array([
    (5517564, 5513813, 5541150), (5574062, 5570532, 5597615),
    (5644095, 5640517, 5667719), (5460395, 5488141, 5459074),
    (5522039, 5549770, 5520865), (5589226, 5616783, 5588035),
    (5654576, 5682043, 5653379), (5719227, 5746773, 5718125)])


def delay(x, y, t):
    ref = x[t-100:t+100]
    bank = np.lib.stride_tricks.sliding_window_view(y[t-140:t+140], 200)
    score = abs(bank @ ref) / (np.linalg.norm(bank, axis=1)*np.linalg.norm(ref))
    k = np.argmax(score)
    margin = score[k] - max(score[abs(np.arange(len(score))-k) >= 6])
    return k-40, score[k] >= .60 and margin >= .04 and 0 < k < 80


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    opt = parser.parse_args()
    file = Path(__file__).with_name('close-lead.sha256')
    hashes = {k: v for v, k in (s.split() for s in file.read_text().splitlines())}
    sos = signal.butter(4, (4000, 20000), 'bandpass', fs=100000, output='sos')
    for key, times in zip('BCD', TIMES.T):
        name = f'local-{key}.npy'
        data = np.load(opt.folder/name, allow_pickle=False)
        if hashlib.sha256(data).hexdigest() != hashes[name]:
            raise ValueError(name)
        y = signal.sosfilt(sos, data)
        values = [[delay(y[3], ch, i-5200000) for ch in y[:3]] for i in times]
        lag, ok = np.array(values).transpose(2, 0, 1)
        separation = abs(np.median(lag[:3], axis=0)-np.median(lag[3:], axis=0))
        spread = np.maximum(np.ptp(lag[:3], axis=0), np.ptp(lag[3:], axis=0))
        passed = ok.all() and max(spread) <= 6 and max(separation) >= 10
        print(key, 'accepted', ok.sum(), 'of 24, spread, contrast, support',
              spread, separation, bool(passed))
        print(key, 'estimated leads in ticks, Top then three local',
              times[6]-times[2], times[6]-times[2]+lag[6]-lag[2])
