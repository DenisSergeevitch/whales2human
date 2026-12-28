"""Paired errors, forward coverage, rotation control and fixed stress tests."""
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from views import prepare
from models import predict, evaluate


def fmt(v):
    return '-' if v is None else f'{v:.5f}'


def errors(records, side):
    def score(r):
        _, pair, models, _ = r
        preds, ranks, margins = predict(models[side], pair[side])
        return [abs(z-pair[1-side]) for z in preds], ranks, margins
    return [score(r) for r in records]


def difference(records, s):
    return mean(e[1]-e[2] for e, _, _ in errors(records, s)) if records else None


def show(records, first):
    results = [errors(records, s) for s in (0, 1)]
    for s in (0, 1):
        label = ('a to b', 'b to a')[s]
        err = [e for e, _, _ in results[s]]
        print(label, 'MAE 1 2 3 raw offset last', *(fmt(mean(v)) for v in zip(*err)))
        print(' 3 vs 2 wins ties losses', sum(e[2] < e[1] for e in err),
              sum(e[2] == e[1] for e in err), sum(e[2] > e[1] for e in err))
        real, decoy = [], []
        wins = [0, 0]
        for q in range(4):
            idx = [j for j, r in enumerate(records) if r[0].q == q]
            print(' quarter', q+1, 'n', len(idx), 'MAE 1 2 3',
                  *(fmt(mean(err[j][h] for j in idx)) for h in range(3) if idx))
            if idx:
                for m in (1, 2):
                    wins[m-1] += sum(err[j][m]-err[j][m-1] for j in idx) < 0
            if len(idx) < 2:
                continue
            for prev, j in zip(idx[-1:]+idx[:-1], idx):
                _, pair, models, _ = records[j]
                v = predict(models[s], records[prev][1][s])[0]
                decoy.append([abs(z-pair[1-s]) for z in v])
                real.append(err[j])
        print(' better quarters 2 vs 1, 3 vs 2', *wins)
        print(' control n', len(real), 'actual 2 3, rotated 2 3',
              *(fmt(mean(e[m] for e in group)) for group in (real, decoy) for m in (1, 2)))
    for j, k in enumerate((2, 3)):
        same = [r[0].a for r, (_, a, _), (_, b, _) in zip(records, *results) if a[j] == b[j]]
        print('same rank k', k, len(same), 'of', len(records))
    print('both middle k3', [r[0].a for r, (_, a, _), (_, b, _) in zip(records, *results)
                             if a[1] == b[1] == 2])
    print('quarter, n train, a/b, ranks k2(a,b) k3(a,b), errors k2(a,b) k3(a,b),'
          ' distance to boundary k2(a,b) k3(a,b) in ticks')
    for (r, v, models, n), left, right in zip(records, *results):
        print(r.q+1, n, f'{r.a}/{r.b}', *[(left[f][j], right[f][j])
                                          for f, offset in [(1, 0), (0, 1), (2, 0)]
                                          for j in range(offset, offset+2)])
        if r.a == 2184:
            for s in (0, 1):
                print('  2184 k2/k3 (x,y) centers', s, models[s][0][1:])
    print('focus abstentions', [i for i in range(first, first+4)
                               if i not in {r[0].a for r in records}])


def run(directory):
    for first, bout in prepare(directory):
        eligible, records = evaluate(bout)
        print('bout', first, 'series, aligned clicks, eligible, forward scored',
              len(bout), sum(len(r.clicks) for r in bout), eligible, len(records))
        for mode in ('forward', 'blocked'):
            batch = evaluate(bout, blocked=mode == 'blocked')[1]
            print(mode, 'scored', len(batch))
            show(batch, first)
        for p in (0, 1):
            n, z = evaluate(bout, parity=p)
            print('split', p, 'eligible', n, 'scored', len(z), '2 minus 3',
                  *(fmt(difference(z, s)) for s in (0, 1)))
        deleted = {r.a: evaluate(bout, drop=r.a)[1] for r in bout if r.values() is not None}
        for s in (0, 1):
            base = difference(records, s)
            vals = {i: difference(z, s) for i, z in deleted.items() if z}
            print('deletions direction', s, 'n', len(vals), 'original, min, max, omit 2185',
                  *map(fmt, [base, min(vals.values()), max(vals.values()), vals.get(2185)]))
            print('   min rows', [i for i, v in vals.items() if v == min(vals.values())],
                  'max rows', [i for i, v in vals.items() if v == max(vals.values())])
            print('   reversed or tied', [i for i, v in vals.items() if v * base <= 0])


if __name__ == '__main__':
    run(sys.argv[1])
