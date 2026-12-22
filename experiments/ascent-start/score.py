import hashlib
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from regular_time import FIELDS, GROUPS, MIN, SHA, load


def history(x, k, end, valid):
    d = x[k, 0]
    age = 0
    for h in range(k - 1, max(-1, k - 31), -1):
        if not valid[h] or x[h, 0] < 100:
            break
        age += 1
    return [d, d - x[k-1, 0], d - x[k-4, 0], age,
            *x[end, 1:-1], x[end-4:end, -1].mean()]


def cases(donor, receiver, label):
    ta, a, _, va, ia = donor
    tb, b, base, vb, ib = receiver
    excluded = Counter()
    rows = []
    for j, i in enumerate(np.searchsorted(ta, tb - 90000, side="right") - 1):
        d = b[j, 0]
        if j < 5 or not vb[j-5:j].all() or not base[j] or not np.isfinite(d):
            excluded["B history"] += 1
        elif d < 100:
            excluded["shallow B"] += 1
        elif b[j-1, 0] - d > 10 or b[j-2, 0] - d > 20:
            excluded["rising"] += 1
        elif i < 4 or tb[j] - ta[i] >= 150000 or not va[i-4:i+1].all():
            excluded["A history"] += 1
        elif a[i, 0] < 100:
            excluded["shallow A"] += 1
        elif j+2 >= len(tb) or not base[j+1:j+3].all() or not np.isfinite(b[j+1:j+3, 0]).all():
            excluded["censored"] += 1
        else:
            phase = tb[j] * 2 * np.pi / 86400000
            own = history(b, j, j-1, vb) + [b[j-1, -1], np.sin(phase), np.cos(phase)]
            other = history(a, i, i, va)
            gap = d - a[i, 0]
            lead = (tb[j] - ta[i] - MIN) / 1000
            assert 30 <= lead < 90
            context = own + other + [gap, abs(gap), lead]
            delta = (other[-1] - a[i, -1]) / 120
            y = int(np.all(np.diff(b[j:j+3, 0]) <= -20))
            rows.append((own, context, y, delta, ia[i], ib[j], lead))
    print(label, len(tb), dict(excluded), len(rows), sum(r[2] for r in rows))
    assert sum(excluded.values()) + len(rows) == len(tb)
    return rows


def fit(rows, column):
    x = np.array([r[column] for r in rows])
    y = np.array([r[2] for r in rows])
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = (x - mu) / sd
    beta = np.linalg.solve(z.T @ z + 20*np.eye(len(mu)), z.T @ (y-y.mean()))
    return lambda v: np.clip((v-mu)/sd @ beta + y.mean(), .01, .99)


def evaluate(rows, models, label):
    own, both, y, shift, ia, ib, lead = map(np.array, zip(*rows))
    p, q = models[0](own), models[1](both)

    def update(s):
        return q / (q + (1-q)*np.exp(-s))

    cue = update(shift)
    scores = [np.mean((y-v)**2) for v in (p, q, cue, update(-shift))]
    scores.append(np.mean([np.mean((y-update(np.roll(shift, k)))**2)
                           for k in range(1, len(y))]))
    gain = (y-q)**2 - (y-cue)**2
    print(label, "lead", lead[0], "drops", (shift > 0).sum(), "wins", (gain > 0).sum(),
          "losses", (gain < 0).sum(), "scores", np.array(scores))
    for j in range(len(y)):
        if "--details" in sys.argv or j in (gain.argmax(), gain.argmin()):
            print("case", label, ia[j], ib[j], y[j], *(round(float(v[j]), 7)
                  for v in (shift, p, q, cue, gain)))
    return scores


def recount(frame, a, b):
    def indexed(key):
        f = frame[frame.Tag_ID == key]
        return {round(t*1000): (row, d, base == "Baseline", np.isfinite(values).all())
                for t, row, d, base, values in zip(f.Start_UTC, f.index, f.depth_first,
                f.Session, f[FIELDS].to_numpy(dtype=float, na_value=np.nan))}

    donor, receiver = indexed(a), indexed(b)
    result = {}
    for t, (row, d, base, _) in receiver.items():
        if not base or not d >= 100:
            continue
        try:
            u = next(v for v in reversed(donor) if 90000 <= t-v < 150000)
            past = [receiver[t-n*MIN] for n in range(1, 6)]
            recent = [donor[u-n*MIN] for n in range(5)]
            future = [receiver[t+n*MIN] for n in (1, 2)]
        except (KeyError, StopIteration):
            continue
        if not all(r[2] and r[3] for r in past+recent) or recent[0][1] < 100:
            continue
        if past[0][1] > d+10 or past[1][1] > d+20:
            continue
        if all(r[2] and np.isfinite(r[1]) for r in future):
            result[row] = int(d-future[0][1] >= 20 and future[0][1]-future[1][1] >= 20)
    return result


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
    raise ValueError("Unexpected S148M digest")
frame = rdata.read_rda(path)["mtab"]
models = None
tests = []
for prefix, tags in GROUPS:
    data = {k: load(frame, prefix+k) for k in tags}
    groups = {}
    for a, b in permutations(tags, 2):
        rows = cases(data[a], data[b], prefix+a+b)
        assert recount(frame, prefix+a, prefix+b) == {r[5]: r[2] for r in rows}
        groups[a+b] = rows
    pooled = sum(groups.values(), [])
    print(prefix, "unique B and positives", len(set(r[5] for r in pooled)),
          len(set(r[5] for r in pooled if r[2])))
    if models is None:
        models = [fit(pooled, k) for k in (0, 1)]
    else:
        scores = np.mean([evaluate(rows, models, prefix+k) for k, rows in groups.items()], 0)
        print(prefix, scores, "gain", scores[1]-scores[2])
        tests.append(scores)
print("mean", np.mean(tests, 0))
