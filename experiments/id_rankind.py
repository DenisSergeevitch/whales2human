"""Recompute the original ranks and exhaustive deletion flags in quarter ticks."""
import csv
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def inputs(root):
    source = HERE / 'paired-profiles/views.py'
    assert sha256(source.read_bytes()).hexdigest() == '09a1439f7de2cb08ac62a36d3ec42d2dd3a0b053ee0c3d94028d7e9e5ff8b9a4'
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / 'S19A').symlink_to((root / 'S19A').resolve(), target_is_directory=True)
        (base / 'pairs.csv').symlink_to((root / 'coda-pairs-62225543.csv').resolve())
        yield from runpy.run_path(str(source))['prepare'](base)


def values(series):
    result = []
    for side in range(2):
        ts = sorted(p[side][1] for p in series.clicks if p[side][1] is not None)
        if len(ts) < 3:
            return None
        result.append(2*(ts[(len(ts)-1)//2] + ts[len(ts)//2]))
    return tuple(result)


def cuts(x):
    return [k for k in range(3, len(x)-2) if x[k-1] != x[k]]


def eligible(x):
    c = cuts(x)
    return bool(c) and c[-1]-c[0] >= 3


def rank(x, current):
    sums = list(accumulate(x, initial=0))
    n = len(x)

    def loss(i, j):
        m = (j-i)//2
        return sums[j]-sums[j-m] - (sums[i+m]-sums[i])

    candidates = [(loss(0,k)+loss(k,n), k) for k in cuts(x)]
    if not candidates:
        return None
    _, k = min(candidates)
    low = (x[(k-1)//2]+x[k//2])//2
    high = (x[(k+n-1)//2]+x[(k+n)//2])//2
    return int(2*current > low+high)


def stability(x, current):
    initial = rank(x, current)
    assert initial is not None
    stable = [initial]
    for k in (1, 2):
        results = set()
        for omitted in combinations(range(len(x)), k):
            left = [v for i, v in enumerate(x) if i not in omitted]
            results.add(rank(left, current))
        stable.append(int(results == {initial} and (k == 1 or stable[1])))
    return stable


def evaluate(bout):
    complete = [(s, v) for s in bout if (v := values(s)) is not None]
    for target, current in complete:
        history = [v for s, v in complete if s.end[0] < target.start[0]
                   and s.end[1] < target.start[1]]
        if len(history) < 9:
            continue
        sides = [sorted(col) for col in zip(*history)]
        if all(map(eligible, sides)):
            a, b = [stability(x, y) for x, y in zip(sides, current)]
            yield tuple(bit for pair in zip(a, b) for bit in pair)


def main(root):
    digest = sha256()
    output = []
    for bout, (_, data) in enumerate(inputs(root), 1):
        rows = list(evaluate(data))
        for i, row in enumerate(rows):
            digest.update((','.join(map(str, (bout, i, *row)))+'\n').encode('ascii'))
        for k in range(3):
            for mode in (['all'] if k == 0 else ['a', 'b', 'both']):
                kept = [r for r in rows if not k or
                        (mode == 'b' or r[2*k]) and (mode == 'a' or r[2*k+1])]
                errors = sum(r[0] != r[1] for r in kept)
                missed = sum(r[0] == r[1] for r in rows)-len(kept)+errors
                output.append([bout, k, mode, len(rows), len(kept),
                               sum(r[0] for r in kept), sum(r[1] for r in kept), errors, missed])
    print(digest.hexdigest())
    with (HERE/'id-rankind.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('bout deletions gate eligible accepted high_a high_b errors withheld_agreements'.split())
        out.writerows(output)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
