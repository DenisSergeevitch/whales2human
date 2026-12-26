"""Cross-day origin-preserving rotation and closed-list removal test."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = '3b57aed565b2ca898597ac6dd919ffc93aa2cbbc6ce7eb1c9e8af55b40d3eb2c'



def check_roster(data):
    # Allow roundoff across BLAS implementations in the local intermediate.
    rows = json.loads(data)
    for r in rows:
        for v in [r['x'], *r['ys']]:
            v[:] = [round(x, 9) or 0. for x in v]
    return sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()

def unit(v):
    x = np.asarray(v, float)
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    assert np.isfinite(n).all() and (n > 0).all()
    return x / n


def pair(r):
    return r['a'], r['b']


def fit(train):
    weights = Counter(map(pair, train))
    h = np.zeros((3, 3))
    for r in train:
        h += np.outer(unit(r['ys'][r['j']]), unit(r['x'])) / weights[pair(r)]
    u, s, vt = np.linalg.svd(h)
    if s[1] <= 1e-12:
        return None
    rotation = u @ np.diag([1., 1., np.linalg.det(u @ vt)]) @ vt
    assert np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-12, rtol=0)
    assert abs(np.linalg.det(rotation) - 1) < 1e-12
    return rotation


def nearest(d):
    i = int(np.argmin(d))
    gap = np.partition(d, 1)[1] - d[i] if len(d) > 1 else np.inf
    return (None if gap <= 1e-10 else i), d[i], gap


def score(rows):
    out = []
    assert len({(*pair(r), r['t'], r['i']) for r in rows}) == len(rows)
    assert all('2019-10-28' <= r['day'] < '2019-11-05' and 0 <= r['j'] < len(r['ys'])
               for r in rows)
    for day in sorted({r['day'] for r in rows}):
        held = [r for r in rows if r['day'] == day]
        a, b = ({r[k] for r in held} for k in ('a', 'b'))
        train = [r for r in rows if r['day'] != day and r['a'] not in a and r['b'] not in b]
        rotation = fit(train)
        seen = set()
        for r in sorted(held, key=lambda x: (x['t'], x['i'])):
            if len(r['ys']) < 2 or pair(r) in seen:
                continue
            seen.add(pair(r))
            n = len(r['ys'])
            if rotation is None:
                top = backup = None
                best = gap = second = np.inf
            else:
                cosines = unit(r['ys']) @ (rotation @ unit(r['x']))
                d = np.degrees(np.arccos(np.clip(cosines, -1, 1)))
                top, best, gap = nearest(d)
                backup, second, _ = nearest(np.delete(d, r['j']))
            picked = top is not None and best <= 15
            substitute = backup is not None and second <= 15
            out.append(dict(day=day, a=r['a'], b=r['b'], t=r['t'], i=r['i'], j=r['j'],
                            n=n, top=top, min_deg=best, gap_deg=gap, backup_deg=second,
                            unsupported=int(rotation is None), tied=int(rotation is not None and top is None),
                            hidden_tied=int(rotation is not None and backup is None),
                            ranked=int(top == r['j']), issued=int(picked),
                            hit=int(picked and top == r['j']), substitute=int(substitute),
                            chance=1/n, train=len(train), train_pairs=len(set(map(pair, train))),
                            purged=len(rows)-len(held)-len(train)))
    assert len(set(map(pair, out))) == len(out)
    return out


def summary(scope, date, rows):
    days = sorted({r['day'] for r in rows})
    result = dict(scope=scope, day=date, days=len(days), pairs=len(rows),
                  files384=len({r['a'] for r in rows}), files705=len({r['b'] for r in rows}),
                  train='', train_pairs='', purged='')
    if scope == 'held':
        for k in ('train', 'train_pairs', 'purged'):
            result[k] = rows[0][k]
    for k in ('n', 'unsupported', 'tied', 'hidden_tied', 'ranked', 'issued', 'hit', 'substitute'):
        result[k] = sum(r[k] for r in rows)
    result["substitute_after_hit"] = sum(r["hit"] * r["substitute"] for r in rows)
    result.update(wrong=result['issued']-result['hit'], held=len(rows)-result['issued'],
                  hidden_held=len(rows)-result['substitute'],
                  chance_hits=f"{sum(r['chance'] for r in rows):.6f}")
    for k in ('ranked', 'chance', 'issued', 'substitute'):
        rates = [np.mean([r[k] for r in rows if r['day'] == day]) for day in days]
        result['equal_day_'+k] = f'{np.mean(rates):.6f}' if rates else ''
    return result


def main(path):
    if check_roster(path.read_bytes()) != DIGEST:
        raise ValueError('Check roster version')
    rows = score(json.loads(path.read_bytes()))
    results = [summary('pooled', 'all', rows)]
    for day in sorted({r['day'] for r in rows}):
        results.append(summary('held', day, [r for r in rows if r['day'] == day]))
        results.append(summary('omit', day, [r for r in rows if r['day'] != day]))
    with (HERE/'id-landbeam-summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
