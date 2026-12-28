"""Standard-library reimplementation. No import or execution of count.py."""
import ast
from bisect import bisect_right
from collections import defaultdict
import csv
from hashlib import sha256
from math import dist
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
PINS = {
    'every_whale.csv':'5e6f7455a5dd12596c9879ce361682bd19b033b58c6935df7a491f2b33739dc6',
    'minutes.csv':'c7550d9313eb377a3089932bba13cda1164304cc1e3c157ab22abfd98934db6f',
    'places.csv':'52219381716d4f9fe43971fa382b254b993897e1f3c34cd3bb52e05ee9f3c79d',
    'count.py':'8145b7c3544ba9c51a43982c55d0dde5a71d751a528e08c7da16d78f7555be85'}
METHODS = ('both','surface','nearest_both','nearest_surface','support')


def read(name):
    data = (HERE/'measured-whales'/name).read_bytes()
    if sha256(data).hexdigest()!=PINS[name]:
        raise ValueError(name)
    return data.decode()


def distance(track, t, receiver):
    j = bisect_right(track,t,key=lambda p:p[0])
    if min(abs(t-p[0]) for p in track)>45:
        return None
    if j==0 or j==len(track):
        return dist(track[0 if j==0 else -1][1:], receiver)
    a,b = track[j-1:j+1]
    weight = (t-a[0])/(b[0]-a[0])
    point = [v+weight*(w-v) for v,w in zip(a[1:],b[1:])]
    return dist(point,receiver)


def candidates(lines,tracks,receiver):
    u = receiver[2]
    result = {}
    for k,track in tracks.items():
        errors = []
        for line in lines:
            r = distance(track,float(line['s']),receiver)
            if r is None:
                continue
            t = 1.5*float(line['echo'])
            s = max(.02,min(1,float(line['copy'])/6))
            both = (4*u*u-t*t)/(2*t+4*u*s)
            surface = max((4*u*700-t*t)/(2*t),u-700)
            errors.append((abs(both/r-1),abs(surface/r-1)))
        if len(errors)>=2:
            result[k] = (*map(median,zip(*errors)), -len(errors))
    return result


def passing(scores,method):
    index = METHODS.index(method)
    if index<2:
        return sorted(k for k,v in scores.items() if v[index]<=.20)
    j = index-2
    best = min((v[j] for v in scores.values()),default=None)
    return sorted(k for k,v in scores.items() if v[j]==best)


def rebuild():
    tree = ast.parse(read('count.py'))
    test, = [node.value for node in tree.body if isinstance(node,ast.Assign)
             and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='TEST']
    stations = {kw.arg:ast.literal_eval(kw.value)[2:] for kw in test.keywords}
    tracks,minutes = defaultdict(list),defaultdict(list)
    for r in csv.DictReader(read('places.csv').splitlines()):
        tracks[r['whale']].append(tuple(float(r[k]) for k in ('s','x','y','depth')))
    assert len(tracks)==7 and all(v==sorted(v) for v in tracks.values())
    for r in csv.DictReader(read('minutes.csv').splitlines()):
        minutes[r['microphone'],r['whale']].append(r)
    panel = list(csv.DictReader(read('every_whale.csv').splitlines()))
    assert len(panel)==len(minutes)==19
    digest = sha256()
    frozen = []
    for r in panel:
        m,w = r['microphone'],r['whale']
        lines = minutes[m,w]
        assert len(lines)==int(r['minutes'])
        eligible = float(r['score'])>=4 and len(lines)>=4
        scores = candidates(lines,tracks,stations[m]) if eligible else {}
        ids = [''.join(passing(scores,method)) for method in METHODS[:2]]
        digest.update((','.join([m,w,*ids])+'\n').encode())
        frozen.append((m,eligible,scores))
    print(digest.hexdigest())
    return [(m,r['likest'] if r['counts']=='1' else None,ok,scores)
            for (m,ok,scores),r in zip(frozen,panel)]


def summary(rows,scope,method,omit=()):
    pool = [(m,k,ok,{i:v for i,v in scores.items() if i not in omit})
            for m,k,ok,scores in rows if k not in omit]
    refs = [(m,k,s) for m,k,ok,s in pool if k is not None]
    assert all(k in s for _,k,s in refs)
    chosen = [passing(s,method) for _,_,s in refs]
    absent = [passing({i:v for i,v in s.items() if i!=k},method) for _,k,s in refs]
    return dict(scope=scope,method=method,lists=len(pool),signal=sum(ok for _,_,ok,_ in pool),
                unverified_issued=sum(k is None and len(passing(s,method))==1 for _,k,_,s in pool),
                qualified=len(refs),units=len({(m,k) for m,k,_ in refs}),
                rivals=sum(len(s)>1 for _,_,s in refs),
                issued_with_rivals=sum(len(v)==1 and len(s)>1 for v,(_,_,s) in zip(chosen,refs)),
                correct=sum(v==[k] for v,(_,k,_) in zip(chosen,refs)),
                wrong=sum(len(v)==1 and v!=[k] for v,(_,k,_) in zip(chosen,refs)),
                none=sum(not v for v in chosen),multiple=sum(len(v)>1 for v in chosen),
                absent_issued=sum(len(v)==1 for v in absent))


def results(rows):
    for method in METHODS:
        yield summary(rows,'all',method)
        yield summary(rows,'omit_doubles',method,('2','4'))
        for axis,label in [(0,'mic'),(1,'reference')]:
            for value in sorted({r[axis] for r in rows if r[axis] is not None}):
                yield summary([r for r in rows if r[axis]!=value],'omit_'+label+'_'+value,method)


if __name__ == '__main__':
    data = list(results(rebuild()))
    with (HERE/'id-rangeind.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        out.writeheader()
        out.writerows(data)
