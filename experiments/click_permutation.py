"""Assign four recorded clicks to four on another tag without inter-click times."""
import argparse
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import permutations, product
from math import comb, sqrt
from pathlib import Path
from statistics import median

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MS = 60
PERM = np.array(list(permutations(range(4))))
I, J = np.triu_indices(4, 1)


@dataclass
class View:
    lag: np.ndarray
    direct: np.ndarray
    long: np.ndarray
    similarity: np.ndarray
    level: np.ndarray
    flags: str


def pins(filename):
    return {Path(name).name: digest for digest, name in
            (row.split() for row in (HERE / filename).read_text().splitlines())
            if Path(name).name.startswith('sw140')}


def checked(path, digest):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'Check input bytes for {path.name}')
    return path


def sheets(root, hashes):
    calls, roles = {}, {}
    for filename, h in sorted(hashes.items()):
        if not filename.endswith('.xls'):
            continue
        path = checked(root / filename, h)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            n, role, _, _, *times = sheet.row_values(i)
            ticks = np.array([round(v*60000) for v in times if v != ''])
            if n != len(ticks) or not np.all(np.diff(ticks) > 0):
                raise ValueError(f'check {filename} row {i+1}')
            calls[path.stem, i+1] = ticks
            roles[path.stem, i+1] = str(int(role)) if role in (0, 1) else "?"
    return calls, roles


def links(calls):
    """T-202 timing and mutual uniqueness, across all supplied sheets."""
    a = [k for k in calls if k[0].startswith('sw140a') and len(calls[k]) >= 4]
    b = [k for k in calls if k[0].startswith('sw140b') and len(calls[k]) >= 4]
    by_window, degree = defaultdict(list), Counter()
    for x, y in product(a, b):
        if len(calls[x]) != len(calls[y]):
            continue
        delta = calls[y]-calls[x]
        if max(abs(np.diff(delta))) <= 2*MS:
            degree.update((x, y))
            by_window[x[0], y[0]].append((x, y, int(delta[0])))
    print('rows, >=4, candidate pairs', len(calls), len(a)+len(b), sum(map(len, by_window.values())))
    for window, group in by_window.items():
        one = [(x, y, z) for x, y, z in group if degree[x] == degree[y] == 1]
        keep = []
        if len(one) >= 4:
            for x, y, z in one:
                others = [lag for u, _, lag in one if u != x]
                if abs(z-median(others)) <= 15*MS:
                    keep.append((x, y))
        print('timing', *window, 'candidates unique kept', len(group), len(one), len(keep))
        if keep:
            yield window, sorted(keep, key=lambda link: calls[link[0]][0])


def normalize(x):
    n = np.linalg.norm(x)
    if n == 0:
        raise ValueError('zero energy')
    return x/n


def shape(x, y):
    # 121 samples. Index 120 is zero lag.
    return abs(np.correlate(x, y, 'full')[105:136]).max()


def delay(segment):
    x = normalize(segment-segment.mean())
    corr = np.correlate(x, x, 'full')[719+120:719+480]
    return normalize(abs(corr).reshape(60, 6).max(axis=1))


def features(audio, ticks, other):
    lags, snippets, longer, levels = [], [], [], []
    seen, flags = set(), set()
    for t in ticks[:4]:
        if t < 20*MS or t+12*MS >= len(audio):
            raise ValueError('edge')
        local = audio[t-120:t+121]
        dev = abs(local-local.mean())
        pos = t-120+dev.argmax()
        if pos in seen:
            raise ValueError('shared peak')
        seen.add(pos)
        if dev.max() < 3*audio[t-1200:t-300].std():
            flags.add('W')
        if abs(audio[t-240:t+721]).max() >= .999*32768:
            flags.add('C')
        if np.any(abs(other-t) <= 15*MS) or np.any((ticks != t) & (abs(ticks-t) <= 15*MS)):
            flags.add('N')
        x = audio[pos-120:pos+600]
        longer.append(normalize(x-x.mean()))
        lags.append(delay(x))
        z = audio[pos-60:pos+61]
        snippets.append(normalize(z-z.mean()))
        # Amplitude relative to the mean of the 241 samples around the mark.
        levels.append(np.log(dev.max()))
    within = np.zeros((4, 4))
    for i, j in zip(I, J):
        within[i, j] = within[j, i] = shape(snippets[i], snippets[j])
    return View(np.array(lags), np.array(snippets), np.array(longer), within, levels-np.mean(levels),
                ''.join(sorted(flags)))


