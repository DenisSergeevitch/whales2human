"""Locate fixed-grid two-second tiles without supplying a target time."""
import random
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.signal import correlate
import xlrd

MANIFEST = Path(__file__).resolve().parents[1] / 'sensor-shape.sha256'
DIGEST = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
LENGTHS = {'a15': 10143647, 'b19': 13445304, 'a16': 8552487, 'b21': 7292818}
PAIRS = [('a15', 'b19', 1190), ('a16', 'b21', -18280)]
N = 2000
PAD = 250


class File(NamedTuple):
    raw: np.ndarray
    signs: np.ndarray
    marks: np.ndarray


class Match(NamedTuple):
    start: int
    best: int
    unique: bool


class Score(NamedTuple):
    start: int
    flags: str
    power: int
    error: int
    strength: int
    rival: int
    unique: bool
    single_hit: bool
    hit: bool
    reverse_hit: bool
    plant_hit: bool | None


def load(folder, name, pins):
    stem = f'sw140{name[0]}_Coda_{name[1:]}'
    audio, sheet = (folder / (stem + ext) for ext in ('.flac', '.xls'))
    for path in [audio, sheet]:
        assert sha256(path.read_bytes()).hexdigest() == pins[path.name]
    data = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i',
                                    str(audio), '-f', 's16le', '-'])
    x = np.frombuffer(data, dtype='<i2')
    assert x.size == LENGTHS[name]
    sums = x[:(x.size // 60) * 60].reshape(-1, 60).sum(axis=1, dtype=np.int64)
    z = np.sign(np.diff(sums)).astype(np.int16)
    page = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    marks = [round(60000 * float(v)) for i in range(1, page.nrows)
             for v in page.row_values(i)[4:] if v != '']
    return File(x, z, np.array(marks))


def scores(query, stream):
    y = correlate(stream.astype(float), query.astype(float), mode='valid', method='fft')
    integer = np.rint(y)
    assert np.max(np.abs(integer - y)) < 1e-5
    return np.abs(integer.astype(np.int16))


def search(query, stream):
    z = scores(query, stream)
    k = int(np.argmax(z))
    assert z[k] == abs(np.dot(query, stream[k:k+query.size]))
    return Match(k, int(z[k]), np.count_nonzero(z == z[k]) == 1)


def good(match, rival, origin):
    return match.unique and abs(match.start - origin) <= 12 and match.best > rival.best


def flag(file, origin):
    left, right = (origin - PAD) * 60, (origin + N + 1 + PAD) * 60
    if left < 0 or right > file.raw.size:
        return None
    mark = bool(np.any((file.marks >= left) & (file.marks < right)))
    x = file.raw[left:right]
    rail = np.min(x) <= -32760 or np.max(x) >= 32760
    return ('m' if mark else '') + ('r' if rail else '')


def comparison(files, qname, tname, other, delay):
    source, target, rival = files[qname], files[tname], files[other]
    rows = []
    for t in range(0, source.signs.size - N + 1, N):
        q = source.signs[t:t+N]
        a, b = search(q, target.signs), search(q, rival.signs)
        decoy = q.reshape(20, 100)[::-1].reshape(-1)
        c, d = search(decoy, target.signs), search(decoy, rival.signs)

        # No timing or eligibility information enters the preceding scans.
        u = t + delay
        f, g = flag(source, t), flag(target, u)
        if f is None or g is None:
            continue
        synthetic = None
        if not (f or g):
            altered = target.signs.copy()
            altered[u:u+N] = q
            rng = random.Random(710000 + int(qname[1:]) * 1000 + t // N)
            flip = rng.sample(range(N), 600)
            altered[u + np.array(flip)] *= -1
            synthetic = good(search(q, altered), b, u)
        x = source.raw[t*60:(t+N+1)*60].astype(np.int64)
        rows.append(Score(t, f'{f or "-"}/{g or "-"}', int(x @ x), a.start-u, a.best,
                          b.best, a.unique, a.unique and abs(a.start-u) <= 12,
                          good(a, b, u), good(c, d, u), synthetic))
    return rows


def totals(label, rows):
    print(label, len(rows), sum(r.hit for r in rows), sum(r.single_hit for r in rows),
          sum(r.reverse_hit for r in rows), sum(r.plant_hit is True for r in rows))


def report(files, qname, tname, other, offset):
    rows = comparison(files, qname, tname, other, offset)
    clean = [r for r in rows if r.plant_hit is not None]
    print(qname, 'to', tname, 'rival', other, 'reference ms', offset)
    print('A or B start ms, query/target marks or rail, signed error ms, best, rival,',
          'unique, hit, reversed hit, plant hit (- if flagged)')
    for r in rows:
        print(r.start, r.flags, r.error, r.strength, r.rival, int(r.unique), int(r.hit),
              int(r.reverse_hit), '-' if r.plant_hit is None else int(r.plant_hit))
    print('group, tiles, hits, single-file hits, reversed hits, plant hits (clean only)')
    totals('clean', clean)
    totals('flagged', [r for r in rows if r.plant_hit is None])
    by_power = sorted(clean, key=lambda r: (-r.power, r.start))
    totals('drop_loudest_quarter', by_power[(len(clean)+3)//4:])
    mid = (rows[0].start + rows[-1].start) / 2
    totals('early', [r for r in clean if r.start < mid])
    totals('late', [r for r in clean if r.start >= mid])
    if clean and qname.startswith('a'):
        for r in (clean[0], clean[-1]):
            q = files[qname].signs[r.start:r.start+N]
            for key in [tname, other]:
                stream = files[key].signs
                direct = np.abs(np.correlate(stream, q, mode='valid'))
                assert np.array_equal(scores(q, stream), direct)
        print('Direct counts agree at both ends')
    if len(clean) < 8 or 10 * sum(r.plant_hit for r in clean) < 9 * len(clean):
        return 'withhold'
    if (2 * sum(r.hit for r in clean) < len(clean)
            or 10 * sum(r.reverse_hit for r in clean) > len(clean)):
        return 'miss'
    return 'pass'


def burst_check(files, qname, tname, other, delay):
    """Post hoc. Can the loudest brief bursts alone account for clustered hits?"""
    qf, tf, rf = files[qname], files[tname], files[other]
    recovered = [[], [], []]
    for t in range(0, qf.signs.size - N + 1, N):
        u = t + delay
        if flag(qf, t) != '' or flag(tf, u) != '':
            continue
        x = qf.raw[t*60:(t+N+1)*60].astype(np.int64)
        # Rank 10 ms blocks by energy of their 599 internal differences.
        power = (np.diff(x[:-60].reshape(200, 600), axis=1)**2).sum(axis=1)
        hot = np.argsort(-power, kind='stable')[:20]
        mask = np.ones(N, dtype=np.int16)
        for index in hot:
            # Mask every sign fed by this block, including the sign just before.
            mask[max(0, 10 * index - 1):10 * index + 10] = 0
        for group, m in zip(recovered, (1, mask, np.roll(mask, N // 2))):
            q = qf.signs[t:t+N] * m
            if good(search(q, tf.signs), search(q, rf.signs), u):
                group.append(t)
    print('Post hoc A start ms', qname)
    for label, group in zip(('original', 'mask_bursts', 'mask_shifted_1s'), recovered):
        print(label, len(group), *group)


def test():
    rng = np.random.default_rng(365)
    q = rng.choice([-1, 1], size=N).astype(np.int16)
    stream = np.pad(q, (137, 304))
    assert search(q, stream) == search(q, -stream) == Match(137, N, True)
    assert not search(q, np.concatenate([stream, -stream])).unique
    assert not good(search(q, stream), search(q, -stream), 137)


def main(folder):
    test()
    assert sha256(MANIFEST.read_bytes()).hexdigest() == DIGEST
    pins = {s: h for h, s in map(str.split, MANIFEST.read_text().splitlines())}
    files = {s: load(folder, s, pins) for s in LENGTHS}
    forward = []
    for i, (a, b, delay) in enumerate(PAIRS):
        forward.append(report(files, a, b, PAIRS[1-i][1], delay))
    print('Forward, one entry per pair', *forward)
    print('Primary', 'withhold' if 'withhold' in forward else 'miss' if 'miss' in forward else 'pass')
    for i, (a, b, delay) in enumerate(PAIRS):
        check = report(files, b, a, PAIRS[1-i][0], -delay)
        print('Reverse diagnostic', b, check)
    for i, (a, b, delay) in enumerate(PAIRS):
        burst_check(files, a, b, PAIRS[1-i][1], delay)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
