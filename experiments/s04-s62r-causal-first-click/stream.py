"""Replay 20 ms PCM frames. Only Detector.feed and its callees see live data."""
import argparse
import csv
import hashlib
import json
import struct
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import thread_time_ns

import numpy as np
import soundfile as sf
import xlrd

ROOT = Path(__file__).resolve().parents[1]
GRID = [(r, q) for r in (None, 2, 3, 4, 6, 8)
        for q in (12, 16, 20, 24, 32, 48, 64, 96, 128, float("inf"))]
TOL = .002 + 1e-12


def roster(may, remote):
    files = []
    for manifest, base in [('inputs', may), ('may-audio', may), ('paired-opening', remote)]:
        for line in (ROOT / (manifest + '.sha256')).read_text().splitlines():
            digest, name = line.split()
            if not name.startswith(('S04/', 'Remote/')):
                continue
            path = base / Path(name).name
            with path.open('rb') as handle:
                if hashlib.file_digest(handle, 'sha256').hexdigest() != digest:
                    raise ValueError(name)
            files.append(path)
    assert len(files) == 120
    dev, test, far = [], [], []
    year, number, group = '', -10, -1
    for path in sorted(files, key=lambda x: x.name):
        if path.suffix == '.flac':
            (dev if path.name.startswith('sw140') else test).append(path)
        elif path.suffix == '.WAV':
            now, index = path.stem[:6], int(path.stem[7:10])
            if now != year or index - number > 3:
                group += 1
            if group % 2 and group not in (13, 15):
                far.append(path)
            year, number = now, index
    assert (len(dev), len(test), len(far)) == (18, 9, 9)
    return dev, test, far


def reference(path, duration):
    sheet = xlrd.open_workbook(str(path.with_suffix('.xls'))).sheet_by_index(0)
    may = path.suffix == '.flac'
    rows, excluded = {}, 0
    for i in range(int(may), sheet.nrows):
        marks = [c.value for c in sheet.row(i)[4 if may else 0:] if c.ctype == xlrd.XL_CELL_NUMBER]
        if marks:
            if len(marks) >= 3 and 0 <= marks[0] < marks[1] < marks[2] < duration:
                rows[i + 1] = marks
            else:
                excluded += 1
    return rows, excluded


def ratio(a, b):
    return max(a, b) / min(a, b)


