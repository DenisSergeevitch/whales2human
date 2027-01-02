"""Independent T-3582 recount using full DFTs and direct comparisons."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent


def peaks(signal):
    frames = signal.reshape(-1, 16)
    spectrum = np.fft.fft(frames)
    energy = sum(spectrum[:, k].real ** 2 + spectrum[:, k].imag ** 2 for k in range(4, 8))
    level = 10 * np.log10(energy.clip(min=1e-24))
    result = []
    for start in range(1000, len(level), 500):
        floor = np.median(level[start - 1000 : start])
        for i in np.where(level[start : start + 500] >= floor + 9)[0] + start:
            if 1050 <= i < len(level) - 50 and level[i] > max(
                level[i - 50 : i].max(), level[i + 1 : i + 51].max()
            ):
                result.append(int(i))
    return result


def rebuild(signal, times):
    last = 0
    for j in range(3, len(times)):
        u, v, w, z = times[j - 3 : j + 1]
        slow, fast = sorted([v - u, w - v], reverse=True)
        if fast < 175 or slow > 500 or slow / fast > 1.2:
            continue
        cycle = (w - u) // 2
        short = z - w
        targets = [w + cycle, z + short, z + cycle, w + cycle - 40, w + cycle + 40]
        if not 0.25 <= short / cycle <= 0.75 or abs(targets[0] - targets[1]) < 31:
            continue
        if min(targets) - 15 <= z + 50 or max(targets) + 15 >= 59950:
            continue
        if np.max(abs(signal[16 * u : 16 * (z + 51)])) >= 0.98:
            continue
        end = max(targets) + 15
        following = times[j + 1 : j + 2]
        found = bool(following and following[0] <= end)
        wait = following[0] - z if found else ''
        hits = [int(found and t - 15 <= following[0] <= t + 15) for t in targets]
        separate = int(u >= last)
        if separate:
            last = end + 1
        yield [u, v, w, z, wait, separate, *hits]


def verify(folder):
    saved = defaultdict(list)
    with (folder / 'cases.csv').open() as f:
        for name, *row in list(csv.reader(f))[1:]:
            saved[name].append(row)
    days = defaultdict(Counter)
    cuts = total = 0
    for line in (HERE / 'prefixes.sha256').read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        pcm, rate = sf.read(path, frames=960000, dtype='int32')
        assert rate == 8000 and pcm.shape == (960000,)
        signal = pcm / 2**31
        marks = peaks(signal)
        rows = list(rebuild(signal, marks))
        assert [list(map(str, row)) for row in rows] == saved.pop(name, []), name
        if rows:
            cutoff = rows[0][3]
            prefix = peaks(signal[: 16 * (cutoff + 51)])
            assert prefix == [t for t in marks if t <= cutoff], name
            cuts += 1
        counts = days[name[10:18]]
        counts.update(marks=len(marks), cases=len(rows))
        for a, b, c, d, wait, keep, *hits in rows:
            total += 1
            counts.update(dict(zip(('old', 'repeat', 'restart', 'minus', 'plus'), hits)))
            counts['absent'] += int(wait == '')
            side = 'first' if 2 * (d - c) < (c - a) // 2 else 'second'
            for key in [side, 'disjoint'] if keep else [side]:
                counts.update({key: 1, key + '_old': hits[0], key + '_repeat': hits[1]})
    assert not saved
    with (folder / 'dates.csv').open() as f:
        for row in csv.DictReader(f):
            assert all(int(row[k]) == v for k, v in days.pop(row['date']).items()), row
    assert not days
    print('verified cases', total, 'prefix cuts', cuts)


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
