"""Rebuild #3536 fork.json using #3139 inputs. Derived from id_landfork and id_landholdtime."""
from datetime import datetime, timezone
import json
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np


def assign(t, directions, axes):
    angles = np.degrees(np.arccos(np.clip(directions @ axes.T, -1, 1)))
    nearest = np.argmin(angles,axis=1)
    accept = angles.min(axis=1)<=3
    if len(axes)>1:
        accept &= np.diff(np.sort(angles,axis=1)[:,:2],axis=1)[:,0]>1e-10
    by_axis = []
    for i in range(len(axes)):
        times = t[accept & (nearest==i)]
        by_axis.append(times[:1] if len(times)<2 else times[np.r_[True,np.diff(times)>120000]])
    return by_axis


def matches(a, b, lag):
    i = j = n = 0
    while i < len(a) and j < len(b):
        err = a[i] - b[j] - lag
        if abs(err) <= 15000:
            i += 1
            j += 1
            n += 1
        elif err < 0:
            i += 1
        else:
            j += 1
    return n


def freeze(m):
    chosen = {}
    days = set()
    for t, a, ax, b, by in sorted(m['windows']()):
        day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        if day >= '2019-11-05':
            continue
        days.add(day)
        if (a, b) in chosen:
            continue
        left = m['groups'](*m['early'](m['A'], a, ax))
        right = m['groups'](*m['early'](m['B'], b, by))
        for i, (x, ta) in enumerate(left):
            alts = []
            for j, (y, tb) in enumerate(right):
                edge = m['link'](ta, tb)
                if edge is not None:
                    lag = float(edge[1])
                    alts.append(dict(j=j, y=y.tolist(), lag=lag, n=matches(ta, tb, lag)))
            if len(alts) >= 2:
                row = dict(day=day, a=a, b=b, t=t, i=i, x=x.tolist(), alts=alts)
                chosen[a, b] = row, ax, by, np.stack([v for v, _ in left]), np.stack([v for v, _ in right])
                break
    return chosen, sorted(days)


def follow(m, assign, chosen):
    for row, ax, by, left, right in chosen.values():
        a = assign(*m['early'](m['A'], row['a'], ax+30), left)[row['i']]
        candidates = assign(*m['early'](m['B'], row['b'], by+30), right)
        for alt in row['alts']:
            b = candidates[alt['j']]
            alt.update(na=len(a), nb=len(b))
            for key, offset in [('hits', 0), ('plus', 10), ('minus', -10)]:
                shifted = np.sort((b + offset*1000000) % 30000000)
                alt[key] = matches(a, shifted, alt['lag'])
        yield row




def fingerprint(data):
    rows = json.loads(data)
    for row in rows:
        for v in [row['x'], *(a['y'] for a in row['alts'])]:
            v[:] = [round(x, 9) or 0. for x in v]
    return sha256(json.dumps(rows, sort_keys=True, allow_nan=False).encode()).hexdigest()

def validate(data):
    # Normalize insignificant array-math roundoff for the digest only.
    if fingerprint(data) != 'f86e9d9f4e61c1e47c37c1acb50f966d0527a202fb74575c3c92796c1f8a5ab5':
        raise ValueError('Different roster. Check versions and input digests.')


if __name__ == '__main__':
    helper = runpy.run_path(str(Path(__file__).with_name('id_bandnull_approach.py')))
    chosen, _ = freeze(helper)
    rows = list(follow(helper, assign, chosen))
    path = Path(sys.argv[1]) / 'fork.json'
    data = json.dumps(rows, allow_nan=False).encode()
    validate(data)
    if path.exists() and path.read_bytes() != data:
        raise FileExistsError('Use a separate input directory to protect an existing fork.json')
    if not path.exists():
        path.write_bytes(data)
    print(len(rows), 'queries,', sum(len(r['alts']) for r in rows), 'links')