def score(a, b):
    """The correct B order is used only to grade all 24 competing assignments."""
    lag = a.lag @ b.lag.T
    direct = np.array([[shape(x, y) for y in b.direct] for x in a.direct])
    rel = a.similarity[I, J] - b.similarity[PERM[:, I], PERM[:, J]]
    level = a.level - b.level[PERM]
    table = np.column_stack((lag[np.arange(4), PERM].sum(axis=1),
                             direct[np.arange(4), PERM].sum(axis=1),
                             -(rel**2).sum(axis=1), -(level**2).sum(axis=1)))
    rank = (table >= table[0]-1e-9).sum(axis=0)
    tied = (table >= table.max(axis=0)-1e-9).sum(axis=0) > 1
    best = PERM[table.argmax(axis=0)]
    right = (best == np.arange(4)).sum(axis=1)
    right[tied] = 0
    return rank, right, best[0] if not tied[0] else None


def summarize(label, records):
    print(label, 'links', len(records))
    if not records:
        return
    ranks, positions, _ = zip(*(score(a, b) for a, b in records))
    hits = np.array(ranks) == 1
    print(' exact', *hits.sum(axis=0), 'positions', *np.sum(positions, axis=0),
          'median rank', *np.median(ranks, axis=0))
    if len(records) >= 2:
        control = []
        for k in range(1, len(records)):
            control.append(sum(score(a, records[(i+k) % len(records)][1])[0][0] == 1
                               for i, (a, _) in enumerate(records)))
        print(' false pair exact', *control, 'mean', round(float(np.mean(control)), 3))
        remaining = hits.sum(axis=0)-hits
        print(' exact after deletion min', *remaining.min(axis=0), 'max', *remaining.max(axis=0))


def path_score(a, b):
    """Compare A_i * B_j to A_j * B_i for every proposed assignment."""
    conv = np.array([[normalize(np.convolve(x, y)) for y in b] for x in a])
    values = np.zeros(24)
    for i, j in zip(I, J):
        # For p assigning A to B indices, compare products (i,p[j]), (j,p[i]).
        sims = np.zeros((4, 4))
        for u, v in permutations(range(4), 2):
            sims[u, v] = abs(np.correlate(np.pad(conv[i, v], 15), conv[j, u], 'valid')).max()
        values += sims[PERM[:, i], PERM[:, j]]
    ranks = sum(values >= values[0]-1e-9)
    best = values.argmax()
    fixed = sum(PERM[best] == PERM[0]) if sum(values >= values[best]-1e-9) == 1 else 0
    return ranks, fixed, values[0]-max(values[1:]), values[0]


def path_checks(pairs):
    response = np.zeros(43)
    response[[0, 12, 42]] = [1., -.5, .3]
    for kind in ['direct', 'long']:
        records = [(getattr(a, kind), getattr(b, kind)) for x, y, a, b in pairs]
        scores = []
        full, crop = [], []
        for (x, y, a, b), (left, right) in zip(pairs, records):
            z = path_score(left, right)
            print('path', kind, x[1], y[1], 'rank positions margin',
                  z[0], z[1], round(z[2], 7))
            scores.append(z)
            synthetic = np.array([np.convolve(q, response) for q in left])
            full.append(path_score(left, synthetic))
            crop.append(path_score(left, synthetic[:, :-42]))
        print('synthetic', kind, 'full, cropped, max absolute deviation of full sum from six',
              sum(z[0] == 1 for z in full), sum(z[0] == 1 for z in crop),
              max(abs(z[-1]-6) for z in full))
        masks = {'all': [True]*len(pairs),
                 'unclipped': ['C' not in a.flags+b.flags for _, _, a, b in pairs],
                 'omit #485': [not (x[0] == 'sw140a_Coda_15' and x[1] in (7, 13))
                               for x, _, _, _ in pairs]}
        for label, mask in masks.items():
            rows = [z for z, take in zip(scores, mask) if take]
            if not rows:
                continue
            active = [p for p, take in zip(records, mask) if take]
            control = [sum(path_score(a, active[(i+k) % len(active)][1])[0] == 1
                           for i, (a, _) in enumerate(active))
                       for k in range(1, len(active))]
            print('path result', kind, label, 'n exact positions', len(rows),
                  sum(z[0] == 1 for z in rows), sum(z[1] for z in rows),
                  'median rank', median(z[0] for z in rows),
                  'rotation hits', *control)


