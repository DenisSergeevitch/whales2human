"""Independent reconstruction from directed rows and two saved diagonals."""
import csv
import hashlib
import sys
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
EXP = Path(__file__).resolve().parents[1]
src = EXP / 'norway-beat/pace-rows.csv'
assert hashlib.sha256(src.read_bytes()).hexdigest() == '7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81'
with src.open(encoding='utf8') as table:
    raw = list(csv.DictReader(table))
edges = {}
evidence = defaultdict(list)
for r in raw:
    d = r['encounter']
    s = int(r['bin'])
    a = int(r['track_a'])
    b = int(r['track_b'])
    assert (d, s, a, b) not in edges
    edges[d, s, a, b] = r
    for tag, prefix in [(b, 'b'), (a, 'a')]:
        ev = (float(r[prefix + '_pace']), float(r['d' + prefix + '_prev']), None if r['d' + prefix + '_next'] == '' else float(r['d' + prefix + '_next']))
        evidence[d, s, tag].append(ev)
for k, ee in evidence.items():
    assert max((x[0] for x in ee)) - min((x[0] for x in ee)) < 1e-07
    assert max((x[1] for x in ee)) - min((x[1] for x in ee)) < 1e-07
    assert len({x[2] is None for x in ee}) == 1
    if ee[0][2] is not None:
        assert max((x[2] for x in ee)) - min((x[2] for x in ee)) < 1e-07

# Fix the earlier graph using only edges seen in both directions.
state = {k: v[0] for k, v in evidence.items()}
graph = defaultdict(set)
for d, s, a, b in edges:
    if (d, s, b, a) in edges:
        graph[d, s + 1, b].add(a)
cases = []
recovery = Counter()
for (d, t, b), neighbors in sorted(graph.items()):
    pb, _, db = state[d, t - 1, b]
    assert db is not None
    pace = pb + db
    aas = []
    for a in sorted(neighbors):
        pa, _, da = state[d, t - 1, a]
        assert da is not None
        aas.append((pa + da, da))
    x = [pace, db, abs(db), len(neighbors), sum((p for p, z in aas)) / len(aas), max((abs(z) for p, z in aas))]
    y = None
    reason = 'unknown'
    candidates = []
    if (d, t, b) in state:
        now, prev, nxt = state[d, t, b]
        assert abs(now - pace) < 1e-07
        assert abs(prev - db) < 1e-07
        y = 1 if nxt is None else int(abs(nxt) >= 0.1)
        reason = 'present_blank' if nxt is None else 'present_numeric'
    else:
        if (d, t + 1, b) in state:
            candidates.append(('next_prev', state[d, t + 1, b][1]))
        if (d, t + 2, b) in state:
            p, z, _ = state[d, t + 2, b]
            candidates.append(('next2_pace', p - z - pace))
        if candidates:
            assert max((z for k, z in candidates)) - min((z for k, z in candidates)) < 1e-07
            if all((abs(abs(z) - 0.1) > 1e-07 for k, z in candidates)):
                reason = candidates[0][0]
                y = int(abs(candidates[0][1]) >= 0.1)
            else:
                reason = 'threshold_unknown'
    recovery[reason] += 1
    cases.append(dict(key=(d, t, b), x=x, y=y, reason=reason))
assert len(cases) == 1848 and recovery['unknown'] == 170
print('population', len(cases), 'recovery', dict(recovery), 'events', sum((c['y'] == 1 for c in cases)), 'unknown', sum((c['y'] is None for c in cases)))

# Form the linear maps from unknown signs to held-date probabilities.
X = np.array([[1] + c['x'] for c in cases])
days = np.array([c['key'][0] for c in cases])
N = len(cases)
unknown = np.array([i for i, c in enumerate(cases) if c['y'] is None])
m = len(unknown)
y0 = np.array([c['y'] or 0 for c in cases], float)
Y = np.zeros((N, m))
Y[unknown, np.arange(m)] = 0.5
center = y0.copy()
center[unknown] = 0.5
labels = np.column_stack([Y, center])
pred = []
for n in [4, 6, 7]:
    out = np.zeros((N, m + 1))
    for day in sorted(set(days)):
        te = days == day
        tr = ~te
        assert np.linalg.matrix_rank(X[tr, :n]) == n
        out[te] = X[te, :n] @ (np.linalg.pinv(X[tr, :n]) @ labels[tr])
    pred.append(out)
res = [p - labels for p in pred]
clipping = []
for i, p in enumerate(pred[2]):
    for side in ['low', 'high']:
        u = -p.copy() if side == 'low' else p.copy()
        u[-1] -= int(side == 'high')
        H = float(u[-1] + np.abs(u[:-1]).sum())
        if H <= 0:
            continue
        y = cases[i]['y']
        c = 1 if y is None else y if side == 'low' else 1 - y
        clipping.append((u, H + 2 * c))
print('population', N, 'unknown', m, 'switches', len(clipping), 'dimension', m + 1 + len(clipping))

# The supplied diagonals are the only inputs beyond the original CSV.
diag = {}
with (EXP / 'pace-break-risk/switches.txt').open() as f:
    for line in f:
        if line.startswith('diagonal 0.9 ') or line.startswith('diagonal 1.0 '):
            tokens = line.split()
            diag[float(tokens[1])] = np.array(list(map(float, tokens[4:])))
for weight in [0.9, 1.0]:
    k = m + 1 + len(clipping)
    Q = np.zeros((k, k))
    Q[:m + 1, :m + 1] = 0.99 * ((1 - weight) * (res[0].T @ res[0]) + weight * (res[1].T @ res[1])) - res[2].T @ res[2]
    for j, (u, g) in enumerate(clipping):
        Q[:m + 1, m] += g * u / 4
        Q[m, :m + 1] += g * u / 4
        Q[:m + 1, m + 1 + j] += g * u / 4
        Q[m + 1 + j, :m + 1] += g * u / 4
    d = diag[weight]
    assert len(d) == k == 240
    if weight == 0.9:
        assert d.sum() < 0
    slack = np.diag(d) - (Q + Q.T) / 2
    values = np.linalg.eigvalsh(slack)
    np.linalg.cholesky(slack)
    print('certificate', weight, round(d.sum(), 7), round(values[0], 10))
    # Spot checks complement the matrix inequality.
    rng = np.random.default_rng(29122026)
    for bits in [np.zeros(m), np.ones(m), *rng.integers(0, 2, size=(100, m))]:
        z = np.r_[2 * bits - 1, 1]
        actualpred = [p @ z for p in pred]
        yy = labels @ z
        loss = [np.sum((np.clip(p, 0, 1) - yy)**2) for p in actualpred]
        actual = 0.99 * ((1 - weight)*loss[0] + weight*loss[1]) - loss[2]
        switches = np.array([1 if u @ z >= 0 else -1 for u, g in clipping])
        zz = np.r_[z, switches]
        bound = float(zz @ Q @ zz)
        assert actual <= bound + 1e-08
        assert bound <= d.sum() + 1e-08
    print('DIRECT_CHECKS', weight, 102, 'passed')
    if '--refit' in sys.argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from diagonal import find_diagonal
        new = find_diagonal(Q)
        print('refitted trace', weight, round(new.sum(), 7))
        if weight == .9:
            assert new.sum() < 0
