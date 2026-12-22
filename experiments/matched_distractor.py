"""Compare a mark to a level-matched off-mark pulse."""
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


def similarity(a, b):
    return max(abs(np.correlate(a.x, b.x, 'full')[105:136]))


def compare(candidate, refs, early):
    def rough(p):
        return sum(np.diff(p.x)**2)

    return np.array([sum(similarity(candidate, p) for p in refs)/2,
                     candidate.level,
                     -sum(abs(candidate.level-p.level) for p in refs)/2,
                     -sum(abs(rough(candidate)-rough(p)) for p in refs)/2,
                     sum(similarity(candidate, p) for p in early)/2])


def trials(name, rows, audio, count):
    marks = np.array([t for row in rows.values() for t in row])
    for i, row in rows.items():
        first = True
        for j, t in enumerate(row[2:], 3):
            count['possible'] += 1
            history = row[j-3:j-1]
            shifted = [s-1800 for s in history]
            if any(sum(abs(marks-s) <= 360) > 1 for s in history+[t]):
                count['near'] += 1
                continue
            refs = [pulse(audio, s) for s in history]
            early = [pulse(audio, s) for s in shifted]
            target = pulse(audio, t)
            if not all(refs + early + [target]):
                count['unusable'] += 1
                continue
            choices = []
            for step in range(-16, 17):
                s = t + step*300
                if abs(step) < 4 or np.any(abs(marks-s) <= 360):
                    continue
                alt = pulse(audio, s)
                if alt and abs(alt.level-target.level) <= 3:
                    choices.append((abs(alt.level-target.level), abs(step), step, alt))
            if not choices:
                count['unmatched'] += 1
                continue
            _, _, step, alt = min(choices)
            diff = compare(target, refs, early) - compare(alt, refs, early)
            scores = np.where(abs(diff) <= 1e-9, .5, diff > 0)
            clear = not any(np.any(abs(marks-s) <= 360) for s in shifted)
            yield name, i, j, step*5, scores, first, target.clean and alt.clean, clear
            first = False


def summary(label, rows):
    if rows:
        scores = np.array([r[4] for r in rows])
        print(label, len(rows), *scores.sum(axis=0), 'rates', *np.round(scores.mean(axis=0), 4),
              'first clean clear', *(sum(r[j] for r in rows) for j in (5, 6, 7)))
    else:
        print(label, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    all_rows = []
    print('opportunities, credits for shape louder level roughness displaced')
    for name, rows, audio in files(args.root):
        count = Counter()
        batch = list(trials(name, rows, audio, count))
        print(name, dict(count))
        summary(name, batch)
        if args.details:
            for _, i, j, delta, scores, first, clean, clear in batch:
                print('trial', name, i, j, delta, *scores, int(first), int(clean), int(clear))
        all_rows.extend(batch)
    for day in ('sw140', 'sw143', ''):
        selected = [r for r in all_rows if r[0].startswith(day)]
        summary(day or 'all', selected)
        for i, label in enumerate(('first', 'clean', 'clear'), 5):
            summary(label, [r for r in selected if r[i]])
    for tag in ('sw140a', 'sw140b', 'sw143a'):
        summary('omit '+tag, [r for r in all_rows if not r[0].startswith(tag)])


if __name__ == '__main__':
    main()
