"""Forward replay, with a two-group fit and controlled shifts only in training."""
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from influence import eligible
from prior import sample, calc


def solve(pairs, x, minimum):
    # Sort is stable, caller supplies rows in line order.
    u, v = zip(*sorted(pairs, key=lambda c: c[0]))

    def cost(group):
        mid = median(group)
        return sum(abs(z-mid) for z in group)

    cuts = [(cost(u[:j])+cost(u[j:]), j)
            for j in range(minimum, len(u)-minimum+1) if u[j] > u[j-1]]
    if not cuts:
        return None
    _, split = min(cuts)
    low, high = median(u[:split]), median(u[split:])
    above = x > (low+high)/2
    return above, median(v[split:] if above else v[:split])


def test(vals, training, size, add):
    rows = []
    for i, ids in training.items():
        xy = [(vals[j][0], vals[j][1]+add.get(j, 0)) for j in ids]
        a, b = vals[i]
        ab = solve(xy, a, size)
        ba = solve([(v, u) for u, v in xy], b, size)
        if ab is None or ba is None:
            return None
        rows.append((ab[0], ba[0], abs(ab[1]-b), abs(ba[1]-a)))
    return rows


def compare(records, clean):
    a, b, err_a, err_b = zip(*records)
    flips = [sum(z[j] != base[j] for z, base in zip(records, clean)) for j in range(2)]
    return (sum(x == y for x, y in zip(a, b)), sum(a), sum(b),
            *flips, mean(err_a), mean(err_b))


def run(start, q, times, raw):
    vals = eligible(raw)
    fwd, rev = calc(q, times, vals)
    suffix = list(fwd)[-15:]
    training = {i: sorted(j for j in vals if all(x < y for x, y in zip(times[j][1], times[i][0])))
                for i in suffix}
    sites = training[suffix[0]]
    assert not set(sites).intersection(suffix) and len(suffix) == 15
    print('bout', start, 'sites', len(sites), 'tests', suffix)
    conditions = {'single371': [{j: 371} for j in sites], 'single555': [{j: 555} for j in sites],
                  'double': [{i: 371, j: 555} for i, j in permutations(sites, 2)]}
    for size in (3, 4, 5):
        clean = test(vals, training, size, {})
        if clean is None:
            print(size, 'insufficient')
            continue
        if size == 3:
            for r, i in zip(clean, suffix):
                assert r == (fwd[i][3][1] == 2, rev[i][3][1] == 2, fwd[i][2][4], rev[i][2][4])
        print(size, 'clean agree highA highB changedA changedB maeAB maeBA',
              *(f'{z:.6f}' if j >= 5 else z for j, z in enumerate(compare(clean, clean))))
        print('  ranks a,b', *(''.join(str(int(r[j])+1) for r in clean) for j in (0, 1)))
        if start != 2092:
            continue
        for name, edits in conditions.items():
            scored = [compare(out, clean) for add in edits
                      if (out := test(vals, training, size, add)) is not None]
            print(' ', name, len(scored), 'of', len(edits), 'empty high b', sum(t[2] == 0 for t in scored))
            for key, v in zip(('agree', 'highA', 'highB', 'changedA', 'changedB', 'maeAB', 'maeBA'),
                              zip(*scored)):
                if key == 'agree':
                    print('   ', key, sorted(Counter(v).items()))
                else:
                    print('   ', key, 'min mean max', *(f'{x:.6f}' for x in (min(v), mean(v), max(v))))


if __name__ == '__main__':
    for item in sample(Path(sys.argv[1])):
        run(*item)
