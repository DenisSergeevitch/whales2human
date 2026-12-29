"""Recount timing support from supplied positions. No localization or echo fit."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import json
from math import dist
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE/'measured-whales'
SHIFTS = [0.] + [(base + 25*i)/1000 for base in (-330, 60) for i in range(12)]


def point(track, t):
    j = bisect_right(track, t, key=lambda a: a[0])
    if min(abs(t-r[0]) for r in track) > 45:
        return None
    if not j or j == len(track):
        return track[0 if not j else -1][1:4]
    l, r = track[j-1:j+1]
    f = (t-l[0])/(r[0]-l[0])
    return tuple((1-f)*a+f*b for a,b in zip(l[1:4], r[1:4]))


def supported(track, mic, clicks, stations, arrivals):
    n = 0
    hits = [0]*len(SHIFTS)
    for t in clicks:
        loc = point(track, t)
        if loc is None:
            continue
        n += 1
        origin = dist(loc, stations[mic])
        for receiver, times in arrivals.items():
            if receiver == mic:
                continue
            predicted = t+(dist(loc, stations[receiver])-origin)/1495
            for i, dt in enumerate(SHIFTS):
                target = predicted + dt
                j = bisect_left(times, target)
                if any(abs(s-target)<.012 for s in times[max(0,j-1):j+1]):
                    hits[i] += 1
    return ((24*hits[0]-sum(hits[1:]))/(24*n) if n>=20 else -9.), n


def times(name, by_sequence):
    result = defaultdict(list)
    with (DATA/name).open() as f:
        for r in csv.DictReader(f):
            key = (r['microphone'],r['whale']) if by_sequence else r['microphone']
            result[key].append(float(r['s']))
    return {k: sorted(v) for k,v in result.items()}


def label(scores):
    ordered = sorted(scores, key=scores.get, reverse=True)
    if not ordered:
        return None, False
    rival = max(0., scores[ordered[1]]) if len(ordered)>1 else 0.
    k = ordered[0]
    return k, scores[k] >= .75 and scores[k] >= 2*rival


def audit(mic, tracks, panel, judge, stations, arrivals, clicks, minutes, baseline):
    assert all(t and all(a[0] <= b[0] for a,b in zip(t,t[1:])) for t in tracks.values())
    judge.P = {k:np.asarray(t,float) for k,t in tracks.items()}
    out = dict(view='published' if baseline else 'held', mic=mic, tracks=len(tracks),
               sequences=0, compared=0, supported20=0, known=0, qualified=0,
               competing=0, old_panel=0, overlap=0, overlap_competing=0)
    distinct = set()
    competitive = set()
    for r in panel:
        if r['microphone'] != mic:
            continue
        key = mic, r['whale']
        c, s = clicks[key], minutes[key]
        assert len(c)==int(r['clicks']) and len(s)==int(r['minutes'])
        out['sequences'] += 1
        scores, check, placed = {}, {}, {}
        for k,t in tracks.items():
            scores[k], n = supported(t,mic,c,stations,arrivals)
            check[k] = judge.support(k,mic,np.asarray(c))
            assert abs(scores[k]-check[k]) < 1e-10
            placed[k] = sum(point(t,v) is not None for v in s)
            assert placed[k] == judge.far(k,mic,s)[2].sum()
            out['compared'] += 1
            out['supported20'] += int(n>=20)
        winner, known = label(scores)
        assert label(check)==(winner,known)
        qualified = known and len(s)>=4 and float(r['score'])>=4 and placed[winner]>=2
        rival = qualified and sum(v>=2 for v in placed.values())>=2
        old = r['counts']=='1'
        if baseline:
            assert winner==int(r['likest']) and known==bool(int(r['known'])) and old==qualified
            assert round(float(check[winner]),2)==float(r['support'])
        out['known'] += int(known)
        out['qualified'] += int(qualified)
        out['competing'] += int(rival)
        out['old_panel'] += int(old)
        out['overlap'] += int(old and qualified)
        out['overlap_competing'] += int(old and rival)
        if qualified:
            distinct.add(winner)
        if rival:
            competitive.add(winner)
    return dict(**out, mic_ref=len(distinct), mic_ref_competing=len(competitive))


def main(path):
    model = runpy.run_path(str(DATA/'count.py'))
    judge = model['Judge'](DATA, model['TEST'])
    stations = {k:v[2:] for k,v in model['TEST'].items()}
    arrivals = times('arrivals.csv', False)
    assert set(arrivals)==set(stations)
    clicks = times('clicks.csv', True)
    minutes = times('minutes.csv', True)
    panel = model['table'](DATA/'every_whale.csv')
    original = {k:t.tolist() for k,t in judge.P.items()}
    out = []
    for baseline in (True, False):
        if not baseline:
            rebuilt = json.loads(path.read_bytes())
            assert set(rebuilt)==set(stations)
        rows = []
        for m in stations:
            tracks = original if baseline else dict(enumerate(rebuilt[m]))
            rows.append(audit(m,tracks,panel,judge,stations,arrivals,clicks,minutes,baseline))
        total = {k:sum(r[k] for r in rows) for k in rows[0] if k not in ('view','mic','tracks')}
        assert total['sequences']==19
        out.extend(rows+[dict(view=rows[0]['view'],mic='all',tracks='',**total)])
    with (HERE/'id-rangejudge.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
