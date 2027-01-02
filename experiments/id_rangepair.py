"""Common-minute comparisons against every rival. Only aggregate outputs."""
from itertools import combinations
from pathlib import Path
import csv
import runpy
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE/'measured-whales'


def compare(method, values, ref, far, masks, seq, mic):
    err = {k: abs(values/range_ - 1) for k, range_ in far.items()}
    for k in far:
        if k == ref:
            continue
        a, b = masks[ref], masks[k]
        common = a & b
        eligible = b.sum() >= 2
        own_a = np.median(err[ref][a]) <= .20
        own_b = eligible and np.median(err[k][b]) <= .20
        tags = {'all'}
        if eligible:
            tags.add('eligible')
            if not (own_a and own_b):
                tags.add('own_'+('ref_only' if own_a else 'rival_only' if own_b else 'neither'))
        if own_a and own_b:
            tags.add('own_joint')
        if common.sum() < 2:
            if eligible:
                tags.add('insufficient_common')
            if own_a and own_b:
                tags.add('joint_lost_support')
        else:
            tags.add('common')
            e, f = err[ref][common], err[k][common]
            u, v = np.median(e), np.median(f)
            tags.add('ref_closer' if u < v else 'rival_closer' if v < u else 'tie')
            if max(u,v) > .20:
                tags.add('common_'+('ref_only' if u <= .20 else 'rival_only' if v <= .20 else 'neither'))
            together = ((e <= .20) & (f <= .20)).sum() >= 2
            if together:
                tags.add('two_rows')
            if max(u,v) <= .20:
                tags.add('common_joint')
                tags.add('joint_preserved' if own_a and own_b else 'joint_gained')
                if together:
                    tags.add('common_joint_two_rows')
            elif own_a and own_b:
                tags.add('joint_lost_with_support')
        yield method, seq, mic, ref, k, tags


def collect():
    parent = runpy.run_path(str(DATA/'count.py'))
    judge = parent['Judge'](DATA, parent['TEST'])
    assert len(judge.P) == 7
    series = parent['table'](DATA/'every_whale.csv')
    minutes = parent['table'](DATA/'minutes.csv')
    assert len(series) == 19
    rows = []
    eligible = 0
    for i, w in enumerate(series):
        mic = w['microphone']
        lines = [r for r in minutes if r['microphone'] == mic and r['whale'] == w['whale']]
        assert len(lines) == int(w['minutes'])
        qualifies = len(lines) >= 4 and float(w['score']) >= 4
        eligible += qualifies
        if w['counts'] != '1':
            continue
        assert qualifies
        ref = int(w['likest'])
        t, echo, copy = (np.array([float(r[k]) for r in lines]) for k in ('s','echo','copy'))
        assert len(np.unique(t)) == len(t)
        far, masks = {}, {}
        for k in judge.P:
            far[k], _, masks[k] = judge.far(k, mic, t)
        assert masks[ref].sum() == int(w['placed']) >= 2
        depth = parent['TEST'][mic][4]
        for name, value, field in [('both',parent['both'](echo,copy,depth,4.5)[0],'wrong'),
                                   ('surface',parent['guess'](echo,depth,700),'wrong_guess')]:
            own = np.median(abs(value/far[ref]-1)[masks[ref]])
            assert round(float(own),3) == float(w[field])
            rows.extend(compare(name,value,ref,far,masks,i,mic))
    return rows, eligible, len(series)


def disjoint(keys):
    for n in range(len(keys), 0, -1):
        for chosen in combinations(keys,n):
            if all(len(set(column)) == n for column in zip(*chosen)):
                return n
    return 0


def summary(rows, eligible, total):
    events = ['all','eligible','insufficient_common','common','own_joint','common_joint',
              'joint_lost_support','joint_lost_with_support','joint_preserved','joint_gained',
              'two_rows','common_joint_two_rows','ref_closer','rival_closer','tie']
    for panel in ('own','common'):
        events += [panel+'_'+label for label in ('ref_only','rival_only','neither')]
    for method in ('both','surface'):
        for event in events:
            selected = [r for r in rows if r[0] == method and event in r[-1]]
            keys = {(r[2],r[3]) for r in selected}
            yield dict(method=method, event=event, total=total, signal=eligible,
                       comparisons=len(selected), sequences=len({r[1] for r in selected}),
                       mic_ref=len(keys), microphones=len({m for m,k in keys}),
                       references=len({k for m,k in keys}), disjoint=disjoint(keys))


if __name__ == '__main__':
    data = list(summary(*collect()))
    with (HERE/'id-rangepair.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
