"""File and recorder recognition on marked opening pulses."""
import argparse
import subprocess
from collections import Counter, defaultdict, namedtuple
from itertools import combinations
from hashlib import file_digest
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
Pulse = namedtuple('Pulse', 'x level rough')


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
        roles = {k: sheet.cell_value(k-1, 1) for k in rows}
        yield name, rows, roles, np.frombuffer(raw, '<i2').astype(float)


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
    x /= np.linalg.norm(x)
    return Pulse(x, 20*np.log10(dev.max()), np.sum(np.diff(x)**2))


def similarity(a, b):
    return max(abs(np.correlate(a.x, b.x, 'full')[105:136]))


Query = namedtuple('Query', 'file row t role peak background')


def build(root):
    candidates, gaps = [], {}
    counts = defaultdict(Counter)
    for name, rows, roles, audio in files(root):
        marks = np.array([v for row in rows.values() for v in row])
        count = counts[name[:5]]
        for i, row in rows.items():
            count['all'] += 1
            gaps[name, i] = np.diff(row)
            if roles[i] not in (0, 1) or len(row) < 4:
                count['role_or_short'] += 1
                continue
            t = row[0]
            peak, bg = pulse(audio, t), pulse(audio, t-2400)
            if (np.count_nonzero(abs(marks-t) <= 360) > 1 or
                    np.any(abs(marks-t+2400) <= 360) or not peak or not bg):
                count['quality'] += 1
                continue
            candidates.append(Query(name, i, t, int(roles[i]), peak, bg))
    blocked = set()
    for a, b in combinations(gaps, 2):
        if (a[0][:5] == b[0][:5] and a[0] != b[0] and len(gaps[a]) >= 3
                and len(gaps[a]) == len(gaps[b]) and max(abs(gaps[a]-gaps[b])) <= 120):
            blocked.update([a, b])
    kept = []
    for q in candidates:
        if (q.file, q.row) in blocked:
            counts[q.file[:5]]['duplicate'] += 1
        else:
            kept.append(q)
    for day, count in counts.items():
        print(day, dict(count))
    return sorted(kept, key=lambda q: (q.file, q.t, q.row))


def score(a, b):
    return [similarity(a.peak, b.peak), similarity(a.background, b.background),
            -abs(a.peak.level-b.peak.level), -abs(a.peak.rough-b.peak.rough)]


def top(matrix):
    return np.sort(matrix, axis=0)[-3:].mean(axis=0)


def wins(a, b):
    return np.where(abs(a-b) <= 1e-9, .5, a > b)


def tests(q, pool, audit=None):
    banks = defaultdict(list)
    for ref in pool:
        if ref.file != q.file or abs(ref.t-q.t) >= 300000:
            banks[ref.file, ref.role].append(score(q, ref))
    own = banks[q.file, q.role]
    h1 = []
    tracks, cells = defaultdict(list), {}
    for (name, role), matrix in banks.items():
        if q.file == name or len(matrix) < 3:
            continue
        if q.file[:6] == name[:6] and q.role == role and len(own) >= 3:
            n = min(len(own), len(matrix))
            h1.append(wins(top(own[:n]), top(matrix[:n])))
        ranked = top(matrix)
        tracks[name[:6], role].append(ranked)
        cells[name, role] = ranked[0]
    if h1:
        yield 1, np.mean(h1, axis=0)
    if q.file.startswith('sw140'):
        a, b = q.file[:6], ('sw140b' if q.file.startswith('sw140a') else 'sw140a')
        if all(len(tracks[tag, role]) >= 2 for tag in (a, b) for role in (0, 1)):
            if audit is not None:
                audit.append((q.file, q.role, cells))
            for h, role in [(2, q.role), (3, 1-q.role)]:
                yield h, wins(np.mean(tracks[a, role], axis=0), np.mean(tracks[b, role], axis=0))


def summaries(day, h, by_file):
    counts = Counter()
    data = {}
    for name, rows in sorted(by_file.items()):
        data[name] = np.mean(rows, axis=0)
        counts[name[:6]] += len(rows)
        print('file', h, name, len(rows), *np.round(data[name], 5))
    if not data:
        return

    def reduce(group):
        if h == 1:
            return np.mean(list(group.values()), axis=0)
        return np.mean([np.mean([v for name, v in group.items() if name[:6] == tag], axis=0)
                        for tag in counts], axis=0)

    for tag, n in sorted(counts.items()):
        part = [v for name, v in data.items() if name[:6] == tag]
        print('tag', h, tag, len(part), n, *np.round(np.mean(part, axis=0), 5))
    print('day', h, day, len(data), sum(counts.values()), *np.round(reduce(data), 5))
    if all(sum(name.startswith(t) for name in data) >= 2 for t in counts):
        for drop in data:
            kept = {k: v for k, v in data.items() if k != drop}
            print('omit', h, drop, *np.round(reduce(kept), 5))


def allocate(banks, side):
    """Pulse only. Keep all queries, relabel whole files on both sides."""
    scores = defaultdict(list)
    for name, role, cells in banks:
        picks = []
        for label in (role, 1-role):
            left = [v for (k, r), v in cells.items() if k in side and r == label]
            right = [v for (k, r), v in cells.items() if k not in side and r == label]
            if min(len(left), len(right)) < 2:
                return None
            lead = np.mean(left)-np.mean(right)
            picks.append(.5 if abs(lead) <= 1e-9 else float((lead > 0) == (name in side)))
        scores[name].append(picks)
    means = {k: np.mean(v, axis=0) for k, v in scores.items()}
    return np.mean([np.mean([v for k, v in means.items() if (k in side) == label], axis=0)
                    for label in (False, True)], axis=0)


def assignments(banks):
    names = sorted({name for name, _, _ in banks})
    actual = allocate(banks, set(k for k in names if k.startswith('sw140a')))
    trials = [allocate(banks, set(group)) for group in combinations(names, 4)]
    valid = np.array([v for v in trials if v is not None])
    print('groupings', len(valid), 'observed', *np.round(actual, 8),
          'tie or beat', *(valid >= actual-1e-9).sum(axis=0), 'max', *np.round(valid.max(axis=0), 5))


def earlier(day, pool):
    cells = defaultdict(list)
    for q in pool:
        cells[q.file, q.role].append(q)
    library, tests_late = [], []
    for rows in cells.values():
        library.extend(rows[:len(rows)//2])
        tests_late.extend(rows[len(rows)//2:])
    results = defaultdict(list)
    for q in tests_late:
        for h, val in tests(q, library):
            if h == 1:
                results[q.file].append(val)
    if results:
        print('earlier', day, len(results), sum(map(len, results.values())),
              *np.round(np.mean([np.mean(v, axis=0) for v in results.values()], axis=0), 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    queries = build(args.root)
    print('pulse background level roughness')
    for day in ('sw140', 'sw143'):
        pool = [q for q in queries if q.file.startswith(day)]
        results = defaultdict(lambda: defaultdict(list))
        audit = []
        for q in pool:
            for h, val in tests(q, pool, audit):
                results[h][q.file].append(val)
                if args.details:
                    print('query', h, q.file, q.row, q.role, *np.round(val, 5))
        for h, groups in sorted(results.items()):
            summaries(day, h, groups)
        earlier(day, pool)
        if audit:
            assignments(audit)


if __name__ == '__main__':
    main()
