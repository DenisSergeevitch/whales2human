"""One deployment pair. Match the clocks before checking the depth forecast."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat

FILES = {
    'calves.pdf': '01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf',
    'sw16_133aprh10.mat': '06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261',
    'sw16_133bprh13.mat': '83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3',
    'sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'dswp-2014-2016-retagged-maor-2025.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
}


def seconds(x):
    # The 0 and 6 hour ticks in page points.
    return (x - 217.894) * 21600 / 305.8


def trace(draw, file, name, zero, metres):
    tag = loadmat(file, variable_names=['p', 'fs'])
    fs = tag['fs'].item()
    depth = tag['p'].flatten().astype(float)
    line, = [d for d in draw if len(d['items']) > 300 and
             abs(d['rect'].y0 - zero) < 1 and d['color'] == (0, 0, 0)]
    t, y = np.array([(seconds(i[-1].x), (i[-1].y - zero)*metres)
                     for i in line['items']]).T
    early = t < max(t)/2

    def error(offset, mask):
        measured = depth[np.rint((t[mask]+offset)*fs).astype(int)]
        return np.mean(abs(y[mask]-measured))

    offsets = np.array([error(k, early) for k in range(3501)])
    k = int(offsets.argmin())
    later = error(k, ~early)
    print(f'{name} {fs:g} Hz {len(depth)} samples | vertices {sum(early)}+{sum(~early)}'
          f' | offset {k} s MAE {offsets[k]:.3f}/{later:.3f} m'
          f' | zero later {error(0, ~early):.3f} m')
    assert later < 2
    strips = [(seconds(d['rect'].x0)+k, seconds(d['rect'].x1)+k)
              for d in draw if d['color'] and abs(d['color'][0]-.749) < .001
              and zero-5 < d['rect'].y0 < zero]
    # [s-1, s) in file seconds, index zero at second zero.
    stops = np.ceil(np.arange(int(len(depth)/fs)+1)*fs).astype(int)
    means = np.r_[np.nan, np.add.reduceat(depth[:stops[-1]], stops[:-1])/np.diff(stops)]
    return means, k, k+max(t), strips


def annotated(file, tag):
    with open(file, newline='') as f:
        return [r for r in csv.DictReader(f) if r['REC'].startswith('sw133'+tag)]


def intervals(r):
    return [float(r['ICI'+str(i)]) for i in range(1, int(r['nClicks']))]


def join(s01, s19, tags):
    rows = []
    for name, tag in zip('ab', tags):
        strips = tag[-1]
        a, b = [annotated(f, name) for f in (s01, s19)]
        rows.append(b)
        for label, series in [('S01', a), ('S19A', b)]:
            times = [float(r['TsTo']) for r in series]
            errors = np.array([min(max(low-t, t-high, 0) for low, high in strips)
                               for t in times])
            print(f'{name} {label} {len(strips)} strips, start within 2 s'
                  f' {sum(errors <= 2)}/{len(times)} max miss {max(errors):.2f} s')
        # One S01 single has no ICI and no S19A counterpart.
        single = [r for r in a if int(r['nClicks']) == 1]
        for r in single:
            print("  S01 single only", r['REC'], r['TsTo'])
        a = [r for r in a if int(r['nClicks']) > 1]
        # Match within REC in start order. Check that the actual gaps agree.
        order = lambda r: (r['REC'], float(r['TsTo']))
        delta = []
        for u, v in zip(sorted(a, key=order), sorted(b, key=order), strict=True):
            assert u['REC'] == v['REC'] and np.allclose(intervals(u), intervals(v), atol=.001)
            delta.append(float(u['TsTo'])-float(v['TsTo']))
        print(f'{name} S01 minus S19A {min(delta):.4f} to {max(delta):.4f} s')
    a, b = rows
    edges = [(i, j) for i, u in enumerate(a) for j, v in enumerate(b)
             if int(u['nClicks']) == int(v['nClicks']) >= 4
             and max(abs(x-y) for x, y in zip(intervals(u), intervals(v))) <= .002]
    left, right = [Counter(x[n] for x in edges) for n in (0, 1)]
    pairs = [(float(a[i]['TsTo']), float(b[j]['TsTo'])) for i, j in edges
             if left[i] == right[j] == 1 and float(a[i]['Whale']) == 1
             and float(b[j]['Whale']) > 1]
    delta = [x-y for x, y in pairs]
    print(f'edges {len(edges)}, unique directed {len(pairs)},'
          f' offset {min(delta):.4f} to {max(delta):.4f} s')
    for x, y in pairs:
        print(f'  adult {x:.4f} calf {y:.4f} difference {x-y:.4f}')
    assert max(pairs)[0]-min(pairs)[0] >= 3600 and np.ptp(delta) <= 2
    return round(np.median(delta))


def read(folder):
    for f, target in FILES.items():
        assert hashlib.sha256((folder/f).read_bytes()).hexdigest() == target, f
    pdf, fa, fb, s01, s19 = [folder/k for k in FILES]
    with pymupdf.open(pdf) as paper:
        draw = paper[3].get_drawings()
    a = trace(draw, fa, 'adult', 270.185, 400/24.208)
    b = trace(draw, fb, 'calf', 61.794, 200/26.897)
    delta = join(s01, s19, (a, b))
    circles = [d['rect'] for d in draw if d['color'] == (0, 0, 0)
               and 265 < d['rect'].y0 < 329 and 7.5 < d['rect'].width < 7.8
               and 7.5 < d['rect'].height < 7.8
               and [i[0] for i in d['items']] == ['c']*4]
    marks = np.sort([seconds((r.x0+r.x1)/2)+a[1] for r in circles])
    print(f'{len(marks)} circles | adult minus calf {delta} s')
    y = np.array([((r.y0+r.y1)/2-270.185)*400/24.208 for r in circles])
    ticks = np.arange(len(a[0]))-.5
    x = np.array([seconds((r.x0+r.x1)/2)+a[1] for r in circles])
    integer = [(np.mean(abs(a[0][np.rint(x).astype(int)+k]-y)), k)
               for k in range(-130, 131)]
    print(f'rounded-centre MAE {integer[130][0]:.3f} m, best shift {min(integer)[1]} s')
    for step in (0, .229):
        errors = abs(np.interp(x+seconds(217.894+step), ticks, a[0])
                     - y - step*400/24.208)
        print(f'{step:g} pt | interpolated MAE {errors.mean():.3f} m'
              f', maximum {max(errors):.3f} m')
    best = min((np.mean(abs(np.interp(x+k/10, ticks, a[0])-y-.229*400/24.208)), k/10)
               for k in range(100, 211))
    print(f'with vertical correction best tenth {best[1]:.1f} s MAE {best[0]:.3f} m')
    return a, b, delta, marks


def recent(times, marks):
    i = np.searchsorted(marks, times-10) - 1
    ages = times - marks[i]
    return np.where((i >= 0) & (ages <= 70), ages, np.inf)


def forecast(a, b, delta, marks, detail=False):
    a0, b0 = a[0], b[0]
    start, stop = max(a[1], b[1]+delta), min(a[2], b[2]+delta)
    markers = marks[(marks >= start) & (marks < stop)]
    grid = np.arange(30*int(np.ceil(start/30)), stop, 30, dtype=int)
    t = grid[(grid >= start+90) & (grid+60 <= stop)]
    u = t-delta
    ok = np.isfinite(a0[t]+a0[t-60]+b0[u]+b0[u-30]+b0[u+60])
    deep = ok & (b0[u] >= 20)
    keep = deep & (a0[t] >= b0[u]+100)
    if detail:
        print(f'span {start}..{stop:.2f} s | {len(markers)} circles'
              f' | {len(grid)} grid - {len(grid)-len(t)} edges - {sum(~ok)} missing'
              f' - {sum(ok & ~deep)} shallow - {sum(deep & ~keep)} separation')
    t, u = t[keep], u[keep]
    above = b0 >= 20
    group = np.maximum.accumulate(np.where(above & ~np.roll(above, 1),
                                           np.arange(len(above)), 0))[u]
    change = b0[u]-b0[u-30]
    shared = change + np.clip((a0[t]-a0[t-60])/5, -10, 10)
    ages = recent(t, markers)
    cue = np.isfinite(ages)
    truth = b0[u+60]
    predictions = np.maximum(0, b0[u]+np.array([np.zeros_like(t), change,
                                                change+10*cue, shared, shared+10*cue]))
    errors = abs(truth-predictions)
    gains = errors[3]-errors[4]
    denominator = len(t)
    shifts = np.arange(30, stop-start-30+1e-8, 30)
    possible = errors[3]-abs(truth-np.maximum(0, b0[u]+shared+10))
    controls = []
    for step in shifts:
        rotated = np.sort((markers+step-start) % (stop-start)+start)
        controls.append(possible[np.isfinite(recent(t, rotated))].sum())
    exceed = sum(np.asarray(controls) >= gains.sum()-1e-8)
    n = int(cue.sum())
    print(f'offset {delta:5} | {denominator} eligible, {n} cues, {denominator-n} unmarked'
          f' | excursions {len(set(group[cue]))}/{len(set(group))}'
          f' | all-grid gain {gains.mean():+.3f} | shifts {exceed}/{len(shifts)}'
          f' inclusive {(exceed+1)/(len(shifts)+1):.3f}')
    print('  marked MAE Last Motion Motion+ Shared Shared+',
          ' '.join(f'{x:.3f}' for x in errors[:, cue].mean(axis=1)))
    if not detail:
        return
    print('  all-grid MAE', ' '.join(f'{x:.3f}' for x in errors.mean(axis=1)))
    print('  unmarked MAE', ' '.join(f'{x:.3f}' for x in errors[:, ~cue].mean(axis=1)))
    print('  wins/ties/losses', sum(gains > 0), sum((gains == 0) & cue), sum(gains < 0))
    for label, selection in [('going down', change > 0), ('other', change <= 0)]:
        k = cue & selection
        print(f'  {label} {sum(k)} marked gain {gains[k].mean():+.3f}')
    print('  calf excursion start | marks/grid | mean gain | marked gain elsewhere')
    for g in sorted(set(group)):
        k, other = (group == g) & cue, (group != g) & cue
        inside = f'{gains[k].mean():+.3f}' if any(k) else 'NA'
        print(f'  {g} {sum(k)}/{sum(group == g)} {inside} {gains[other].mean():+.3f}')
    print('  adult issue | latest age | outcome minus Shared and Shared+ (m)')
    for i in np.flatnonzero(cue):
        print(f'  {t[i]} {ages[i]:.2f} {truth[i]-predictions[3,i]:+.2f}'
              f' {truth[i]-predictions[4,i]:+.2f}')
    return ages[cue]


def main(path):
    a, b, delta, marks = read(path)
    displacement = seconds(217.894+.229)
    for offset in (0, displacement):
        print(f'\nCircle correction {offset:.3f} s')
        ages = forecast(a, b, delta, marks+offset, True)
        if not offset:
            print(f'latest after issue if corrected {sum(ages <= displacement)}/{len(ages)}')
        for d in (delta-5, delta+5, a[1]-b[1]):
            forecast(a, b, d, marks+offset)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
