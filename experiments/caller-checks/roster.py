"""Load the two pinned source files through the screened #3445 reader."""
from hashlib import sha256
from pathlib import Path
import runpy


def blocks(folder, script):
    if sha256(Path(script).read_bytes()).hexdigest() != '0e0b6dda46ed2a233abf7114647536919acc3f311978d2394aa1a3da15751e39':
        raise ValueError('Use windows.py at the pinned revision')
    raw = runpy.run_path(str(script))
    out = []
    dates = {}
    for key, links, a, b, w in raw['blocks'](Path(folder)):
        ends = sorted(raw['issues'](w))
        d = key[0][:-1]
        dates[d] = dates.get(d, 0) + len(ends)
        out.append((d, links[0][0], a, b, ends))
    assert dates == dict(sw119=29, sw078=1, sw090=55, sw091=30, sw133=1)
    assert len(out) == 43 and sum(len(a) for _, _, a, b, ends in out) == 447
    return out


def maps(a,b):
    """Injectively rename B using some A names and new names."""
    left = sorted(set(a))
    right = sorted(set(b))
    x = tuple(left.index(t) for t in a)
    y = tuple(right.index(t) for t in b)

    def extend(used):
        if len(used) == len(right):
            yield tuple((i,used[j]) for i,j in zip(x,y))
            return
        for i in range(len(left)):
            if i not in used:
                yield from extend(used + (i,))
        yield from extend(used + (len(left) + len(used),))
    yield from extend(())


def runs(ends):
    groups = []
    for j in ends:
        if not groups or j - groups[-1][-1] > 2:
            groups.append([])
        groups[-1].append(j)
    return groups


def shape(seq):
    names = {}
    return tuple(tuple(names.setdefault(i,len(names)) for i in row) for row in seq)


def costs(a,b,ends,cap):
    groups = runs(ends)
    best = {}
    base = len(a)
    for pairs in maps(a,b):
        floor = sum(i!=j for i,j in pairs)
        base = min(base,floor)
        if floor > base+cap:
            continue
        key = tuple(shape(pairs[g[0]-2:g[-1]+1]) for g in groups)
        best[key] = min(best.get(key,len(a)),floor)
    return base, [(cost-base,seq) for seq,cost in best.items() if cost<=base+cap]
