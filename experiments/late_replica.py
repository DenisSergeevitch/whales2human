"""Measure candidate secondary arrivals on the two May tags."""
import argparse
import subprocess
from collections import Counter, defaultdict, namedtuple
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
    gaps = {k: np.diff(v) for k, v in calls.items() if len(v) >= 4}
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


Pulse = namedtuple('Pulse', 'unit ahead behind clean')


def pulse(t, audio, marks):
    if t < 1620 or t+1620 >= len(audio) or np.count_nonzero(abs(marks-t) <= 1800) > 1:
        return None
    y = audio[t-120:t+121]
    dev = abs(y-y.mean())
    peak = t-120+dev.argmax()
    bank = np.lib.stride_tricks.sliding_window_view(audio[peak-1500:peak+1501], 121)
    centered = bank - bank.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(centered, axis=1)
    if not np.all(norms > 0):
        return None
    unit = centered/norms[:, None]
    clean = dev.max() >= 5*audio[t-1200:t-300].std() and abs(audio[t-180:t+181]).max() < .999*32768
    return Pulse(unit[1440], unit[1920:], unit[960::-1], clean)


def row_picks(row, side):
    picks = []
    for j, pair in enumerate(row):
        p = pair[side]
        decoy = row[(j+1) % len(row)][side].unit
        late = p.ahead @ p.unit
        earlier = p.behind @ p.unit
        l, e = abs(late).argmax(), abs(earlier).argmax()
        picks.append([abs(late[l]), max(abs(p.ahead @ decoy)), abs(earlier[e]),
                      late[l] < 0, earlier[e] < 0, (480+l)/60])
    return np.array(picks)


def row_scores(picks, i):
    s = []
    for tag in range(2):
        x = picks[i][tag]
        lags = x[:, 5]
        typical = median(v for j, row in enumerate(picks) if j != i for v in row[tag][:, 5])
        err = [np.mean(abs(lags[1:]-pred)) for pred in (lags[:-1], 16, typical)]
        s.append([*x[:, :3].mean(axis=0), *err, *x[:, 3:5].mean(axis=0)])
    a, b = (p[:, 5] for p in picks[i])
    cross = [np.mean(abs(a-pred)) for pred in (b, np.roll(b, -1), typical)]
    return np.array(s), np.array(cross)


def report(batch, positions, quality, label='primary'):
    retained, keys = [], []
    for x, y in batch:
        pairs = [pair for pair in positions[x] if not quality or all(p.clean for p in pair)]
        if len(pairs) >= 2:
            retained.append([row_picks(pairs, s) for s in range(2)])
            keys.append((x[1], y[1]))
    print('quality' if quality else label, 'pairs positions', len(keys),
          sum(len(r[0]) for r in retained))
    if len(keys) < 2:
        return
    local, cross = [], []
    for i, (u, v) in enumerate(keys):
        sides, transfers = row_scores(retained, i)
        local.append(sides)
        cross.append(transfers)
        print('row', u, v, len(retained[i][0]),
              *np.round(np.r_[sides.mean(axis=0), transfers], 5))
    tag = np.mean(local, axis=0)
    for side, scores in zip('AB', tag):
        print(side, *np.round(scores, 5))
    print('combined', *np.round(np.r_[tag.mean(axis=0), np.mean(cross, axis=0)], 5))


def edge_check(batch, positions):
    counts = np.zeros((2, 16), int)
    interior = defaultdict(list)
    for x, _ in batch:
        for pair in positions[x]:
            bins = []
            for tag, p in enumerate(pair):
                # 480 samples is 8 ms. Include the 24 ms endpoint in bin 15.
                k = min(15, abs(p.ahead @ p.unit).argmax()//60)
                counts[tag, k] += 1
                bins.append(k)
            if min(bins) > 0 and max(bins) < 15:
                interior[x].append(pair)
    for tag, row in zip('AB', counts):
        print('bins', tag, *row, 'edge', round((row[0]+row[-1])/row.sum(), 5))
    report(batch, interior, False, label='interior')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    calls, audio = archive(parser.parse_args().root)
    marks = {name: np.concatenate([v for k, v in calls.items() if k[0] == name])
             for name in audio}
    print('H1 late other earlier | H2 last constant peers | H3 late earlier | H4 linked rolled peers')
    for batch in links(calls):
        positions = defaultdict(list)
        for x, y in batch:
            for j in range(4):
                pair = [pulse(calls[k][j], audio[k[0]], marks[k[0]]) for k in (x, y)]
                if all(pair):
                    positions[x].append(pair)
        print('usable before row cutoff', sum(map(len, positions.values())))
        for quality in (False, True):
            report(batch, positions, quality)
        edge_check(batch, positions)


if __name__ == '__main__':
    main()
