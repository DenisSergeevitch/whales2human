"""Audit whether hidden 705 partners influence removal of candidate groups."""
import csv
import hashlib
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Check version of {path.name}')
    return data


def key(r):
    return r['a'], r['b'], r['t'], r['i']


def audit(root):
    script = HERE / 'id_landbeam.py'
    checked(script, 'e384f3102d9e352fe563eecdd416f6c3d1b91981cc0e95c63de0bcc6ed263a5c')
    beam = runpy.run_path(str(script))
    raw = (root / 'roster.json').read_bytes()
    assert beam['check_roster'](raw) == beam['DIGEST']
    rows = json.loads(raw)
    by_key = {key(r): r for r in rows}
    queries = beam['score'](rows)
    graph = json.loads(checked(root / 'screen.json',
                       '2c32f3b9f570cba56b1826ddec85a2e0af39c30dcb25f537031a3b61a309bec8'))
    edges = {key(r): {tuple(e) for e in r['edges']} for r in graph}
    assert len(edges) == len(graph) == len(queries) == 102
    assert set(edges) == set(map(key, queries))
    cal = checked(HERE / 'id-landcal.csv',
                  '05fd3e46ee15c0cd0fc50221d98f61440fa4d3bef20d9e6edf0793b797fcc285')
    cuts = {r['day']: r for r in csv.DictReader(cal.decode().splitlines()) if r['cutoff_deg']}
    unit = beam['unit']
    for day in sorted(cuts):
        a, b = ({r[k] for r in rows if r['day'] == day} for k in ('a', 'b'))
        rot = beam['fit']([r for r in rows if r['day'] != day and r['a'] not in a and r['b'] not in b])
        assert rot is not None
        daily = [q for q in queries if q['day'] == day]
        cut = float(cuts[day]['cutoff_deg'])
        assert sum(q['backup_deg'] <= cut for q in daily) == int(cuts[day]['substitute'])
        for q in daily:
            k = key(q)
            r, e, j = by_key[k], edges[k], q['j']
            d = np.degrees(np.arccos(np.clip(unit(r['ys']) @ (rot @ unit(r['x'])), -1, 1)))
            assert all(0 <= x < len(d) and 0 <= y < len(d) and x != y for x, y in e)
            others = {s['j'] for s in rows if key(s)[:3] == k[:3] and s['i'] != r['i']}
            assert j not in others
            lower = {x for x, y in e if y == j}
            higher = {y for x, y in e if x == j}
            left = set(range(len(d))) - {j}
            lists = dict(base=left, oracle=left-lower-higher,
                         before=left-{y for x, y in e},
                         after=left-{y for x, y in e if j not in (x, y)})
            assert lists['before'] <= lists['after'] <= left
            assert np.isclose(min(d[list(left)]), q['backup_deg'])
            for gate, radius in [('nested', cut), ('15', 15)]:
                choices = {}
                for mode, ids in lists.items():
                    order = sorted(ids, key=d.__getitem__)
                    tied = len(order) > 1 and d[order[1]] - d[order[0]] <= 1e-10
                    choices[mode] = order[0] if order and not tied and d[order[0]] <= radius else None
                assert (choices['base'] is not None) == (q['backup_deg'] <= radius)
                for mode, pick in choices.items():
                    base = choices['base']
                    after = choices['after']
                    linked = pick in lower or pick in higher
                    yield day, gate, mode, dict(
                        queries=1, candidates=len(lists[mode]), empty=not lists[mode],
                        issue=pick is not None, hold=pick is None,
                        lost=base is not None and pick is None,
                        rerouted=pick is not None and pick != base and base is not None,
                        gained=base is None and pick is not None,
                        lower=pick in lower, higher=pick in higher,
                        other384=pick in others, overlap=linked and pick in others,
                        neither=pick is not None and not linked and pick not in others,
                        fewer_vs_after=len(lists[mode]) < len(lists["after"]),
                        lost_vs_after=after is not None and pick is None,
                        changed_vs_after=pick is not None and after is not None and pick != after)


def main(root):
    records = list(audit(root))
    with (HERE / 'id-landmask.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['day', 'gate', 'mode', *records[0][3]])
        days = sorted({r[0] for r in records})
        for day in ['all', *days, *['omit-' + d for d in days]]:
            for gate in ('nested', '15'):
                for mode in ('base', 'oracle', 'before', 'after'):
                    rows = [r for d, g, m, r in records if g == gate and m == mode
                            and (day in ('all', d) or day.startswith('omit-') and day[5:] != d)]
                    writer.writerow([day, gate, mode, *[sum(r[k] for r in rows) for k in rows[0]]])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
