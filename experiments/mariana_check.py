"""Recount via per-event data frames and check the timing and angle alternatives."""
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import mean
import sys
import warnings

import numpy as np
import rdata


def slot(obj, name):
    s = obj.attributes
    while s.value is not None:
        key = s.tag
        if key.referenced_object is not None:
            key = key.referenced_object
        if rdata.conversion.convert(key) == name:
            return s.value[0]
        s = s.value[1]
    raise KeyError(name)


def frames(root):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        obj = rdata.parser.parse_file(next(root.glob('*DS3_dets.rda'))).object
        events = slot(obj, 'events')
        labels = rdata.conversion.convert(slot(events, 'names'))
        for label, event in zip(labels, events.value):
            if rdata.conversion.convert(slot(event, 'species'))['id'][0] != 'Pm110':
                continue
            ds = slot(event, 'detectors')
            names = list(rdata.conversion.convert(slot(ds, 'names')))
            df = rdata.conversion.convert(ds.value[names.index('Click_Detector_1')])
            second = df[df.Channel == '2'].sort_values(['UTC', 'angle', 'angleError', 'UID'])
            assert second.UID.is_unique
            yield label.split('.')[-1], second


def bound(frame):
    # Smallest k for which every set spanning <=3 s has a common
    # angle, found by testing interval intersection at each timestamp.
    a, e = (frame[k].to_numpy() for k in ('angle', 'angleError'))
    t = np.rint(frame.UTC.to_numpy()*1e6).astype(int)
    end = np.searchsorted(t, t+3000000, side='right')
    lo, hi = 0., 8.
    for _ in range(52):
        mid = (lo+hi)/2
        lower, upper = a-mid*e, a+mid*e
        if all(lower[i:j].max() <= upper[i:j].min() for i, j in enumerate(end)):
            hi = mid
        else:
            lo = mid
    return hi


def evaluate(frame, code, label):
    shift = len(frame)*int(label[-1])//4
    a, err = (np.roll(frame[k].to_numpy(), -shift) for k in ('angle', 'angleError'))
    t = np.rint(frame.UTC.to_numpy()*1e6).astype(int)
    uid = frame.UID.to_numpy()
    sep = abs(a[:, None]-a)
    gap = t[:, None]-t
    far = sep > (err[:, None]+err if label.startswith('full') else .075)
    same = sep <= .025
    prev = np.where(same & (gap>0), np.arange(len(t)), -1).max(axis=1)
    valid = (prev >= 0) & (t-t[prev] >= 200000) & (t-t[prev] <= 1500000)
    cases, offers = [], []
    for k in np.flatnonzero(valid):
        j = prev[k]
        other = far[k] & far[j]
        eligible = valid & (t >= t[j]+40000) & (t <= t[k]-40000) & other & other[prev]
        if eligible.sum()>1:
            continue
        x = tuple()
        if eligible.any():
            u = np.flatnonzero(eligible)[0]
            x = prev[u], u
            offers.append(tuple(uid[list((*x, j, k))]))
        future = np.flatnonzero(same[k] & (gap[:, k]>0) & (gap[:, k]<=1500000))
        if not len(future) or t[future[0]]-t[k]<=40000:
            continue
        z = future[0]
        cases.append(('cue' if x else 'alone', *uid[[j, k, z]], t[k]-t[j], t[z]-t[k]))
    return cases, offers


def checks(frame, issues, cases):
    time = dict(zip(frame.UID, np.rint(frame.UTC.to_numpy()*1e6).astype(int)))
    a = dict(zip(frame.UID, frame.angle))
    err = dict(zip(frame.UID, frame.angleError))
    used, control_ids = set(), set()
    live = {k: (first, end, j) for first, end, j, k in issues}
    groups = defaultdict(list)

    def gain(x, y):
        return (10*abs(y-x)-abs(10*y-11*x))/10000

    for kind, j, k, z, x, y in cases:
        if kind != 'cue':
            continue
        first, end, prev = live.pop(k)
        assert j == prev
        marks = {first, end, j, k, z}
        groups['all'].append((x, y))
        if not marks.intersection(used):
            groups['disjoint'].append((x, y))
            used.update(marks)
        if abs(time[end]-time[first]-x)>20000:
            groups['drop_fixed'].append((x, y))
        if all(abs(a[r]-a[s])>1.5*(err[r]+err[s]) for r, s in product((first, end), (j, k))):
            groups['wide'].append((x, y))
        options = [(abs(p-x), abs(time[v]-time[k]), v, p, q) for key, _, v, _, p, q in cases
                   if key == 'alone' and abs(p-x)<=25000 and abs(a[k]-a[v])<=.025]
        if options:
            _, _, v, p, q = min(options)
            control_ids.add(v)
            groups['matched'].append((x, y))
            groups['control'].append((p, q))
    missing = sum((time[k]-time[j])/10000 for k, (_, _, j) in live.items())
    print('unknown', len(live), missing, 'unique controls', len(control_ids))
    for label, data in groups.items():
        changes = [gain(x, y) for x, y in data]
        print('subset', label, len(data), sum(v>0 for v in changes),
              mean(changes), sum(changes))
    # Convex L1. A minimum is attained at a boundary or an observed ratio.
    x, y = np.array(groups['all']).T/1000
    best, fraction = min((np.mean(abs(y-x*(1+q))), q)
                         for q in np.r_[0, .1, np.clip(y/x-1, 0, .1)])
    print('best', fraction, best, np.mean(abs(y-x))-best)


def verify(root, log):
    offers, cases, samples = defaultdict(list), defaultdict(list), {}
    totals = defaultdict(list)
    for line in log.read_text().splitlines():
        r = line.split()
        if r[0] == 'sample':
            samples[r[1]] = r
        elif r[0] == 'target':
            cases[r[1], r[2]].append((*r[3:7], int(r[7]), int(r[8])))
        elif r[0] == 'issue':
            offers[r[1], r[2]].append(tuple(r[3:7]))
    for code, raw in frames(root):
        s = samples.pop(code)
        t = np.rint(raw.UTC.to_numpy()*1e6).astype(int)
        clean = raw[np.r_[True, np.diff(t)>20000]]
        assert (len(raw), len(clean)) == (int(s[3]), int(s[4]))
        assert abs(bound(raw)-float(s[5]))<1e-8 and abs(bound(clean)-float(s[8]))<1e-8
        for strength, k in product(('full', 'weak'), range(4)):
            label = strength+str(k)
            got, called = evaluate(clean, code, label)
            assert cases.pop((code, label), []) == got
            assert offers.pop((code, label), []) == called
            if label == 'full0' and called:
                checks(clean, called, got)
            for key, _, _, _, x, y in got:
                totals[s[2], label, key].append((abs(y-x)/1000, abs(10*y-11*x)/10000))
    assert not samples and not cases and not offers
    count = 0
    for line in log.read_text().splitlines():
        r = line.split()
        if r[0] == 'day':
            group = totals.pop(tuple(r[1:4]))
            assert len(group) == int(r[4]) and sum(i>j for i, j in group) == int(r[5])
            assert max(abs(np.mean(group, axis=0)-np.array(r[6:8], float))) < 1e-6
            count += len(group)
    assert not totals
    print('checked', count, 'targets including rotations and sensitivity')


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