def focal_checks(pairs, roles):
    groups = defaultdict(list)
    for x, y, a, b in pairs:
        groups[roles[x]+roles[y]].append((a, b))

    def hits(a, b):
        return np.array([score(a, b)[0][0] == 1, path_score(a.long, b.long)[0] == 1])

    single = []
    print('focal columns: pulse lag, long path')
    for key, seq in sorted(groups.items()):
        direct = [hits(a, b) for a, b in seq]
        if key in ('10', '01'):
            single.extend(direct)
        false = [hits(a, b) for i, (a, _) in enumerate(seq)
                 for j, (_, b) in enumerate(seq) if i != j]
        print('credits', key, 'n, hits', len(seq), *np.sum(direct, axis=0),
              'false n, hits', len(false), *(np.sum(false, axis=0) if false else ('NA',)))
    print('single credit n, hits', len(single),
          *(np.sum(single, axis=0) if single else ('NA',)))


def reference():
    """Independent uniform permutations and independent common-rate trials only."""
    def tail(n, k, p):
        return sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(k, n+1))

    def invert(k, probability):
        lo, hi = 0., 1.
        for _ in range(60):
            mid = (lo+hi)/2
            if tail(19, k, mid) < probability:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2

    counts = Counter(int(sum(p == PERM[0])) for p in PERM)
    ways = [1]
    for _ in range(19):
        out = [0]*(len(ways)+4)
        for i, n in enumerate(ways):
            for j, m in counts.items():
                out[i+j] += n*m
        ways = out
    print('uniform exact mean and tail', 19/24, tail(19, 2, 1/24))
    print('uniform positions mean, SD and tail', 19, sqrt(19), sum(ways[20:])/24**19)
    print('exact 95% interval', invert(2, .025), invert(3, .975))
    for p in (.25, .30):
        print('both count gates alone', p, tail(9, 3, p)*tail(10, 3, p))
    print('neither of two hits has single credit', comb(11, 2)/comb(19, 2))


def perturb(audio, calls, x, y):
    """Move snippet centers after the original peak search, without reselecting peaks."""
    def profiles(key):
        result = []
        signal = audio[key[0]]
        for t in calls[key][:4]:
            window = signal[t-120:t+121]
            pos = t-120+abs(window-window.mean()).argmax()
            result.append([delay(signal[pos+k-120:pos+k+600]) for k in range(-3, 4)])
        return np.asarray(result)

    a, b = profiles(x), profiles(y)
    # Precompute each dot product for all shifts of both peaks.
    table = np.einsum('isk,jtk->ijst', a, b)

    def margins(shifts):
        scores = sum(table[i, PERM[:, i], shifts[:, i, None],
                           shifts[:, 4+PERM[:, i]]] for i in range(4))
        return scores[:, 0]-scores[:, 1:].max(axis=1)

    same = np.repeat(np.arange(7)[:, None], 8, axis=1)
    both = margins(same)
    same[:, :4] = 3
    print('shift margins', x[1], y[1], 'both', *both, 'B only', *margins(same))
    # Enumerate 5^8 shifts in 125 batches of 5^5. The reference order must win outright.
    suffix = np.array(list(product(range(1, 6), repeat=5)))
    changes = np.empty((len(suffix), 8), int)
    changes[:, 3:] = suffix
    kept = 0
    for prefix in product(range(1, 6), repeat=3):
        changes[:, :3] = prefix
        kept += int((margins(changes) > 1e-9).sum())
    print('independent offsets', x[1], y[1], 'wins losses', kept, 5**8-kept)


