"""T-3579. Forecast secondary delays and export every decision outside the tree."""
import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
KEYS = 'files marks edge no_history clipped issued absent early target_clip pairs latest stale mirror_latest mirror_stale fixed separate sep_latest sep_stale'.split()
FIELDS = 'file j i k status stale latest target pre_j pre_i pre_k separate'.split()


def detect(sound):
    frames = sound.reshape(-1, 16)
    power = (abs(np.fft.rfft(frames)[:, 4:8]) ** 2).sum(axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-24))
    blocks = db.reshape(-1, 500)
    background = np.median(np.hstack((blocks[:-2], blocks[1:-1])), axis=1)
    loud = db[1000:] - background.repeat(500) >= 9
    top = maximum_filter1d(db[1000:], 101)
    candidates = np.flatnonzero(loud & (db[1000:] == top)) + 1000
    marks = [int(i) for i in candidates if 1050 <= i <= len(db)-51
             and np.count_nonzero(db[i-50:i+51] == db[i]) == 1]
    return marks, db, (np.abs(frames) >= .98).any(axis=1)


def score(name, sound, writer):
    marks, db, clipped = detect(sound)
    after = {i: 10 + int(db[i+10:i+41].argmax()) for i in marks}
    before = {i: 10 + int(db[i-40:i-9][::-1].argmax()) for i in marks}
    bad = {i for i in marks if clipped[i-50:i+51].any()}
    counts = Counter(files=1, marks=len(marks))
    targets = []
    last = -1
    for pos, i in enumerate(marks):
        history = bisect_right(marks, i-5000)
        if i+500 > 59949:
            counts['edge'] += 1
            continue
        if not history:
            counts['no_history'] += 1
            continue
        j = marks[history-1]
        if i in bad or j in bad:
            counts['clipped'] += 1
            continue
        counts['issued'] += 1
        k = marks[pos+1] if pos+1 < len(marks) and marks[pos+1] <= i+500 else None
        separate = False
        if k is None:
            status = 'absent'
        elif k-i < 175:
            status = 'early'
        elif k in bad:
            status = 'target_clip'
        else:
            status = 'pairs'
            targets.append(after[k])
            latest = int(abs(after[k]-after[i]) <= 2)
            stale = int(abs(after[k]-after[j]) <= 2)
            counts.update(latest=latest, stale=stale,
                          mirror_latest=int(abs(before[k]-before[i]) <= 2),
                          mirror_stale=int(abs(before[k]-before[j]) <= 2))
            if i > last:
                last = k
                separate = True
                counts.update(separate=1, sep_latest=latest, sep_stale=stale)
        counts[status] += 1
        writer.writerow([name, j, i, k, status, after[j], after[i], after.get(k),
                         before[j], before[i], before.get(k), int(separate)])
    counts['fixed'] = max(sum(abs(t-g) <= 2 for t in targets) for g in range(10, 41))
    return counts


def main(folder):
    if folder.is_relative_to(HERE.parents[1]):
        sys.exit('Use a directory outside the checkout')
    pins = (HERE / 'prefixes.sha256').read_text().splitlines()
    names = [r['file'] for r in csv.DictReader((HERE / 'inputs.csv').open())]
    seen = set()
    daily = defaultdict(Counter)
    with (folder / 'cases.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(FIELDS)
        for name, pin in zip(names, pins, strict=True):
            path = folder / name
            if hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name != pin:
                raise ValueError(name)
            sound, rate = sf.read(path, frames=960000)
            digest = hashlib.sha256(sound.tobytes()).digest()
            if rate != 8000 or sound.shape != (960000,) or digest in seen:
                raise ValueError(name)
            seen.add(digest)
            daily[name[:7], name[10:18]].update(score(name, sound, writer))
    with (folder / 'dates.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['recorder', 'date', *KEYS])
        for key, row in daily.items():
            writer.writerow([*key, *(row[k] for k in KEYS)])


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
