"""Hawaiian parallax audit. No geographic coordinates printed."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import navigation
import scene
import movement


def audit(t, p, az, legs):
    for w in (3., 8.):
        print('width', w, movement.assess((t, p, az[:, 0], w, 1538)))
    print('frozen midpoint', movement.assess((t, p*0, az[:, 0], 5., 1538)))
    for k, leg in enumerate(legs, 1):
        m = np.arange(len(t)) != k
        print('omit', leg, movement.assess((t[m], p[m], az[m, 0], 5., 1538)))
    for mode in ('near', 'far', 'free'):
        rows = []
        for side in product((0, 1), repeat=len(t)):
            a = az[np.arange(len(t)), side]
            rows.append(movement.bounds((t, p, a, 5., 1538), mode))
        lo, hi = np.array(rows).T
        print('side count', len(rows), mode, 'minimum bounds', np.round([min(lo), min(hi)], 6),
              'lower >2', sum(lo > 2), 'upper <=2', sum(hi <= 2))


def pair(legs, at, c):
    utc, delay, side = legs['2']
    records = scene.rows('far-groups-codas.csv')
    rows = [records[k-2] for k in (699, 701)]
    t = np.array([float(r['start'])+.862 for r in rows])
    lag = np.array([float(r['delay_ms']) for r in rows])
    assert np.all([np.any((utc == x) & (delay == y)) for x, y in zip(t, lag)])
    p, heading = at(t)
    az = heading+side*scene.cone(lag, c)
    delta = (az[1]-az[0]+180) % 360-180
    print('699/701 azimuths and difference', az.round(6), round(delta, 6))
    if 10 < delta < 170:
        # Nonnegative projection of the first ray, nonpositive for the second.
        d = scene.unit(az[0]-85)@(p[0]-p[1])
        dr = np.linalg.norm(p[1]-p[0])
        dt = t[1]-t[0]
        if d > 0:
            print('projected step m / 2 m/s budget m / speed floor',
                  np.round([d, 2*(dt+dr/c)/(1-2/c), d/(dt+(d+dr)/c)], 7))


def individual(t, az, legs, at, primary):
    times, angles = [t[:1]], [az[:1]]
    for utc, delay, sign in legs.values():
        times.append(utc)
        angles.append(at(utc)[1]+sign*scene.cone(delay, 1538))
    order = np.argsort(np.concatenate(times))
    t = np.concatenate(times)[order]
    az = np.concatenate(angles)[order]
    assert np.all(np.diff(t) > 0) and order[0] == 0
    p, _ = at(t)
    for width in ((5., 8.) if primary else (5.,)):
        args = t, p-p[0], az, width, 1538
        print('individual', len(t), 'width', width, 'enclosure and witnesses m',
              np.round(movement.interval(args), 3))
        movement.pair_bound(*args)
        if len(legs) == 4 and width == 8:
            movement.near_example(t, p-p[0], az, 1538)
            print('individual D 8 near speed bounds', np.round(movement.bounds(args, 'near'), 6))


def run(folder):
    folder.mkdir(parents=True, exist_ok=True)
    trains, groups, samos = scene.inputs()
    for g, legs in groups.items():
        print('members', g, [(leg, len(d[0])) for leg, d in legs.items()])
    gp, de = [navigation.gps(folder, name) for name in navigation.FEEDS]
    for t, ground in (gp, de):
        ends = navigation.interp(t, ground, [2446.861, 2506.861])
        print('ship displacement m', round(np.linalg.norm(ends[1]-ends[0]), 3),
              'repeat positions', sum(np.linalg.norm(np.diff(ground, axis=0), axis=1) == 0))
    nominal = navigation.tow(gp)
    print('near / far / free min speed bounds m/s, then 0 and 2 m/s range floors m')
    variants = [('primary', nominal, 1538), ('DEGGA', navigation.tow(de), 1538),
                ('no drift', navigation.tow(gp, (0., 0.)), 1538), ('SAMOS', samos, 1538),
                ('slow sound', nominal, 1450), ('fast sound', nominal, 1600)]
    for name, at, c in variants:
        print(name)
        scene.short(trains, at, c)
        pair(groups["A"], at, c)
        first = name == 'primary'
        for k, label, g, t, p, az in scene.scenes(trains, groups, at, c):
            if not first and label != g:
                continue
            if first and label == g:
                print('case', k, g, 'reception s', t.round(4), 'bearings', az[:, 0].round(5),
                      'baseline m', np.linalg.norm(p, axis=1).round(1))
            result = movement.assess((t, p, az[:, 0], 5., c), first and label == g)
            print('match' if label == g else 'rival', k, g, result)
            if first and label == g:
                audit(t, p, az, groups[g])
                print('medians enclosure and witnesses m',
                      np.round(movement.interval((t, p, az[:, 0], 5., c)), 3))
                movement.two_legs(t, p, az[:, 0], g)
            if label == g and c == 1538:
                individual(t, az[:, 0], groups[g], at, first)


if __name__ == '__main__':
    np.set_printoptions(linewidth=180, suppress=True)
    run(Path(sys.argv[1]).resolve())
