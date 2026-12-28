"""Independent source recount. Python 3.12 + NumPy, no PyTorch or primary imports."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from math import comb, lcm
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit('Run without optimization. This checker uses assertions.')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        yield from csv.DictReader(handle, delimiter='\t' if path.suffix == '.tsv' else ',')


def ranks(n, seed):
    """Independent CPU permutation check for these table sizes. Rank by original row."""
    nums = np.random.RandomState(seed).randint(0, 2**32, size=n, dtype=np.uint32)
    ids = list(range(n))
    for i, x in enumerate(nums):
        j = i + int(x) % (n - i)
        ids[j], ids[i] = ids[i], ids[j]
    result = [None] * n
    for rank, i in enumerate(ids):
        result[i] = rank
    return result


def role(i, n):
    return ('train' if i < 7*n//10 else 'val' if i < 7*n//10 + 3*n//20 else 'test')


def day(filename):
    return datetime.strptime(filename.split('_')[-2], '%Y%m%d').date()


def check_groups(out, clips, files, short):
    # Connect same days across sources, then contiguous runs within each study.
    anchors, dates = {}, defaultdict(set)
    for name in set(clips) | set(files) | set(short):
        dates[name.split('_')[0]].add(day(name))
    for d in sorted(set.union(*dates.values())):
        prior = d - timedelta(days=1)
        anchors[str(d)] = anchors[str(prior)] if any({prior, d} <= v for v in dates.values()) else str(d)
    groups = defaultdict(Counter)
    for length, data in ((240, files), (30, short)):
        for f, r in data.items():
            groups[anchors[str(day(f))]][length, r['Dataset']] += 1
    # Same squared-share objective using integers and comparing full post-insertion loss.
    size = sum(groups.values(), Counter())
    scale = lcm(*size.values())
    w = {k: (scale // size[k]) ** 2 for k in size}
    grid = [Counter() for _ in range(7)]
    order = sorted(groups, key=lambda b: (-sum(w[k]*v*v for k, v in groups[b].items()), b))
    assignment = {}
    for b in order:
        def delta(j):
            return sum(w[k] * ((grid[j][k] + v)**2 - grid[j][k]**2) for k, v in groups[b].items())
        j = min(range(7), key=delta)
        grid[j] += groups[b]
        assignment[b] = j

    seen = Counter()
    alt, labels, renumber = {}, Counter(), {}
    for filename, length, data in [('parents.csv', 240, files), ('thirty.csv', 30, short)]:
        for i, (f, record) in enumerate(zip(data, read(out / filename), strict=True), 2):
            d = str(day(f))
            assert record['day'] == d and record['block'] == anchors[d] and int(record['row']) == i
            assert int(record['fold']) == assignment[anchors[d]]
            assert alt.setdefault(anchors[d], record['alt']) == record['alt']
            cell = (length, data[f]['Dataset'])
            assert renumber.setdefault((cell, record['fold']), record['alt']) == record['alt']
            assert renumber.setdefault((cell, 'inverse', record['alt']), record['fold']) == record['fold']
            for scheme in ('fold', 'alt'):
                labels[scheme, cell, int(record[scheme]), data[f]['Label']] += 1
            seen[length, data[f]['Dataset'], d, data[f]['Label']] += 1
    count = 0
    for r in read(out / 'days.csv'):
        k = (int(r['seconds']), r['source'], r['day'])
        assert (r['block'], int(r['fold'])) == (anchors[k[-1]], assignment[anchors[k[-1]]])
        assert r['alt'] == alt[r['block']]
        for y, col in enumerate(('neg', 'pos')):
            assert int(r[col]) == seen.pop((*k, str(y)), 0)
        count += 1
    assert not seen
    for name, scheme in [('support', 'fold'), ('renumbered', 'alt')]:
        for r in read(out / (name + '.csv')):
            t = int(r['test_fold'])
            ids = [i for i in range(7) if ('test' if i == t else 'val' if (i-t) % 7 == 1
                                             else 'train') == r['role']]
            cell = int(r['seconds']), r['source']
            for y, col in [('0', 'neg'), ('1', 'pos')]:
                assert sum(labels[scheme, cell, i, y] for i in ids) == int(r[col])
    print('days', len(anchors), 'blocks in use', len(assignment), 'verified calendar rows', count)
    return anchors


def check_parents(pam, runs, out):
    def by_name(path):
        return {r['FileName']: r for r in read(path)}
    files = by_name(pam / '4minDataset.csv')
    short = by_name(pam / '30secDataset.csv')
    n = len(files)
    for seed, name in enumerate(('hc', 'vae')):
        folds = by_name(runs / (name + '-dataset.csv'))
        assert folds.keys() == files.keys()
        for f, z in zip(files, ranks(n, seed), strict=True):
            assert folds[f]['split'] == role(z, n)
            assert (files[f]['Label'], files[f]['Dataset']) == (folds[f]['Label'], folds[f]['Dataset'])
    print('split checks', 2*n)
    clips = [r['ParentFile'] for r in read(runs / 'short_clips.csv')]
    assert set(clips) == set(by_name(runs / '4min-391c6061.csv'))
    for rev in ('ce4b74d3', '6f3a1e2f', '8ef6e919'):
        table = by_name(runs / ('4min-' + rev + '.csv'))
        assert all((table[f]['Label'], table[f]['Dataset']) ==
                   (files[f]['Label'], files[f]['Dataset']) for f in files)
        print(rev, len(table), 'missing short rows', sum(f not in table for f in clips))

    anchors = check_groups(out, clips, files, short)
    audit = dict(zip(files, read(out / 'parents.csv'), strict=True))
    locators = {f: str(i) for i, f in enumerate(files, 2)}
    stages = {f: folds[f]['split'] for f in files}
    earliest = {}
    for kind in ('train', 'val', 'test'):
        earliest.update({day(f): kind for f in files if stages[f] == kind})
    safe = {f: s if earliest[day(f)] == s else 'exclude' for f, s in stages.items()}
    assert all(safe[f] == audit[f]['day_split'] for f in audit)
    test = {f for f in files if stages[f] == 'test'}
    m = len(clips)
    rank = ranks(m, 1)
    small = [f for f in clips if f in files]
    reduced = Counter(f for f, z in zip(small, ranks(len(small), 1)) if z < len(small)*7//10)
    encoded, scaling, reverse = Counter(), Counter(), Counter()
    total = Counter(clips)
    for i, (f, r) in enumerate(zip(clips, read(out / 'children.csv'), strict=True)):
        assert r['row'] == str(i+2) and r['parent_row'] == locators.get(f, '')
        assert r['block'] == anchors[str(day(f))]
        assert r['encoder'] == role(rank[i], m)
        assert r['scaling'] == str(int(rank[i] < 17*m//20 and not f.startswith('BAL_4_')))
        assert r['parent_split'] == stages.get(f, 'exclude')
        assert r['day_split'] == safe.get(f, 'exclude')
        assert r['fold'] == (audit[f]['fold'] if f in files else 'exclude')
        assert r['alt'] == (audit[f]['alt'] if f in files else 'exclude')
        if rank[i] < 7*m//10:
            encoded[f] += 1
            reverse[clips[-i-1]] += 1
        if int(r['scaling']):
            scaling[f] += 1
    for f in files:
        observed = tuple(int(audit[f][k]) for k in ('children', 'in_train', 'in_scale', 'reverse', 'reduced'))
        assert observed == (total[f], encoded[f], scaling[f], reverse[f], reduced[f])
    print('test', len(test), 'children', sum(total[f] for f in test),
          'training rows', sum(encoded[f] for f in test))
    print('exposed / scaled / reversed / reduced', *(len(test & c.keys()) for c in
                                                     (encoded, scaling, reverse, reduced)))
    expected = sum(1 - comb(m - 7*m//10, total[f]) / comb(m, total[f]) for f in test)
    print('uniform mean', round(expected, 6), 'day partition', dict(Counter(safe.values())))
    return files


def check_scores(runs, out):
    """Enumerate the training-label count distribution instead of using its variance."""
    for tag in ('hc', 'vae'):
        distribution, metrics = Counter(), {}
        for r in read(runs / (tag + '-dataset.csv')):
            distribution[r['split'], r['Dataset'], day(r['FileName']), int(r['Label'])] += 1
        for (mode, s, d, y), count in distribution.items():
            if mode != 'test':
                continue
            dates = {t for mode2, src, t, _ in distribution if mode2 == 'train' and src == s}
            other = dates - {d}
            nearest = min((abs(t-d) for t in other), default=None)
            close = {t for t in other if abs(t-d) == nearest}

            def pair(cells):
                return [sum(distribution['train', s, t, label] for t in cells) for label in (0, 1)]

            def error(a):
                return ((a[1-y]+1)/(sum(a)+2)) ** 2

            same = pair([d])
            zero, one = pair(dates)
            k = sum(same)
            null = sum(comb(zero, k-x)*comb(one, x)*error([k-x, x])
                       for x in range(max(0, k-zero), min(k, one)+1)) / comb(zero+one, k)
            metrics[s, d, y] = count, error(same), error([zero, one]), error(pair(close)), null
        for r in read(out / 'scores.csv'):
            if r['run'] != tag:
                continue
            name = r['sample']
            chosen = [v for (s, d, _), v in metrics.items() if name in ('all', s)
                      or (name.startswith('omit-') and str(d) != name[5:])]
            n = sum(v[0] for v in chosen)
            assert n == int(r['test'])
            for j, col in enumerate(('day', 'source', 'nearest', 'shuffled'), 1):
                assert abs(sum(v[0]*v[j] for v in chosen)/n - float(r[col])) <= 5.01e-9
    print('Both runs and donor controls verified')


def check_refs(book, out, files):
    # Pinned FULL sheet (sheet2), columns G, H and I. No locations or movement fields.
    counts = Counter()
    with ZipFile(book) as z, z.open('xl/worksheets/sheet2.xml') as stream:
        for _, row in ElementTree.iterparse(stream):
            if not row.tag.endswith('}row'):
                continue
            cells = {c.get('r').rstrip('0123456789'): c.findtext('{*}v') for c in row}
            if cells.get('G') in {'2019', '2020'}:
                counts[str(datetime(*(int(cells[k]) for k in 'GHI')).date())] += 1
            row.clear()
    refs = list(read(out / 'references.csv'))
    assert {r['day']: int(r['s28v_rows']) for r in refs if int(r['s28v_rows'])} == counts
    shared = Counter(r['Label'] for f, r in files.items()
                     if r['Dataset'] == 'CS' and str(day(f)) in counts)
    print('S28V', len(counts), sum(counts.values()), 'CS label counts on those dates', dict(shared))


def check_cal(runs, out):
    # Independent latest-first placement, including both boundary touches.
    d = datetime(2012, 4, 13)
    spans = []
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        _, key = line.split()
        if not key.startswith(('runs/dev-', 'runs/eval-')):
            continue
        with (runs / Path(key).name).open(encoding='utf-8-sig') as f:
            for row in csv.reader(f):
                if row and row[2].strip() == 'Pm':
                    spans.append((row[0]+row[1], datetime.fromisoformat(row[3]),
                                  datetime.fromisoformat(row[4]), row[2] == 'Pm'))
    for r in read(out / 'california.csv'):
        pad, step = int(r['pad_days']), timedelta(seconds=int(r['min_step_s']))
        latest = defaultdict(lambda: d + timedelta(days=1+pad))
        n = 0
        for site, a, b, exact in sorted(spans, key=lambda t: min(t[1:3]), reverse=True):
            if not exact and r['trim'] == '0':
                continue
            if int(r['screen']) and not timedelta() <= b-a <= timedelta(days=1):
                continue
            start = min(latest[site], max(a, b))
            while start >= max(d - timedelta(days=pad), min(a, b) - timedelta(minutes=4)):
                n += 1
                start -= step
                latest[site] = start
        assert n == int(r['ceiling'])
    print('California limits verified')


def main(pam, runs, book, out):
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        expected, rel = line.split()
        name = Path(rel).name
        path = {'pam': pam/name, 's28v': book, 'runs': runs/name, 'experiments': HERE.parent/name}
        data = path[rel.split('/')[0]].read_bytes()
        if rel.startswith('experiments/'):
            sep = b'\r\n' if name.endswith('.tsv') else b'\n'
            data = sep.join(data.splitlines()) + sep
        assert sha256(data).hexdigest() == expected, rel
    files = check_parents(pam, runs, out)
    check_scores(runs, out)
    check_refs(book, out, files)
    check_cal(runs, out)
    for table in ('california', 'days', 'references', 'scores', 'shifts', 'support', 'renumbered'):
        name = table + '.csv'
        assert (out / name).read_bytes() == (HERE / name).read_bytes().replace(b'\r\n', b'\n'), name
    print('Seven public tables reproduced')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
