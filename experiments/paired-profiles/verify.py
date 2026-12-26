"""Check row-level agreement and inspect the already scored models."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from views import prepare
from models import evaluate, predict, earlier
from check import sample, calc


def changed(r, row, side):
    # Perturb the current response and all nonhistorical rows. Keep missingness fixed.
    if earlier(r.end, row.start):
        return r
    return replace(r, clicks=[tuple((t, v+37 if v is not None and
                                     (r.a != row.a or j != side) else v)
                                    for j, (t, v) in enumerate(pair)) for pair in r.clicks])


def verify(directory):
    for (first, bout), (start, q, times, raw) in zip(prepare(directory), sample(directory)):
        assert first == start and [r.a for r in bout] == list(q)
        for r in bout:
            assert r.q == q[r.a] and raw[r.a] == [(x[1], y[1]) for x, y in r.clicks]
            assert times[r.a] == tuple(tuple(t*1000 for t in g) for g in [r.start, r.end])
        print('bout', first)
        for blocked, p in [(False, None), (True, None), (False, 0), (False, 1)]:
            vals = {r.a: v for r in bout if (v := r.values(p)) is not None}
            ref = calc(q, times, vals, blocked=blocked)
            n, data = evaluate(bout, blocked=blocked, parity=p)
            assert list(ref[0]) == list(ref[1]) == [r.a for r, *_ in data]
            for row, pair, models, _ in data:
                for s in (0, 1):
                    preds, group, dist = predict(models[s], pair[s])
                    err = [abs(v-pair[1-s]) for v in preds]
                    x, y, e, ranks, edges, centers = ref[s][row.a]
                    assert e == err[3:]+err[:3] and centers == models[s][0]
                    assert group == ranks[1:] and edges == dist
            print('  blocked, split, checked directions', blocked, p, len(data)*2)
        _, data = evaluate(bout)
        for row, pair, models, _ in data:
            for s in (0, 1):
                altered = [changed(r, row, s) for r in bout]
                new = next(t for t in evaluate(altered)[1] if t[0].a == row.a)
                assert new[1][1-s] != pair[1-s]
                assert new[1][s] == pair[s] and new[2][s] == models[s]
        print('  forward fits unchanged under perturbation', len(data)*2)
        if first == 2173:
            # Post-score accounting only. Keep all the original fits and scores.
            err = {r.a: abs(predict(m[0], v[0])[0][2]-v[1]) for r, v, m, _ in data}
            top = sorted(err, key=err.get, reverse=True)[:2]
            print('  a to b, k3, largest errors', top, sum(err[i] for i in top),
                  'of', sum(err.values()), 'ticks')
            print('  b to a, line on a, upper x center k2/k3, assigned rank k2/k3')
            for row, pair, models, _ in data:
                print('   ', row.a, *(part[-1][0] for part in models[1][0][1:]),
                      *predict(models[1], pair[1])[1])


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
