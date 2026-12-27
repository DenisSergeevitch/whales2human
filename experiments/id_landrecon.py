"""Quaternion replay. Keep the original vertex indices through each mask."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import numpy as np


def key(r):
    return r['a'], r['b'], r['t'], r['i']


def angles(q, row):
    if q is None:
        return np.full(len(row['ys']), np.inf)
    s, v = q[0], q[1:]
    x = np.asarray(row['x'])
    z = (s*s-v@v)*x + 2*v*(v@x) + 2*s*np.cross(v,x)
    y = np.array(row['ys'])
    return np.degrees(np.arccos(np.clip(y@z/np.linalg.norm(y,axis=1)/np.linalg.norm(z), -1, 1)))


def evaluate(d, j, edges, other, gate):
    upper = {b for a,b in edges}
    left = {a for a,b in edges if b == j}
    right = {b for a,b in edges if a == j}
    after = {b for a,b in edges if j not in (a,b)}
    removed = dict(full=set(), screen=upper, hide={j}, after=after|{j},
                   before=upper|{j}, oracle=left|right|{j})
    c = Counter(n=1, target=int(j in upper), evidence=len(upper-after-{j}))
    choice = {}
    for mode, drop in removed.items():
        ids = sorted(set(range(len(d)))-drop, key=d.__getitem__)
        c[mode+'_empty'] = int(not ids)
        tied = len(ids)>1 and d[ids[0]] <= gate and d[ids[1]]-d[ids[0]] <= 1e-10
        pick = ids[0] if ids and not tied and d[ids[0]] <= gate else None
        choice[mode] = pick
        if pick is None:
            continue
        c[mode] += 1
        if mode in ('full','screen'):
            c[mode+'_hit'] = int(pick == j)
        else:
            for tag, pool in [('lower',left), ('higher',right), ('other',other),
                              ('overlap',other & (left|right))]:
                c[mode+'_'+tag] = int(pick in pool)
    c['lost_hit'] = int(choice['full']==j and choice['screen']!=j)
    for old,new in [('full','screen'), ('hide','after'), ('hide','before'),
                    ('hide','oracle'), ('after','before')]:
        x,y = choice[old],choice[new]
        if x != y:
            kind = 'loss' if y is None else 'gain' if x is None else 'reroute'
            c[old+'_'+new+'_'+kind] += 1
    return c


def check(root):
    folder = Path(__file__).parent
    verify = runpy.run_path(str(folder/'id_landverify.py'))
    raw = (root/'screen.json').read_bytes()
    assert sha256(raw).hexdigest() == '2c32f3b9f570cba56b1826ddec85a2e0af39c30dcb25f537031a3b61a309bec8'
    screen = {key(r):r for r in json.loads(raw)}
    rows = json.loads((root/'roster.json').read_bytes())
    with (folder/'id-landcal.csv').open() as f:
        cuts = {r['day']:float(r['cutoff_deg']) for r in csv.DictReader(f) if r['cutoff_deg']}
    tests = list(verify['replay'](rows))
    assert len(screen)==len(tests)==102 and {key(r) for r,*_ in tests}==screen.keys()
    for gate in ('nested','15'):
        for arm in ('edges','plus','minus'):
            byday = {}
            for day in sorted(cuts):
                held = [r for r in rows if r['day']==day]
                a,b = ({r[k] for r in held} for k in ('a','b'))
                q = verify['rotation']([r for r in rows if r['a'] not in a and r['b'] not in b])
                c = Counter()
                for r,top,best,backup in tests:
                    if r['day'] != day:
                        continue
                    d = angles(q,r)
                    j = r['j']
                    assert np.argmin(d)==top and abs(min(d)-best)<1e-9
                    assert abs(min(np.delete(d,j))-backup)<1e-9
                    other = {s['j'] for s in held if key(s)[:3]==key(r)[:3] and s['i']!=r['i']}
                    c.update(evaluate(d,j,screen[key(r)][arm],other,cuts[day] if gate=='nested' else 15))
                byday[day] = c
            total = sum(byday.values(),Counter())
            print(gate, arm, dict(sorted(total.items())))
            names = 'n full_hit screen_hit lost_hit hide after before oracle'.split()
            print(*names)
            for day,c in byday.items():
                print(day,*(c[n] for n in names),'omit',*(total[n]-c[n] for n in names))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
