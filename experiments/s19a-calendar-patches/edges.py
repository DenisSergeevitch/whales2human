from collections import Counter, defaultdict
import csv, sys
import hashlib
from pathlib import Path
p = Path(sys.argv[1])
if hashlib.sha256(p.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError('Unexpected S19A version')
if hashlib.sha256(Path('tools/coda-pairs.csv').read_bytes()).hexdigest() != '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b':
    raise ValueError('Unexpected T-3074 register version')
rows = dict(enumerate(csv.DictReader(p.open(encoding='utf-8', newline='')), 2))
pairs = [(int(r['line']), int(r['other_line']), int(r['part'])) for r in csv.DictReader(open('tools/coda-pairs.csv', encoding='utf-8', newline='')) if r['table'] == 'S19A']
for calendar in (False, True):
    by = defaultdict(list)
    for i, r in rows.items():
        d = r['Date'].strip()
        r['Tag'] = r['Tag'].strip()
        if not d or not r['Tag']:
            continue
        if calendar:
            d = d.replace('-מרץ-', '-03-').replace('-מאי-', '-05-')
        by[d].append(i)
    keep = set()
    for d, ids in by.items():
        tag = Counter((rows[i]['Tag'] for i in ids))
        winner = sorted(tag, key=lambda k: (-tag[k], k))[0]
        keep.update((i for i in ids if rows[i]['Tag'] == winner))
    dup = [(a, b, p) for a, b, p in pairs if a in keep and b in keep]
    observed = (len(by), len(keep), len(dup))
    expected = (14, 3185, 0) if calendar else (18, 3590, 287)
    if observed != expected:
        raise ValueError(f'calendar={calendar}: expected {expected}, got {observed}')
    print(calendar, len(by), len(keep), 'direct pairs', len(dup), 'part', sum((p for a, b, p in dup)))
    print('by date', Counter((rows[a]['Date'] for a, b, p in dup)))
    outside = defaultdict(set)
    for a, b, p in pairs:
        if a in keep:
            outside[b].add(a)
        if b in keep:
            outside[a].add(b)
    if calendar:
        print('multiple links via excluded row', [(i, sorted(v)) for i, v in outside.items() if i not in keep and len(v) > 1])
