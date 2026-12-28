"""T-3674. Read only verified local files. Write the forward design to stdout."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys


def read(path, digest):
    assert sha256(Path(path).read_bytes()).hexdigest() == digest
    with open(path, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def end(r):
    n = int(r['nClicks'])
    gaps = [D(r[f'ICI{k}'] or '0') for k in range(1, n)]
    if n >= 3 and all(g.is_finite() and g > 0 for g in gaps):
        return D(r['TsTo']) + sum(gaps)


def design(reverse, mode):
    src = read('s.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read('pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = dict(enumerate(src, 2))
    edges = [(int(p['line']), int(p['other_line'])) for p in pairs if p['table'] == 'S19A']
    def tag(i):
        return tuple(rows[i][k] for k in ('Tag', 'REC', 'Bout'))
    def key(i, j):
        return tuple(sorted((tag(i)[0], tag(j)[0])))
    freq = Counter((key(i,j), x) for i,j in edges for x in (i,j))
    groups = defaultdict(list)
    report = Counter()
    for i,j in edges:
        if reverse:
            i,j = j,i
        if max(freq[key(i,j), x] for x in (i,j)) > 1:
            report['repeat'] += 1
        elif end(rows[i]) is None:
            report['invalid'] += 1
        else:
            groups[tag(i)+tag(j)].append((D(rows[i]['TsTo']), i, j))
    for group, seq in sorted(groups.items()):
        seq.sort()
        windows = []
        for k,(t,i,j) in enumerate(seq):
            hist = [l for l,(u,a,b) in enumerate(seq[:k])
                    if 0 < t-u <= 30 and (mode=='starts' or end(rows[a]) < t)][-6:]
            if len(hist)<6:
                report['short'] += 1
            elif len({seq[l][0] for l in hist})<6:
                report['tie'] += 1
            elif mode=='both' and any(end(rows[seq[l][2]]) is None or
                    end(rows[seq[l][2]]) >= D(rows[j]['TsTo']) for l in hist):
                report['completion'] += 1
            else:
                windows.append(hist+[k])
                report['score'] += 1
        if windows:
            print(group[0][:5], len(seq), len(windows))
            for u,a,b in seq:
                print(a,b,1000*(D(rows[b]['TsTo'])-u))
            for w in windows:
                print(*w)
    assert sum(report.values())==len(edges)
    print(reverse,mode,len(edges),len(groups),dict(report),file=sys.stderr)


if __name__ == '__main__':
    design(int(sys.argv[1]), sys.argv[2])
