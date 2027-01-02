"""Retrospective S07 stereo direction screen for S19A forecast hits, not caller IDs."""

import sys
from bisect import bisect_left
from collections import Counter
from hashlib import file_digest, sha256
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS))
import stereo_caller_label as stereo

MANIFEST = '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'


def _marks(row):
    # Match #914's tag clock, including the available prefix of incomplete rows.
    times = [float(row['TsTo'])]
    for k in range(1, min(int(stereo.num(row['nClicks'])), 41)):
        gap = stereo.num(row[f'ICI{k}'])
        if gap <= 0:
            break
        times.append(times[-1] + gap)
    return times


def _audio(root, clip, hashes, row, line):
    path = root / f'{clip}.wav'
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != hashes[f'S07/{path.name}']:
            raise ValueError(f'Unexpected version of {path}')
        f.seek(0)
        x, fs = sf.read(f, always_2d=True)
    if fs != stereo.FS or x.shape[1] != 2:
        raise ValueError(f'{path}: expected 120 kHz stereo')
    if abs(len(x) - fs * (float(row['Duration']) + 1)) > 2.5:
        raise ValueError(f'{path}: length does not match S19A line {line}')
    return x


def _delays(x, sos, line, times, events):
    # Keep rejected marks in position: neither A4 nor B1 means the nth accepted click.
    y = sosfiltfilt(sos, x, axis=0)
    floor = np.median(np.abs(y), axis=0)
    delays = [None] * len(times)
    for j, t in enumerate(times):
        k = round((t - times[0] + .5) * stereo.FS)
        if k - 240 < 1200 or k + 241 > len(y) - 1200:
            continue
        lo = bisect_left(events, (t - .003,))
        hi = bisect_left(events, (t + .003,))
        if any(events[i][1] != line for i in range(lo, hi)):
            continue
        p = k - 240 + int(np.argmax(np.abs(y[k - 240:k + 241]).sum(axis=1)))
        if np.abs(x[p - 60:p + 61]).max() >= .999:
            continue
        if not (np.abs(y[p - 3:p + 4]).max(axis=0) > 10 * floor).all():
            continue
        delay, ncc, edge = stereo.delay_m1(y[p - 60:p + 60])
        if not edge and ncc >= stereo.NCC_MIN:
            delays[j] = delay
    return delays


def _measure(raw, root, hits):
    manifest = (EXPERIMENTS / 'stereo-caller-label.sha256').read_bytes()
    if sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError('Unexpected stereo-caller-label.sha256')
    hashes = {name: h for h, name in (s.split(maxsplit=1) for s in manifest.decode().splitlines())}
    # Infer the sequence join on the entire block, never on a forecast subset.
    rows = [dict(line=i, rec=raw[i]['REC'], whale=raw[i]['Whale']) for i in stereo.STEREO_LINES]
    clips = {c['line']: clip for clip, c in stereo.join_clips(rows)}
    # Other rows, even outside the forecast pieces or join, can mask a click.
    marks = {i: _marks(r) for i, r in raw.items() if r['Tag'] == 'sw061b'}
    events = sorted((t, i) for i, times in marks.items() for t in times)
    sos = butter(4, [2000, 45000], fs=stereo.FS, btype='bandpass', output='sos')
    targets = {b for _, b, _ in hits}
    delays = {}
    used = sorted(targets | {a for a, _, _ in hits})
    print('S07 clip IDs:', *sorted(clips[i] for i in used))
    for i in used:
        x = _audio(root, clips[i], hashes, raw[i], i)
        times = marks[i] if i in targets else marks[i][:4]
        delays[i] = _delays(x, sos, i, times, events)
    return delays


def _summary(delays):
    accepted = [d for d in delays if d is not None]
    return len(accepted), median(accepted) if len(accepted) >= stereo.MIN_CLICKS else None


def _fmt(value):
    return 'NA' if value is None else f'{value:.3f}'


def audit(raw, root, pairs):
    """Print per-hit directions and coverage by fast flag. `root` holds individual WAVs."""
    lines = stereo.STEREO_LINES
    hits = [(a, b, fast) for a, b, fast in pairs if a in lines and b in lines]
    delays = _measure(raw, root, hits) if hits else {}
    totals = Counter(fast for _, _, fast in pairs)
    counts = {False: Counter(), True: Counter()}
    print(f'S07 stereo: {len(delays)} distinct clips; delays and absolute differences in us')
    print('A B fast nA4 nB medA4 medB delta B1 abs(B1-medB) B1_consistent class strong')
    for a, b, fast in hits:
        na, da = _summary(delays[a][:4])
        nb, db = _summary(delays[b])
        first = delays[b][0]
        gap = None if first is None or db is None else abs(first - db)
        consistent = gap is not None and gap <= stereo.SAME
        delta = None if da is None or db is None else abs(da - db)
        if delta is None:
            label = 'unmeasured'
        elif delta > stereo.TWO:
            label = '>4'
        elif delta <= stereo.SAME:
            label = '<=2'
        else:
            label = 'unresolved'
        strong = label == '>4' and consistent
        c = counts[fast]
        c['joined'] += 1
        c[label] += 1
        c['B1_consistent'] += consistent
        c['strong'] += strong
        print(a, b, int(fast), na, nb, *map(_fmt, (da, db, delta, first, gap)),
              int(consistent), label, int(strong))
    for fast, c in counts.items():
        print(f'fast={int(fast)} hits={totals[fast]} outside={totals[fast] - c["joined"]}',
              *(f'{key}:{c[key]}' for key in ('joined', '>4', '<=2', 'unresolved',
                                              'unmeasured', 'B1_consistent', 'strong')))
