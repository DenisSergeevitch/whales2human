"""Retain the #1090 memberships. Update only the geometry and clocks."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    'far-groups-clicks.csv': 'daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39',
    'far-groups-codas.csv': '826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60',
    'far-groups-ship.csv': '627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7',
    'far_groups.py': '0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d',
    'far-groups.sha256': '4d2fdaa877f3c9b1e15ab521b4498bdd43126f07e321ad2d3451a8159ceb9bd7',
}
for name, digest in PINS.items():
    if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
sys.path.insert(0, str(ROOT))
import far_groups as fg


def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def stamp(file):
    _, day, clock, ms = Path(file).stem.split('_')
    assert day == '20170719'
    return int(clock[:2])*3600+int(clock[2:4])*60+int(clock[4:]), int(ms)/1000


def inputs():
    ship = fg.Array(np.loadtxt(ROOT/'far-groups-ship.csv', delimiter=',', skiprows=1).T)
    c = fg.read_calls(ROOT/'far-groups-codas.csv', ship)
    codas, clicks = rows('far-groups-codas.csv'), rows('far-groups-clicks.csv')
    raw = np.array([float(r['time']) for r in clicks])
    files = sorted({stamp(r['file']) for r in clicks})
    seen, trains = set(), []
    for line, anchor in zip([510, 508, 509], [2593, 2594, 2595]):
        row = codas[line-2]
        start = float(row['start'])
        times = start+np.r_[0., np.cumsum(np.fromstring(row['gaps_ms'], sep=' '))/1000]
        ids = []
        for k, t in enumerate(times):
            j, = np.flatnonzero(abs(raw-t) <= .00005*(1+k)+.0000005)
            assert j not in seen
            seen.add(j)
            ids.append(j)
        assert len(ids) == int(row['clicks']) and np.all(np.diff(ids) > 0)
        assert clicks[anchor-2]['file'] == '1706_20170719_004046_861'
        utc = raw[ids]+[stamp(clicks[j]['file'])[1] for j in ids]
        delay = np.array([float(clicks[j]['delay_ms']) for j in ids])
        index, = np.flatnonzero(c.t == start)
        group, = [g for g in fg.GROUPS if fg.members(c, g, '1')[index]]
        print('train', line, group, 'clicks', len(ids), 'span s', round(np.ptp(utc), 6))
        trains.append((group, utc, delay, ids.index(anchor-2)))

    groups = {}
    for g in fg.GROUPS:
        groups[g] = {}
        for leg in list(fg.GROUPS[g])[1:]:
            m = fg.members(c, g, leg)
            assert m.any()
            corrected = []
            for t in c.t[m]:
                ms, = [ms for start, ms in files if start <= t < start+60]
                corrected.append(t+ms)
            groups[g][leg] = (np.array(corrected), c.delay[m], fg.LEGS[leg][2])
    return trains, groups, lambda sec: ship.at(sec/60)


def unit(deg):
    a = np.radians(deg)
    return np.stack((np.sin(a), np.cos(a)), axis=-1)


def cone(delay, c):
    return np.degrees(np.arccos(-delay*.001*c/36.56))


def bearings(heading, delay, sign, c):
    a = heading[:, None]+sign*cone(delay, c)[:, None]*np.array([1., -1.])
    return (a[0]+np.median(fg.wrap(a-a[0]), axis=0)) % 360


def scenes(trains, groups, at, c):
    later = {}
    for g, legs in groups.items():
        later[g] = []
        for leg, (utc, delay, sign) in legs.items():
            angles = bearings(at(utc)[1], delay, sign, c)
            later[g].append((utc.mean(), angles))
    for k, (label, utc, delay, j) in enumerate(trains, 1):
        angle = bearings(at(utc[[j]])[1], delay[[j]], -1, c)
        for g in groups:
            time, az = zip((utc[j], angle), *later[g])
            t = np.array(time)
            p, _ = at(t)
            yield k, label, g, t, p-p[0], np.array(az)


def short(trains, at, c=1538):
    for k, (_, utc, delay, j) in enumerate(trains, 1):
        p, h = at(utc)
        ray = unit(h[j]-cone(delay[j], c))
        print('short', k, 'span m', round(np.linalg.norm(p[-1]-p[0]), 3),
              'target cone', round(cone(delay[j], c), 4))
        for axis in (unit(h), unit(h[j])):
            errors = []
            for r in (200, 1000, 5000, 10000, 20000):
                to = p[j]+r*ray-p
                model = -36560/c*(axis*to).sum(axis=1)/np.linalg.norm(to, axis=1)
                errors.append(max(abs(model-delay)))
            print('lag errors ms', np.round(errors, 6))