def rotation_check(windows):
    """Re-pair entire B series while keeping their four clicks in order."""
    def totals(group, k):
        sums = np.zeros(9, dtype=int)
        for i, (a, _) in enumerate(group):
            b = group[(i+k) % len(group)][1]
            rank, fixed, _ = score(a, b)
            sums[:4] += rank == 1
            sums[4:8] += fixed
            sums[8] += path_score(a.long, b.long)[0] == 1
        return sums

    if list(map(len, windows)) != [9, 10]:
        raise ValueError('Review requires the two original windows')
    first, second = [np.array([totals(g, k) for k in range(len(g))]) for g in windows]
    observed = first[0]+second[0]
    if list(observed) != [2, 1, 3, 3, 20, 25, 26, 30, 4]:
        raise ValueError('Original primary or long-window results changed')
    reference()
    false = (first[1:, None, :]+second[None, 1:, :]).reshape(72, 9)
    names = ['delay', 'direct', 'within', 'level']
    labels = [s+' '+n for s in ('exact', 'positions') for n in names]+['long exact']
    for j, label in enumerate(labels):
        exceed = int((false[:, j] >= observed[j]).sum())
        print('rotations', label, 'first', *first[:, j], 'second', *second[:, j],
              'pooled mean, >=, rank fraction', false[:, j].mean(), exceed, (1+exceed)/73)


def run(root, calls, hashes, roles=None, review=False):
    windows = []
    pooled = []
    for window, pairs in links(calls):
        views, signals = {}, {}
        for filename in window:
            name = filename+'.flac'
            path = checked(root / name, hashes[name])
            raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-'])
            audio = np.frombuffer(raw, '<i2').astype(float)
            if review:
                signals[filename] = audio
            for key in {k for pair in pairs for k in pair if k[0] == filename}:
                other = np.concatenate([ts for k, ts in calls.items() if k[0] == filename and k != key])
                try:
                    views[key] = features(audio, calls[key], other)
                except ValueError as ex:
                    print('abstain', key, ex)
        records, path_data = [], []
        for x, y in pairs:
            if x not in views or y not in views:
                continue
            a, b = views[x], views[y]
            ranks, right, winner = score(a, b)
            order = 'tie' if winner is None else ''.join(str(i+1) for i in winner)
            if review and ranks[0] == 1:
                perturb(signals, calls, x, y)
            if roles and ranks[0] == 1:
                print('lag hit and focal flags', x[1], y[1], roles[x], roles[y])
            print('rows', x[1], y[1], a.flags or '-', b.flags or '-', order,
                  'ranks', *ranks, 'positions', *right)
            records.append((a, b))
            path_data.append((x, y, a, b))
        summarize('window', records)
        summarize('unclipped', [(a, b) for a, b in records if 'C' not in a.flags+b.flags])
        summarize('strict', [(a, b) for a, b in records if not (a.flags+b.flags)])
        if roles and path_data:
            path_checks(path_data)
            focal_checks(path_data, roles)
        pooled.extend(records)
        if review:
            windows.append(records)
    if review:
        rotation_check(windows)
    if pooled:
        h = np.array([score(a, b)[0] == 1 for a, b in pooled])
        e = h.sum(axis=0)-h
        print('pooled', len(pooled), 'exact', *h.sum(axis=0),
              'positions', *np.sum([score(a, b)[1] for a, b in pooled], axis=0),
              'min lead after deletion', *(e[:, :1]-e[:, 1:]).min(axis=0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--review', action='store_true')
    args = parser.parse_args()
    root = args.root / 'S04'
    short = pins('sensor-shape.sha256')
    hashes = pins('inputs.sha256') | short
    calls, roles = sheets(root, hashes)
    print('columns: lag, direct, relative shape, level')
    print('primary')
    run(root, calls, hashes, roles, args.review)
    print('seven sheets only')
    run(root, {k: v for k, v in calls.items() if k[0]+'.xls' in short}, hashes)
