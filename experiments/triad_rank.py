"""T-779. Recent feeding marks and persistence of depth neighbours."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
import rdata

NOR = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
READER = '37c3e363683d26770b45379d629a6904c5243be05a7e522eaa6de7847beab132'


class Row(NamedTuple):
    minute: int
    near: int
    middle: int
    far: int
    marked: int
    stayed: int
    p: float


def norway(path):
    if sha256(path.read_bytes()).hexdigest() != NOR:
        raise ValueError('Expected unmodified S148M')
    m = rdata.read_rda(path)['mtab']
    m['base'] = m.Session == 'Baseline'
    cols = ['Start_UTC', 'depth_first', 'base', 'nBUZZ']
    arrays = []
    for letter in 'abc':
        g = m[m.Tag_ID == 'sw05_199'+letter].sort_values('Start_UTC')
        a = g[cols].to_numpy(float, na_value=np.nan)
        assert len(a) and np.all(np.diff(a[:, 0]) == 60)
        arrays.append(a)
    return arrays


def gulf(path, directory, shift=0, threshold=31):
    # Use T-174's verified image and three traces directly.
    if sha256((directory/'gulf_ascent.py').read_bytes()).hexdigest() != READER:
        raise ValueError('Check T-174 reader')
    sys.path.insert(0, str(directory.resolve()))
    from gulf_ascent import gulf as read
    return [np.column_stack((u.source*60, u.depth, np.ones(len(u.source)), u.buzz))
            for u in read(path, offset=shift, threshold=threshold)]


def cases(tags, label):
    counts = Counter()
    # Index minutes from the first tag row, including that row as 1.
    for minute, t in enumerate(tags[0][:, 0], 1):
        tracks, marks = [], []
        for tag in tags:
            i = np.searchsorted(tag[:, 0], t, side='right')-1
            if i < 5 or i+2 >= len(tag) or t-tag[i, 0] >= 60:
                counts['clock edge'] += 1
                break
            hist = tag[i-5:i+1]
            if not np.isfinite(hist[:-1]).all() or not np.isfinite(hist[-1, 1]):
                counts['missing history'] += 1
                break
            if not np.all(hist[:, 2] == 1) or tag[i+2, 2] != 1 or not np.isfinite(tag[i+2, 1]):
                counts['session or follow-up'] += 1
                break
            marks.append(int(np.any(hist[1:4, 3] > 0)))
            tracks.append([*hist[-3:, 1], tag[i+2, 1]])
        if len(tracks) != 3:
            continue
        tracks = np.asarray(tracks)
        now = tracks[:, 2]
        u, m, d = np.argsort(now)
        if now[u] <= 50 or min(now[d]-now[m], now[m]-now[u]) < 20:
            counts['depth or separation'] += 1
            continue
        if marks[u] == marks[d]:
            counts['same flags'] += 1
            continue
        dist = abs(tracks-tracks[m])
        if dist[u, 2] == dist[d, 2] or dist[u, 3] == dist[d, 3]:
            counts['distance tie'] += 1
            continue
        n, f = (u, d) if dist[u, 2] < dist[d, 2] else (d, u)
        delta = (dist[f, :3]-dist[n, :3])/(1+dist[f, :3]+dist[n, :3])
        p = .5+.45*np.median(delta)
        counts['eligible'] += 1
        yield Row(minute, int(n), int(m), int(f), marks[n], int(dist[n, 3] < dist[f, 3]), float(p))
    assert sum(counts.values()) == len(tags[0])
    print(label, 'first rows', len(tags[0]), 'eligibility', dict(counts))


def losses(rows):
    x = np.asarray(rows)
    mark, y, p = x[:, 4:].T
    base, bonus = (y-p)**2, (y-p-.05)**2
    f = mark.mean()
    return np.array([base.mean(), np.where(mark, bonus, base).mean(),
                     np.where(mark, base, bonus).mean(), bonus.mean(),
                     (1-f)*base.mean()+f*bonus.mean()])


def margins(rows):
    scores = losses(rows)
    return np.delete(scores, 1)-scores[1]


def analyze(label, rows, fh):
    print(label, 'minutes / marked / retained / retained marked',
          len(rows), sum(r.marked for r in rows), sum(r.stayed for r in rows),
          sum(r.stayed*r.marked for r in rows))
    print('Brier history / cue / opposite / blanket / matched', np.round(losses(rows), 9))
    print('margins history / opposite / blanket / matched', np.round(margins(rows), 9))
    if fh:
        fh.writerows((label, *r) for r in rows)
    if label not in ('Norway', 'Gulf'):
        return
    one = np.asarray([margins(rows[:i]+rows[i+1:]) for i in range(len(rows))])
    print('single omissions, min and count <=0', np.round(one.min(axis=0), 9),
          np.sum(one <= 0, axis=0))
    for col, key in enumerate(('history', 'opposite', 'blanket', 'matched')):
        i = one[:, col].argmin()
        print('worst for', key, rows[i], round(float(one[i, col]), 9))
    # Count distinct nonempty sets of removed rows.
    omit = {tuple(i for i, r in enumerate(rows) if t <= r.minute < t+7)
            for t in range(rows[0].minute-6, rows[-1].minute+1)}
    omit.discard(())
    block = np.array([margins([r for i, r in enumerate(rows) if i not in cut])
                      for cut in sorted(omit) if len(cut) < len(rows)])
    print('7-minute deletions, total, min and count <=0', len(block),
          np.round(block.min(axis=0), 9), np.sum(block <= 0, axis=0))


def run(args, writer=None):
    if writer:
        writer.writerow(['record', *Row._fields])
    analyze('Norway', list(cases(norway(args.norway), 'Norway')), writer)
    for label, shift, level in [('Gulf', 0, 31), ('Gulf-1', -1, 31), ('Gulf+1', 1, 31),
                                ('Gulf36', 0, 36)]:
        analyze(label, list(cases(gulf(args.report, args.reader, shift, level), label)), writer)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('norway', type=Path)
    ap.add_argument('report', type=Path)
    ap.add_argument('--reader', type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument('--details', type=Path)
    args = ap.parse_args()
    if args.details:
        with args.details.open('w', newline='') as f:
            run(args, csv.writer(f, delimiter='\t'))
    else:
        run(args)
