"""Audit local BLE2019-705 directions and upstream echo flags."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import runpy
import sys
import numpy as np


def metadata(folder, device):
    def records(name):
        with (folder / name).open() as f:
            return [r for r in csv.DictReader(f) if r['recorder'] == device]
    row, = records('recorders.csv')
    assert not records('moved.csv')
    a, b = np.radians([float(row['lean']), float(row['toward'])])
    return np.array([np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)])


def marks(m, root, stamp, start):
    rows = m['db'].execute('''SELECT "second", x, y, up, height, echo
        FROM read_parquet(?) WHERE recording=? AND "second">=? AND "second"<?
        AND loud>11.8 AND alike>0.4 AND khz<4.6 ORDER BY "second",x,y,up''',
        [str(root/(m['B']+'.parquet')), stamp, start, start+30]).fetchall()
    z = np.asarray(rows, float)
    times = np.rint(z[:, 0]*1e6).astype('i8') - start*1000000
    size = np.linalg.norm(z[:, 1:4], axis=1)
    keep = (abs(size-1)<.12) & (times>=0) & (times<30000000)
    t, u = m['early'](m['B'], stamp, start)
    np.testing.assert_array_equal(times[keep], t)
    np.testing.assert_array_equal(z[keep, 1:4]/size[keep, None], u)
    assert np.isfinite(z[keep]).all()
    flags = defaultdict(set)
    for k, v in zip(t, z[keep, 5]):
        flags[k].add(int(v))
    return m['groups'](t, u), flags, u, z[keep, 4]


def audit(m, root, vertical):
    raw = (root/'fork.json').read_bytes()
    runpy.run_path(str(Path(__file__).with_name('id_raybuild.py')))['validate'](raw)
    offsets = {(a,b,t):by for t,a,_,b,by in m['windows']()}
    counts = defaultdict(Counter)
    errors = defaultdict(list)
    for r in json.loads(raw):
        start = offsets[r['a'],r['b'],r['t']]
        groups, flags, u, height = marks(m, root, r['b'], start)
        degrees = np.degrees(np.arcsin(np.clip(np.c_[u @ vertical,u[:,2]], -1, 1)))
        err = np.abs(degrees - height[:, None])
        c = counts[r['day']]
        errors[r['day']].append(err)
        c['queries'] += 1
        for alt in r['alts']:
            axis, times = groups[alt['j']]
            np.testing.assert_allclose(axis, alt['y'], atol=1e-10, rtol=0)
            hits = sum(flags[k] == {1} for k in times)
            unclear = sum(len(flags[k]) != 1 for k in times)
            c.update(alts=1, marks=len(times), flagged=hits, unclear=unclear,
                     any_echo=int(hits>0), majority=int(hits*2>len(times)),
                     all_echo=int(hits==len(times)))
    total = Counter()
    for daily in counts.values():
        total.update(daily)
    counts['all'] = total
    errors['all'] = [x for daily in errors.values() for x in daily]
    for day, c in sorted(counts.items()):
        e = np.vstack(errors[day])
        yield dict(day=day, **c, filtered=len(e),
                   vertical_mae=f'{e[:,0].mean():.6f}', vertical_max=f'{e[:,0].max():.6f}',
                   mast_mae=f'{e[:,1].mean():.6f}', mast_max=f'{e[:,1].max():.6f}')


if __name__ == '__main__':
    folder = Path(__file__).parent
    m = runpy.run_path(str(folder / 'id_bandnull_approach.py'))
    v = metadata(folder / 'whale-minutes', m['B'])
    print(v.tolist())
    result = list(audit(m, Path(sys.argv[1]), v))
    with (folder/'id-rayframe.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        out.writeheader()
        out.writerows(result)
