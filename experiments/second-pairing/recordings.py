"""Rebuild one anonymous stereo panel. No clip names or individual results in output."""
from argparse import ArgumentParser
import ast
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha1, sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
import wave

import numpy as np


FS = 120000
JOIN = '55ed60fe0b00aa7446f3b03ed0e4a8a1bea7d7ff'
MANIFEST = '10315426e321243eeef6ab6b893584aa1f6ebabe'
PAD = D('.5')
SUPPORT = D('.003')


def arguments():
    p = ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path, help='Directory holding the S07 and S19A subdirectories')
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    return p.parse_args()


def prior(path, digest):
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    header = f'blob {len(raw)}\x00'.encode()
    if sha1(header+raw).hexdigest() != digest:
        raise ValueError('Check project reference version')
    return raw.decode('utf-8-sig')


def mapping(text):
    # Read constants from the pinned mapping, without running any of its code.
    literals = {node.targets[0].id: node.value for node in ast.parse(text).body
                if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
    def indexes(n):
        assert isinstance(n, ast.Call) and n.func.id == 'range'
        return range(*(ast.literal_eval(k) for k in n.args))
    lines = indexes(literals['STEREO_LINES'])
    spec, = literals['CLIPS'].generators
    test, = spec.ifs
    assert isinstance(test.ops[0], ast.NotEq)
    skip = ast.literal_eval(test.comparators[0])
    return lines, [k for k in indexes(spec.iter) if k != skip]


def read(args):
    directory = args.root / 'experiments'
    manifest = prior(directory/'stereo-caller-label.sha256', MANIFEST)
    lines, clips = mapping(prior(directory/'stereo_caller_label.py', JOIN))
    audio = {}
    source = None
    for line in manifest.splitlines():
        digest, rel = line.split()
        path = args.data / rel
        if not path.is_file():
            raise FileNotFoundError('Missing input from the manifest')
        data = path.read_bytes()
        if path.suffix == '.csv':
            data = data.replace(b'\r\n', b'\n')
        if sha256(data).hexdigest() != digest:
            raise ValueError('Digest mismatch in data directory')
        if path.suffix == '.csv':
            assert source is None
            source = dict(enumerate(DictReader(StringIO(data.decode('utf-8-sig'))), 2))
        else:
            with wave.open(BytesIO(data), 'rb') as f:
                assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
                frames = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').reshape(-1, 2)
                audio[int(path.stem)] = frames
    assert len(audio) == 219 and len(lines) == len(clips) == 218
    tag, = {source[i]['Tag'] for i in lines}
    blocks = defaultdict(list)
    for i in lines:
        blocks[source[i]['REC']].append(i)
    order = [i for group in blocks.values() for i in sorted(group, key=lambda k:
             (D(source[k]['Whale']), k))]
    mapped = {}
    for i, j in zip(order, clips):
        frames = audio[j]
        assert abs(len(frames) - FS*(D(source[i]['Duration'])+1)) <= D('2.5')
        mapped[i] = frames
    rows = []
    for i, r in source.items():
        if r['Tag'] != tag:
            continue
        t = [D(r['TsTo'])]
        n = int(D(r['nClicks']))
        for k in range(1, n):
            step = D(r.get(f'ICI{k}') or '0')
            if step <= 0:
                break
            t.append(t[-1]+step)
        role = {'0.0': 0, '1.0': 1}.get(r['Focal'])
        rows.append(Call(i, r['REC'], r['Bout'], role, tuple(t), len(t) == n))
    rows.sort(key=lambda x: (x.start, x.line))
    group, reach = -1, None
    for x in rows:
        if reach is None or x.start > reach + 30:
            group += 1
        x.group = group
        reach = max(reach, x.times[-1]) if reach is not None else x.times[-1]
    return rows, mapped


@dataclass
class Call:
    line: int
    rec: str
    bout: str
    role: int | None
    times: tuple
    complete: bool
    group: int = -1

    @property
    def start(self):
        return self.times[0]


def overlaps(rows, mapped):
    """Offsets in frames from the earlier crop to the later crop."""
    shifts = {}
    largest = 0
    for a, b in combinations([q for q in rows if q.line in mapped], 2):
        u, v = mapped[a.line], mapped[b.line]
        offset = round(FS*(b.start-a.start))
        if offset >= len(u):
            continue
        possible = []
        for z in range(offset-2, offset+3):
            n = min(len(u)-max(z, 0), len(v)+min(z, 0))
            if n > 0 and np.array_equal(u[max(z, 0):max(z, 0)+n],
                                       v[max(-z, 0):max(-z, 0)+n]):
                possible.append(z)
        if len(possible) != 1 or a.group != b.group:
            raise ValueError('Unresolved sample alignment or group overlap')
        shifts[a.line, b.line] = possible[0]
        largest = max(largest, abs(possible[0]-offset))
    print('verified clips 219 mapped', len(mapped), 'exact intersections', len(shifts),
          'maximum offset discrepancy in frames', largest)
    if len(shifts) != 71:
        raise ValueError('Investigate discrepancy before scoring')
    return shifts



@dataclass
class Slice:
    group: int
    lines: tuple
    centers: tuple
    keys: tuple
    cuts: tuple
    answers: tuple


def measure(crop, centers, times, points):
    if any(b-a <= 720 for a, b in zip(centers, centers[1:])):
        return 'overlap'
    if any(bisect_right(points, t+SUPPORT)-bisect_left(points, t-SUPPORT) > 1 for t in times):
        return 'other'
    floors = np.median(abs(crop - crop.mean(axis=0)), axis=0)
    cuts, keys = [], []
    for c in centers:
        w = crop[c-360:c+361]
        z = w - w.mean(axis=0)
        peak = 120 + abs(z[120:601]).sum(axis=1).argmax()
        if np.max(abs(w[peak-60:peak+61].astype(float))) >= .999*32768:
            return 'clip'
        if np.any(abs(z[peak-3:peak+4]).max(axis=0) <= 10*floors):
            return 'weak'
        cut = z[peak-60:peak+60]
        coeff = np.fft.rfft(cut*np.hanning(120)[:, None], axis=0)[3:36]
        if np.linalg.norm(coeff) == 0:
            return 'zero'
        cuts.append(cut)
        keys.append(w[peak-32:peak+32].tobytes())
    if len(set(keys)) != len(keys):
        return 'copy'
    return tuple(cuts), tuple(keys)


def classify(a, b, mapped, shifts, points):
    if b is None:
        times, lines, answers = a.times[:2], (a.line,), ()
    else:
        p, q = a.times[1], b.times[1]
        times = (a.start, b.start, min(p, q), max(p, q))
        lines, answers = (a.line, b.line), (int(p > q), a.role)
    centers = tuple(round((t-a.start+PAD)*FS) for t in times)
    if centers[0] < 360 or centers[-1]+360 >= len(mapped[a.line]):
        return 'edge'
    if b is not None:
        origin = shifts.get(lines)
        if origin is None or centers[0]-360 < origin or centers[-1]+360 >= origin+len(mapped[b.line]):
            return 'outside'
    signal = measure(mapped[a.line], centers, times, points)
    if isinstance(signal, str):
        return signal
    cuts, keys = signal
    return Slice(a.group, lines, centers, keys, cuts, answers)


def collision(u, v, shifts):
    if set(u.lines).intersection(v.lines) or set(u.keys).intersection(v.keys):
        return True
    i, j = u.lines[0], v.lines[0]
    if (i, j) in shifts:
        offset = shifts[i, j]
    elif (j, i) in shifts:
        offset = -shifts[j, i]
    else:
        return False
    return any(abs(a-b-offset) <= 720 for a in u.centers for b in v.centers)


def store_slice(a, b, mapped, shifts, points, kept, totals):
    totals['eligible'] += 1
    entry = classify(a, b, mapped, shifts, points)
    if isinstance(entry, str):
        totals[entry] += 1
    elif any(collision(old, entry, shifts) for old in kept):
        totals['repeat'] += 1
    else:
        kept.append(entry)
        totals['retained'] += 1


def report(label, counts, entries):
    print(label, ' '.join(f'{k}={v}' for k,v in sorted(counts.items())),
          'blocks', len({e.group for e in entries}))


def assemble(args):
    rows, mapped = read(args)
    shifts = overlaps(rows, mapped)
    points = sorted(t for x in rows for t in x.times)
    starts = Counter(x.start for x in rows)
    keep, refs = [], []
    tally, other = Counter(), Counter()
    for a, b in zip(rows, rows[1:]):
        if not (a.line in mapped and b.line in mapped and a.rec == b.rec and a.rec
                and a.bout and a.bout == b.bout and starts[a.start] == starts[b.start] == 1
                and {a.role, b.role} == {0, 1} and min(len(a.times), len(b.times)) >= 2
                and b.start < a.times[1] and a.times[1] != b.times[1]):
            continue
        store_slice(a, b, mapped, shifts, points, keep, tally)
    for a in rows:
        if a.line not in mapped or not a.complete or a.role is None or len(a.times) < 2:
            continue
        if any(z.start <= a.times[-1]+D('.1') and z.times[-1] >= a.start-D('.1')
               for z in rows if z.line != a.line):
            continue
        store_slice(a, None, mapped, shifts, points, refs, other)
    report('pairs', tally, keep)
    print('outside role started first', sum(e.answers[1] == 0 for e in keep))
    report('isolated', other, refs)
    allowed = {}
    for group in {x.group for x in keep}:
        held = [x for x in keep if x.group == group]
        candidates = [i for i, x in enumerate(refs) if x.group != group]
        # All overlaps of the original PCM crops have already been checked
        # to lie inside one block. Also exclude exact shared peak signatures.
        allowed[group] = [i for i in candidates if all(not collision(refs[i], x, shifts) for x in held)]
        for idx in allowed[group]:
            ref = refs[idx]
            assert all((ref.lines[0], i) not in shifts and (i, ref.lines[0]) not in shifts
                       for x in held for i in x.lines)
    if allowed:
        sizes = [len(v) for v in allowed.values()]
        counts = [len({refs[i].group for i in v}) for v in allowed.values()]
        print('eligible references', min(sizes), max(sizes), 'reference blocks', min(counts), max(counts))
    return keep, refs, allowed


if __name__ == '__main__':
    assemble(arguments())
