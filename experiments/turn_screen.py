"""Check #453 receiver selection against the #454 pairing rule. See turn-path-screen.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import turn_path as tp

PAIRS = [('119a', '119b', -1870161), ('078a', '078c', -2466838),
         ('090a', '090b', -1449715), ('091a', '091b', -2000202)]


def onsets(seq):
    return [np.array(sorted(a.t for a in seq if a.voice == v), dtype=np.int64)
            for v in ('1.0', '0.0')]


def recipients(root, rows, whale):
    def role(a):
        if a.voice == '1.0' and whale[a.line] == '1':
            return 'A'
        if a.voice == '0.0' and whale[a.line] not in ('', '1'):
            return 'B'
        return '?'
    accepted, links = set(), 0
    for left, right, delta in PAIRS:
        tags = ['sw'+left, 'sw'+right]
        marks = [[a for a in rows if a.tag == t] for t in tags]
        sensors, times = {}, {}
        for t, seq in zip(tags, marks):
            x = tp.sensors(root, t)
            if t in ('sw119b', 'sw090b'):
                x = x[:10*({'sw119b': 31620, 'sw090b': 32485}[t]-30)]
            sensors[t], times[t] = x, onsets(seq)
        clashes, pairs, counts = set(), [], Counter()
        for a in marks[0]:
            if not 3 <= a.n <= 41 or min(a.gaps) <= 0:
                continue
            for b in marks[1]:
                if a.n != b.n or min(b.gaps) <= 0:
                    continue
                if max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) > 2_000_000:
                    continue
                if role(a) == role(b) == 'A':
                    clashes.update((a.line, b.line))
                offset = b.t-a.t-delta*1_000_000
                if max(abs(offset), abs(offset+sum(b.gaps)-sum(a.gaps))) <= tp.NS//2:
                    pairs.append((a, b))
                    counts.update((a.line, b.line))
        total, retained = 0, Counter()
        for u, v in pairs:
            if any(counts[z.line] != 1 or z.line in clashes for z in (u, v)):
                continue
            if {role(u), role(v)} != {'A', 'B'}:
                continue
            total += 1
            b = u if role(u) == 'B' else v
            same = marks[tags.index(b.tag)]
            assert sum(m.t == b.t for m in same) == 1
            if any(0 < b.t-m.t <= 4*tp.NS and m.voice == '0.0' for m in same):
                continue
            for z in (u, v):
                for shift in (0, -60, 60):
                    if tp.forecast(sensors[z.tag], z.t//tp.TICK+shift, times[z.tag]) is None:
                        raise ValueError(f"Check #454 coverage for {z.line}")
            accepted.add(b.line)
            retained[b.tag] += 1
        links += total
        print(left, right, "links, B on first, B on second", total, retained[tags[0]], retained[tags[1]])
    if links != 158 or len(accepted) != 101:
        raise ValueError("Check #454 first")
    return accepted


def collect(root):
    file = root/'S19A'/'retag.csv'
    rows = list(tp.calls(file))
    with file.open(encoding='utf-8-sig', newline='') as f:
        whale = {i: r['Whale'] for i, r in enumerate(csv.DictReader(f), 2)}
    paired = recipients(root, rows, whale)
    out, expected = [], set()
    for short in tp.TAGS:
        tag = 'sw'+short
        day = [r for r in rows if r.tag[:5] == tag[:5]]
        seq = [r for r in day if r.tag == tag]
        expected.update(r.line for r in seq if r.line in paired)
        times = onsets(seq)
        x = tp.sensors(root, tag)
        rev = x * [1, 1, -1, 1]
        for a in seq:
            if a.voice != '0.0' or tp.exclude(a, seq, seq):
                continue
            screen = tp.exclude(a, day, seq)
            kind = 'paired' if a.line in paired else 'other' if screen == 'cross' else 'original'
            assert (kind == 'original') == (screen is None)
            predictions = [tp.forecast(w, a.t//tp.TICK+j, times) for w in (x, rev) for j in (0, -60)]
            if all(f is not None for f in predictions):
                out.append((a.line, tag, kind, np.array([f[1][:, 0] for f in predictions]).reshape(2, 2, 3)))
    assert expected == {i for i, _, kind, _ in out if kind == 'paired'}
    assert sum(k == 'original' for _, _, k, _ in out) == 769
    return sorted(out)


def summarize(rows):
    tags = ['sw'+t for t in tp.TAGS]
    for tag in tags:
        counts = Counter(k for _, t, k, _ in rows if t == tag)
        print(tag, 'original, paired, other', *[counts[k] for k in ('original', 'paired', 'other')])
    for index, label in enumerate(('first', 'corrected')):
        for panel in (['original'], ['original', 'paired'], ['original', 'paired', 'other']):
            groups = defaultdict(list)
            for i, tag, k, v in rows:
                if k in panel:
                    groups[tag].append(v[index])
            day = [t for t in tags if t in groups]
            stats = []
            for t in day:
                y, base, last = np.moveaxis(np.array(groups[t]), 2, 0)
                g, early = tp.gains(y, base).mean(0)
                stats.append([g, early, g-early, tp.gains(y, last)[:, 0].mean()])
            a = np.array(stats)
            leave = (a.sum(0)-a)/(len(day)-1)
            tail = tp.tail(a[:, 2])
            print(label, panel[-1], sum(map(len, groups.values())), len(day),
                  'G, early, difference, persistence-cut gain', *np.round(a.mean(0), 9))
            print('tail', tail, 'min omission G and difference',
                  *((day[leave[:, i].argmin()], round(float(leave[:, i].min()), 9)) for i in (0, 2)))
            print('development, later', *(round(a[[int(t in tags[:7]) == key for t in day], 0].mean(), 9)
                                          for key in (1, 0)))
            print('numeric gates', len(day) >= 6 and sum(map(len, groups.values())) >= 100
                  and (a[:, [0, 2]].mean(0) > 0).all() and (leave[:, [0, 2]] > 0).all() and tail <= .05)
            for t, v in zip(day, a):
                print(t, len(groups[t]), *np.round(v, 9))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    rows = collect(args.root)
    summarize(rows)
    if args.cases:
        with args.cases.open('w') as f:
            for i, tag, kind, data in rows:
                print(i, tag, kind, *(f"{x:.6f}" for x in data[:, :, :2].flat), sep='\t', file=f)
