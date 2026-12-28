"""Click times of every train in the recordings on disk (tables, tracker and train rule of ticks.py), into third/trains.npz and trains.json"""
import sys, json, pathlib, numpy as np
S=pathlib.Path(__import__('os').environ['TICKS']); T=S/'third'
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import ticks
name=sys.argv[1]
have={p.name[len(name)+1:-5] for p in (S/'sound').glob(name+'.*.flac')}
sets={}
for f in ('virginia','listed','fresh'):
    for r in ticks.read(S/f'out/{f}-measured.csv'):
        if r['recorder']==name: sets.setdefault((r['recording'],int(r['first']),int(r['last']),r['bearing']),[]).append((f,r['role'],r['mate'],r['twin'],r['third'],r['twin_ms']))
rows,arr=[],{}
for rec,end,c in ticks.tables(S/'clicks',name):
    if rec not in have: continue
    for v,t in ticks.trains(end,c):
        i=len(rows); key=(rec,v['first'],v['last'],v['bearing']); rows.append(dict(v,recorder=name,recording=rec,seconds=end,sets=sets.pop(key,[]))); arr[f't{i}']=t
        # height and bearing of each click, for the direction work
        j=np.searchsorted(c['second'],t); arr[f'h{i}']=c['height'][j]; arr[f'b{i}']=c['bearing'][j]
json.dump(rows,open(T/f'trains-{name}.json','w')); np.savez(T/f'trains-{name}.npz',**arr)
print(name,len(have),'recordings',len(rows),'trains, slow',sum(1.5<=r['interval']<3 for r in rows),'not matched',len(sets))
