"""Identify which component peaks first in constructed two-pulse mixtures."""
import argparse
import subprocess
from collections import Counter, namedtuple
from hashlib import file_digest
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
Pulse = namedtuple('Pulse', 'x level clean')


def files(root):
    paths = {}
    for manifest in ('inputs.sha256', 'may-audio.sha256'):
        for line in (HERE / manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith('S04/'):
                path = root / name
                with path.open('rb') as f:
                    if file_digest(f, 'sha256').hexdigest() != digest:
                        raise ValueError(name)
                paths.setdefault(path.stem, {})[path.suffix] = path
    assert len(paths) == 27
    for name, pair in sorted(paths.items()):
        sheet = xlrd.open_workbook(str(pair['.xls'])).sheet_by_index(0)
        rows = {}
        for i in range(1, sheet.nrows):
            marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
            if not marks or any(b <= a for a, b in zip(marks, marks[1:])):
                raise ValueError((name, i+1))
            rows[i+1] = marks
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(pair['.flac']),
                                       '-f', 's16le', '-'])
        yield name, rows, np.frombuffer(raw, '<i2').astype(float)


def pulse(audio, t):
    if t < 180 or t+180 >= len(audio):
        return None
    region = audio[t-120:t+121]
    dev = abs(region - region.mean())
    center = t - 120 + dev.argmax()
    x = audio[center-60:center+61]
    x = x - x.mean()
    if not x.any():
        return None
    clean = (t >= 1200 and abs(audio[t-180:t+181]).max() < .999 * 32768
             and dev.max() >= 5 * audio[t-1200:t-300].std())
    return Pulse(x/np.linalg.norm(x), 20*np.log10(dev.max()), clean)


def contest(a, b, gap, gain):
    # A and B are always listed in worksheet onset order. Test both mixtures.
    def measure(x, signal, offset):
        return max(abs(np.correlate(signal[offset:offset+133], x.x, 'valid')))

    outcomes = []
    for left, right in ((0, gap), (gap, 0)):
        mix = np.zeros(133+gap)
        mix[left+6:left+127] += a[1].x
        mix[right+6:right+127] += gain*b[1].x

        def margin(p):
            return measure(p, mix, left) - measure(p, mix, right)

        one, two = margin(a[0]), -margin(b[0])
        control = margin(a[2]) - margin(b[2])
        known = margin(a[1]) - margin(b[1])
        outcomes.append(np.array([one+two, one, two, control, known]) > 1e-9)
    return np.array(outcomes, int)


def trials(name, rows, audio, counts):
    marks = np.array([t for row in rows.values() for t in row])
    prev = None
    for i in sorted(rows, key=lambda k: (rows[k][0], k)):
        pair = rows[i][:2]
        if len(pair) < 2 or any(np.count_nonzero(abs(marks-t) <= 360) > 1 for t in pair):
            counts['short_or_near'] += 1
            continue
        p, q = (pulse(audio, t) for t in pair)
        ctrl = pulse(audio, pair[0]-1800)
        if not (p and q and ctrl and p.clean and q.clean):
            counts['quality'] += 1
            continue
        if prev is not None and pair[0]-rows[prev[0]][0] > 180000:
            counts['distant'] += 1
            prev = None
        if prev is None:
            prev = (i, (p, q, ctrl))
            continue
        k, a = prev
        prev = None
        b = (p, q, ctrl)
        yield name, k, i, [contest(a, b, gap, gain) for gap, gain in
                           [(30, 1), (15, 1), (150, 1), (30, .5)]]
    counts['unpaired'] += int(prev is not None)


def summary(label, rows, setting=0):
    if rows:
        data = np.array([r[3][setting] for r in rows])
        print(label, len(rows), *data.min(axis=1).sum(axis=0), 'single', *data.sum(axis=(0, 1)))
    else:
        print(label, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    pool = []
    print('pairs, both correct by joint A B displaced components, single correct by same rules')
    for name, rows, audio in files(args.root):
        counts = Counter()
        batch = list(trials(name, rows, audio, counts))
        print(name, dict(counts))
        summary(name, batch)
        if args.details:
            for _, i, j, runs in batch:
                print('pair', name, i, j, *(''.join(map(str, row)) for row in runs[0]))
        pool.extend(batch)
    for day in ('sw140', 'sw143', ''):
        rows = [r for r in pool if r[0].startswith(day)]
        for i, label in enumerate((day or 'all', '15', '150', 'half')):
            summary(label, rows, i)
    for tag in ('sw140a', 'sw140b', 'sw143a'):
        summary('omit '+tag, [r for r in pool if not r[0].startswith(tag)])


if __name__ == '__main__':
    main()