class Tracks:
    def __init__(self, r, q, rate):
        self.r, self.q, self.rate = r, q, rate
        self.active = []
        self.sent = []

    def add(self, peak, due):
        t, level, strength = peak
        self.active = [(last, new) for last, new in self.active
                       if t - last[0] <= self.rate * 55 // 100]
        options = [(ratio(level, last[1]), -last[0], i)
                   for i, (last, _) in enumerate(self.active)]
        distance, _, i = min(options, default=(float('inf'), 0, -1))
        if i < 0 or (self.r is not None and distance > self.r):
            self.active.append((peak, True))
            return
        last, opening = self.active[i]
        self.active[i] = (peak, False)
        if opening and t - last[0] >= self.rate // 40 and min(strength, last[2]) >= self.q:
            self.sent.append((last[0], t, due))


class Detector:
    def __init__(self, rate, settings):
        self.size = rate // 50
        self.offset = 0
        self.prev = 0.
        self.last = -rate
        self.arms = [Tracks(r, q, rate) for r, q in settings]

    def feed(self, frame):
        assert len(frame) == self.size
        delta = np.empty_like(frame)
        delta[0] = frame[0] - self.prev
        np.subtract(frame[1:], frame[:-1], out=delta[1:])
        self.prev = frame[-1]
        np.abs(delta, out=delta)
        k = int(delta.argmax())
        t = self.offset + k
        self.offset += self.size
        if t - self.last <= self.size // 2:
            return None
        level = float(delta[k])
        mid = self.size // 2
        delta.partition((mid - 1, mid))
        median = float(delta[mid - 1] + delta[mid]) / 2
        strength = level / max(1e-12, median / .67448975)
        if strength < 12:
            return None
        self.last = t
        peak = (t, level, strength)
        for arm in self.arms:
            arm.add(peak, self.offset + self.size)
        return peak


def replay(audio, rate, settings, timed=False):
    detector = Detector(rate, settings)
    peaks, worst = [], 0
    n = detector.size
    for end in range(n, len(audio) + 1, n):
        frame = audio[end-n:end].copy()
        if timed:
            start = thread_time_ns()
        peak = detector.feed(frame)
        if timed:
            worst = max(worst, thread_time_ns() - start)
        if peak:
            peaks.append(peak)
    return peaks, [a.sent for a in detector.arms], worst


def score(rows, peaks, sent, rate, detail=False):
    matched, hits = set(), set()
    stats = Counter(alarms=len(sent), hits=0, late=0, false=0)
    levels = {p: a for p, a, _ in peaks}
    positions = list(levels)
    labels = {}
    for a, b, due in sent:
        matches = []
        for i, marks in rows.items():
            if i in matched:
                continue
            x, y = abs(a/rate - marks[0]), abs(b/rate - marks[1])
            if max(x, y) <= TOL:
                matches.append((x+y, i))
        timely = False
        if matches:
            _, i = min(matches)
            matched.add(i)
            timely = due/rate < rows[i][2]
            if timely:
                hits.add(i)
            stats['hits' if timely else 'late'] += 1
            labels[i] = 'hit' if timely else 'late'
        else:
            stats['false'] += 1
        if detail:
            later = positions[bisect_right(positions, b):bisect_right(positions, a+rate*55//100)]
            if any(ratio(levels[a], levels[p]) < ratio(levels[a], levels[b]) for p in later):
                stats['changed'] += 1
                stats['changed_hit'] += int(timely)
    if detail:
        seconds = [p/rate for p in positions]
        for i, row in rows.items():
            dense = any(row[0]-.55 <= t <= row[2] for j, other in rows.items() if i != j for t in other)
            kind = 'dense' if dense else 'quiet'
            stats[kind] += 1
            stats[kind + '_hit'] += int(i in hits)
            if i not in matched:
                stats[kind + '_abstain'] += 1
                one = bisect_left(seconds, row[0]-TOL)
                two = max(one+1, bisect_left(seconds, row[1]-TOL))
                both = two < len(seconds) and seconds[one] <= row[0]+TOL and seconds[two] <= row[1]+TOL
                stats['ungrouped' if both else 'missing'] += 1
                labels[i] = 'ungrouped' if both else 'missing'
    return stats, hits, labels


def load(path):
    audio, rate = sf.read(path, always_2d=True)
    assert rate == (60000 if path.suffix == '.flac' else 96000)
    return audio[:, 0], rate


def calibrate(dev):
    totals = [Counter() for _ in GRID]
    for path in dev:
        audio, rate = load(path)
        peaks, outputs, _ = replay(audio, rate, GRID)
        rows, _ = reference(path, len(audio)/rate)
        for acc, sent in zip(totals, outputs):
            acc.update(score(rows, peaks, sent, rate)[0])
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['ratio', 'threshold', 'hits', 'false', 'late'])
    for (r, q), s in zip(GRID, totals):
        writer.writerow([r or 'gap', q, s['hits'], s['false'], s['late']])
    cap = totals[GRID.index((None, 16))]['false']
    chosen = []
    for gap in (True, False):
        choices = [(-s['hits'], s['false'], -q, r) for (r, q), s in zip(GRID, totals)
                   if (r is None) == gap and s['false'] <= cap]
        _, _, neg, r = min(choices)
        chosen.append((r, -neg))
    print('frozen', chosen, 'cap count', cap, file=sys.stderr, flush=True)
    return chosen


def prefix(outputs, stop, rate):
    return tuple(b''.join(struct.pack('<qqq', *e) for e in sent if e[2]/rate < stop)
                 for sent in outputs)


def mutate(job):
    path, settings, outputs = job
    audio, rate = load(path)
    rows, _ = reference(path, len(audio)/rate)
    n = rate // 50
    changed = np.empty_like(audio)
    nonempty = 0
    for row in rows.values():
        stop = row[2]
        cut = int(stop * rate)
        cut += int(cut/rate < stop)
        assert (cut-1)/rate < stop <= cut/rate
        changed[:cut] = audio[:cut]
        changed[cut:] = np.where(audio[cut:] > 0, -1., 1.)
        end = ((cut+n-1)//n+2)*n
        _, altered, _ = replay(changed[:end], rate, settings)
        expected = prefix(outputs, stop, rate)
        if expected != prefix(altered, stop, rate):
            raise RuntimeError(f'causality failure in {path.name}')
        nonempty += int(any(expected))
    print('mutation', path.stem, len(rows), nonempty, file=sys.stderr, flush=True)
    return len(rows), nonempty


def fault_counts(audio, rate, rows, peaks, outputs, settings):
    """Offline sensitivity only. Never feed future samples into the live detector."""
    def count(sent):
        stats, hits, _ = score(rows, peaks, sent, rate)
        return {k: stats[k] for k in ('hits', 'late', 'false')}, hits

    result = {}
    if rate == 96000:
        unique = {}
        for i, marks in rows.items():
            unique.setdefault(tuple(marks), i)
        kept = {i: rows[i] for i in unique.values()}
        result['rows'] = len(kept)
        for key, sent in zip(('gap', 'level'), outputs):
            stats, _, _ = score(kept, peaks, sent, rate, True)
            result[key] = {k: stats[k] for k in ('hits', 'late', 'false', 'dense', 'dense_hit')}
        return result

    high = np.flatnonzero(np.abs(audio) >= .999).tolist()
    half = rate // 2000
    flagged = {t for t, _, _ in peaks
               if bisect_right(high, t + half) - bisect_left(high, t - half) >= 2}
    result['file_flag'] = any(b - a <= 2*half for a, b in zip(high, high[1:]))
    result['flagged_peaks'] = len(flagged)
    # Same opportunity screen for both arms, including misses without a peak.
    safe = {i for i, marks in rows.items()
            if all(sum(abs(j/rate - mark) <= .0025 + 1e-12 for j in high) < 2
                   for mark in marks[:2])}
    result['safe_rows'] = len(safe)
    for key, sent, (r, q) in zip(('gap', 'level'), outputs, settings):
        original, hits = count(sent)
        clean = [e for e in sent if e[0] not in flagged and e[1] not in flagged]
        dirty = [e for e in sent if e[0] in flagged or e[1] in flagged]
        # Check that separate matching does not reassign a row across strata.
        a, kept_hits = count(clean)
        b, removed_hits = count(dirty)
        assert kept_hits.isdisjoint(removed_hits) and kept_hits | removed_hits == hits
        assert all(a[k] + b[k] == v for k, v in original.items())
        track = Tracks(r, q, rate)
        frame = rate // 50
        for peak in peaks:
            if peak[0] not in flagged:
                track.add(peak, (peak[0] // frame + 2) * frame)
        result[key] = dict(flagged=b, veto=a, regroup=count(track.sent)[0],
                           safe_hits=len(hits & safe))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('may', type=Path)
    parser.add_argument('remote', type=Path)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--cases', type=Path, help='private row-level audit CSV')
    parser.add_argument('--faults', type=Path, help='optional post-hoc JSON report')
    args = parser.parse_args()
    faults = {}
    panels = roster(args.may, args.remote)
    settings = calibrate(panels[0])
    if args.faults and settings != [(None, 16), (4, 128)]:
        raise ValueError('unexpected calibration')
    jobs, cases, worst = [], [], 0
    for paths in panels:
        for path in paths:
            audio, rate = load(path)
            peaks, outputs, cpu = replay(audio, rate, settings, True)
            worst = max(worst, cpu)
            rows, excluded = reference(path, len(audio)/rate)
            counts = dict(samples=len(audio), rows=len(rows), excluded=excluded, peaks=len(peaks))
            sets, labels = [], []
            for arm, sent in zip(('gap', 'level'), outputs):
                stats, hits, status = score(rows, peaks, sent, rate, True)
                counts[arm] = {k: v for k, v in stats.items() if v}
                sets.append(hits)
                labels.append(status)
            counts['both'] = len(sets[0] & sets[1])
            print(path.stem, json.dumps(counts, sort_keys=True), flush=True)
            cases.extend((path.stem, i, labels[0][i], labels[1][i]) for i in rows)
            jobs.append((path, settings, outputs))
            if args.faults:
                faults[path.stem] = fault_counts(audio, rate, rows, peaks, outputs, settings)
    print('max CPU ns', worst, file=sys.stderr, flush=True)
    if worst > 20_000_000:
        raise RuntimeError('compute slot exceeded')
    if args.cases:
        with args.cases.open('w') as out:
            csv.writer(out).writerows([('file', 'row', 'gap', 'level'), *cases])
    with ProcessPoolExecutor(args.workers) as pool:
        checks = list(pool.map(mutate, jobs))
    print('mutation rows, nonempty', *map(sum, zip(*checks)), file=sys.stderr)
    if args.faults:
        args.faults.write_text(json.dumps(faults, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
