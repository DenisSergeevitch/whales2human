"""Independent recount from samples. Uses direct-form filtering and manual peak ranking."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, lfilter
import soundfile as sf

root = Path(__file__).resolve().parent
b, a = butter(4, [.04, .20], btype='band')


def smooth(y):
    sums = np.add.reduceat(y*y, np.arange(0, len(y), 100))
    p = np.pad(sums, 1)
    return (p[:-2] + 2*p[1:-1] + p[2:]) / 400


def check(y, base, targets, origin):
    z = smooth(y[origin:origin+6000000])
    above = np.flatnonzero(10*np.log10(np.maximum(z, 1e-300)/base) >= 14)
    candidates = [k for k in above if 0 < k < len(z)-1 and z[k-1] < z[k] > z[k+1]]
    used = np.zeros(len(z), bool)
    peaks = []
    for k in sorted(candidates, key=lambda k: -z[k]):
        if not used[k]:
            peaks.append(k)
            used[max(k-59, 0):k+60] = True

    def mask(bins):
        times = [origin + 50 + 100*int(k) for k in bins]
        return ''.join('1' if any(abs(t-u) <= 250 for u in times) else '0' for t in targets)
    return mask(peaks), mask(above)


folder = Path(sys.argv[1])
table = {r['date']: r for r in csv.DictReader((root / 'slots.csv').open())}
pins = {name: h for h, name in (line.split() for line in
        (root / 'prefixes.sha256').read_text().splitlines())}
donors = {}
checked = 0
for item in csv.DictReader((root / 'files.csv').open()):
    file = folder / Path(item['object']).name
    if hashlib.sha256(file.read_bytes()).hexdigest() != pins[file.name]:
        raise ValueError(file.name)
    panel = item['panel']
    if item['role'] == 'donor':
        data = sf.read(file, stop=24000000)[0]
        start = 100 * (2000 + smooth(lfilter(b, a, data))[2000:238000].argmax()) - 950
        h = data[start:start+2000] * np.sin(np.arange(2000)*np.pi/1999)**2
        z = smooth(lfilter(b, a, np.r_[h, np.zeros(2000)]))
        donors[panel] = h, z.argmax(), max(z)
        continue
    ref = table[item['date']]
    h, j, p = donors[panel]
    x = sf.read(file, stop=6000050)[0]
    base = np.median(smooth(lfilter(b, a, x[:-50]))) + 1e-20
    starts = [200000 + i*56000 + 37*i % 100 for i in range(100)]
    centres = [s + j*100 + 50 for s in starts]
    for label, db in [('raw', None), ('w', 14), ('s', 20)]:
        y = x.copy()
        if db:
            pulse = h * 10**(db/20) * np.sqrt(base/p)
            for s in starts:
                y[s:s+2000] += pulse
        filtered = lfilter(b, a, y)
        for o in [0, 50]:
            key = label + str(o)
            hit, high = check(filtered, base, centres, o)
            if ref[key] != hit or (db and ref['above_'+key] != high):
                raise ValueError((item['date'], key))
            checked += len(hit) * (2 if db else 1)
print('Matched', checked, 'binary decisions')
