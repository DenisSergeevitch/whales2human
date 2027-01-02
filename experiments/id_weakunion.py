"""Fixed and data-dependent review volumes on two BLE panels."""
from pathlib import Path
import csv
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
BUDGET = ('union','half','threequarters')
METHOD = ('joint','winner','spectral','gap')


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(path)
    return path


def features():
    path = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
    out = {}
    for w in map(json.loads,path.read_text().splitlines()):
        pool = {round(16000*t) for _,times in w['receiver'] for t in times}
        for idx,(t,_,pick,_,dist) in enumerate(w['queries']):
            sample = round(16000*t)
            valid = [(s[0],dist[i],s[4]) for i,s in enumerate(w['seeds'])
                     if min(abs(u-sample-16*s[2]) for u in pool)<=160]
            if len(valid)==1:
                k,d,radius = valid[0]
                if radius<=0:
                    raise ValueError('zero radius')
                out[w['first'],320000*w['block']+sample,idx] = (int(k==pick),d/radius)
    return out


def rank(calls):
    union = [r for r in calls if r['votes']]
    size = (len(union),len(calls)//2,3*len(calls)//4)
    for budget,n in zip(BUDGET,size):
        for method in METHOD:
            def priority(r):
                winner = -float(r['winner'])
                order = {'joint':(-r['votes'],winner), 'winner':(winner,),
                         'spectral':(-r['agree'],r['ratio']), 'gap':(-float(r['timing']),)}
                return (*order[method],int(r['sample']),int(r['index']))
            for i,r in enumerate(sorted(calls,key=priority)):
                r[budget+'_'+method]=int(i<n)
                if method=='joint' and budget=='union' and (i<n)!=bool(r['votes']):
                    raise ValueError('union mismatch')


def report(label, rows):
    calls = [r for r in rows if int(r['called'])]
    raw = sum(int(r['hit']) for r in calls)
    for budget in BUDGET:
        joint = budget+'_joint'
        for method in METHOD:
            chosen = budget+'_'+method
            kept = [r for r in calls if r[chosen]]
            hits = sum(int(r['hit']) for r in kept)
            out = sum(int(r['outside']) for r in kept)
            gains = sum(int(r['hit']) for r in calls if r[joint] and not r[chosen])
            lost = sum(int(r['hit']) for r in calls if not r[joint] and r[chosen])
            print(label,budget,method,len(kept),hits,len(kept)-hits-out,out,raw-hits,gains,lost)


src = checked(Path(sys.argv[1]),'c0a56afcf3d4fdcfbf6ef7f0d8fadeedb5844226dde969531ac266c9ad064d16')
with src.open() as f:
    rows = list(csv.DictReader(f))
lookup = features()
for r in rows:
    if int(r['called']):
        r['agree'],r['ratio'] = lookup.pop((r['file'],int(r['sample']),int(r['index'])))
        if int(r['spectral']) != int(r['agree'] and r['ratio']<=1):
            raise ValueError('veto mismatch')
        r['votes'] = int(r['spectral'])+int(r['wave'])
if lookup:
    raise ValueError('extra calls')
for file in sorted({r['file'] for r in rows}):
    rank([r for r in rows if r['file']==file and int(r['called'])])
with (HERE/'id-weakunion-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=max(rows,key=len), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

print('sample budget method kept hits wrong outsider lost_from_timing joint_gains joint_losses')
for panel in ('transfer','interior'):
    data = [r for r in rows if r['panel']==panel]
    report(panel,data)
    days = {r['day'] for r in data}
    if panel=='interior':
        days.add('20191106')
    for day in sorted(days):
        report(day,[r for r in data if r['day']==day])
        report('-'+day,[r for r in data if r['day']!=day])
    for file in sorted({r['file'] for r in data}):
        report(file,[r for r in data if r['file']==file])
