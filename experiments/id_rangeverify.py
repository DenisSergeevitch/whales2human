"""Follow the original sequences, without equating track labels across fits."""
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
rules = runpy.run_path(str(HERE/'id_rangeselect.py'))
DATA = rules['SRC']
METHODS = ('both','surface','nearest','support')
STATUS = ('few_clicks','low_support','runner','few_minutes','verified')


def evaluate(judge, positions, c, mic, times, clicks, ranges):
    judge.P = positions
    options = {}
    for k in positions:
        far, _, ok = judge.far(k, mic, times)
        if ok.sum() >= 2:
            options[k] = dict(support=int(ok.sum()), **{
                name: c['off'](r[ok], far[ok]) for name, r in ranges.items()})
    picks = {name: rules['decide'](options, name) for name in METHODS}
    valid = [k for k in positions if judge.far(k, mic, clicks)[2].sum() >= 20]
    scores = {k:judge.support(k, mic, clicks) for k in valid}
    order = sorted(valid, key=scores.get, reverse=True)
    if not valid:
        reason = 'few_clicks'
    elif scores[order[0]] < .75:
        reason = 'low_support'
    elif len(order)>1 and scores[order[0]] < 2*max(0.,scores[order[1]]):
        reason = 'runner'
    elif order[0] not in options:
        reason = 'few_minutes'
    else:
        reason = 'verified'
    ref = order[0] if reason=='verified' else None
    outcome = {m: 'hold' if k is None else 'unverified' if ref is None else
               'correct' if k == ref else 'wrong' for m,k in picks.items()}
    return reason, len(options), len(positions)-len(valid), ref, picks, outcome


def cases(tracks):
    rules['verify']()
    c = runpy.run_path(str(DATA/'count.py'))
    judge = c['Judge'](DATA,c['TEST'])
    original = judge.P
    minutes, clicks, panel = [c['table'](DATA/f'{n}.csv') for n in ('minutes','clicks','every_whale')]
    prior = {(r['mic'],r['sequence'],r['method']):r for r in c['table'](HERE/'id-rangedecisions.csv')}
    for w in panel:
        if w['counts'] != '1':
            continue
        mic, seq = w['microphone'], w['whale']
        def subset(lines):
            return [r for r in lines if (r['microphone'],r['whale']) == (mic,seq)]
        t, echo, copy = (np.array([float(r[k]) for r in subset(minutes)]) for k in ('s','echo','copy'))
        assert len(t)>=4 and float(w['score'])>=4
        x = np.array([float(r['s']) for r in subset(clicks)])
        depth = c['TEST'][mic][4]
        ranges = dict(both=c['both'](echo,copy,depth,4.5)[0], surface=c['guess'](echo,depth,700))
        old = evaluate(judge, original, c, mic, t, x, ranges)
        assert old[3] == int(w['likest'])
        for m in METHODS:
            r = prior[mic,seq,m]
            assert int(r['candidates']) == old[1]
            assert old[4][m] == (int(r['pick']) if r['pick'] else None)
        rebuilt = {k:np.asarray(p) for k,p in enumerate(tracks[mic])}
        reason, n, short, _, _, outcome = evaluate(judge, rebuilt, c, mic, t, x, ranges)
        line = dict(mic=mic, sequence=seq, old_candidates=old[1], tracks=len(rebuilt),
                    tracks_under20=short, new_candidates=n, status=reason)
        for m in METHODS:
            line['old_'+m] = old[5][m]
            line['new_'+m] = outcome[m]
        yield line


def summary(data):
    groups = [('all','all',data)]
    for key in ('mic','status'):
        levels = STATUS if key=='status' else 'ABCEF'
        groups.extend((key,v,[r for r in data if r[key]==v]) for v in levels)
    for by, value, rows in groups:
        for method in METHODS:
            def issued(r,when):
                return r[when+'_'+method] != 'hold'
            result = dict(by=by, value=value, method=method, n=len(rows),
                          old_competing=sum(r['old_candidates']>=2 for r in rows),
                          new_competing=sum(r['new_candidates']>=2 for r in rows),
                          verified=sum(r['status']=='verified' for r in rows))
            for a in ('issue','hold'):
                for b in ('issue','hold'):
                    result[a+'_to_'+b] = sum(issued(r,'old')==(a=='issue') and
                                             issued(r,'new')==(b=='issue') for r in rows)
            for when in ('old','new'):
                for label in ('correct','wrong','unverified','hold'):
                    result[when+'_'+label] = sum(r[when+'_'+method]==label for r in rows)
            yield result


if __name__ == '__main__':
    data = list(cases(json.loads(Path(sys.argv[1]).read_bytes())))
    assert len(data)==10
    for name, rows in [('cases',data),('summary',list(summary(data)))]:
        with (HERE/f'id-rangeverify-{name}.csv').open('w',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
