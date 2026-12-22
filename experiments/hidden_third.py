"""Compare interpolated lags with the hidden third click on two tags."""
import argparse
import subprocess
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent


def archive(root):
    calls, audio = {}, {}
    for line in (HERE / 'sensor-shape.sha256').read_text().splitlines():
        digest, name = line.split()
        path = root / 'S04' / name
        with path.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
        if path.suffix == '.flac':
            raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path),
                                           '-f', 's16le', '-'])
            audio[path.stem] = np.frombuffer(raw, '<i2').astype(float)
        else:
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
                if not marks or any(b <= a for a, b in zip(marks, marks[1:])):
                    raise ValueError((name, i+1))
                calls[path.stem, i+1] = np.array(marks)
    assert len(audio) == 7
    return calls, audio


def links(calls):
    gaps = {k: np.diff(np.delete(v, 2)) for k, v in calls.items() if len(v) >= 4}
    a = [k for k in gaps if k[0].startswith('sw140a')]
    b = [k for k in gaps if k[0].startswith('sw140b')]
    groups, deg = defaultdict(list), Counter()
    for x, y in product(a, b):
        if len(gaps[x]) == len(gaps[y]) and max(abs(gaps[y]-gaps[x])) <= 120:
            groups[x[0], y[0]].append((x, y, int(calls[y][0]-calls[x][0])))
            deg.update((x, y))
    print('rows, rows >=4, candidates', len(calls), len(gaps), sum(map(len, groups.values())))
    for key, pool in sorted(groups.items()):
        unique = [(x, y, lag) for x, y, lag in pool if deg[x] == deg[y] == 1]
        batch = []
        if len(unique) >= 4:
            for x, y, lag in unique:
                if abs(lag-median(v for u, _, v in unique if x != u)) <= 900:
                    batch.append((x, y))
        print('candidates unique kept', *key, len(pool), len(unique), len(batch))
        if batch:
            yield sorted(batch, key=lambda p: calls[p[0]][0])


def local(samples, marks, all_marks):
    points, clean = [], True
    for t in marks[1:4]:
        if t < 120 or t+120 >= len(samples):
            return None
        x = samples[t-120:t+121]
        dev = abs(x - x.mean())
        h = max(dev)
        if not h:
            return None
        first = [np.argmax(dev >= f*h) for f in (.30, .15, .50)]
        points.append([t, t-120+dev.argmax(), *(t-120+j for j in first)])
        clean &= (t >= 1200 and t+180 < len(samples)
                  and sum(abs(all_marks-t) <= 360) == 1
                  and h >= 5*samples[t-1200:t-300].std()
                  and max(abs(samples[t-180:t+181])) < .999*32768)
    return np.array(points), clean


def summarize(label, results):
    if not results:
        print(label, 0)
        return
    err = abs(np.array(results))
    print(label, len(err), 'median ms', *np.round(np.median(err, axis=0), 5),
          'within 0.5 ms', *(err <= .5+1e-12).sum(axis=0))


def errors(a, b):
    t, u, v = a
    left, actual, right = b-a
    return ((actual-left) - (right-left)*(u-t)/(v-t))/60


def challenge(batch, calls, audio, marks, rows):
    err = abs(np.array(rows))
    if len(err) != len(batch) or len(err) < 2:
        raise ValueError('check support before running challenges')
    for i, label in enumerate(('worksheet', 'peak')):
        improvement = err[:, i]-err[:, 2]
        lost = 0
        for j in range(len(err)):
            med = np.median(np.delete(err, j, axis=0), axis=0)
            lost += int(med[2] >= med[i])
        print(label, 'better worse over 1 sample', sum(improvement > 1/60+1e-12),
              sum(improvement < -1/60-1e-12), 'deletions losing lead', lost)
    for shift in (-30, 30):
        result = []
        for x, y in batch:
            a = local(audio[x[0]], calls[x], marks[x[0]])[0]
            b = local(audio[y[0]], calls[y]+shift, marks[y[0]])[0]
            b[:, 0] -= shift  # Only displace the audio search centers.
            result.append(errors(a, b))
        summarize(f'B shift {shift}', result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    calls, audio = archive(parser.parse_args().root)
    marks = {name: np.concatenate([v for k, v in calls.items() if k[0] == name])
             for name in audio}
    print('worksheet peak threshold30 threshold15 threshold50')
    pool, clean = [], []
    for batch in links(calls):
        rows, good = [], []
        for x, y in batch:
            a = local(audio[x[0]], calls[x], marks[x[0]])
            b = local(audio[y[0]], calls[y], marks[y[0]])
            if not a or not b:
                print('unusable', *x, *y)
                continue
            error = errors(a[0], b[0])
            flag = int(a[1] and b[1])
            print('signed ms', *x, *y, *np.round(error, 5), 'clean', flag)
            rows.append(error)
            if flag:
                good.append(error)
        summarize('window', rows)
        summarize('clean window', good)
        challenge(batch, calls, audio, marks, rows)
        pool.extend(rows)
        clean.extend(good)
    summarize('all', pool)
    summarize('clean', clean)


if __name__ == '__main__':
    main()
