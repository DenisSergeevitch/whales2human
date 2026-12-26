"""Hours of April to June, when song is nearly absent: how many finds, forwards and backwards. usage: spring.py [folder of scan.py's output for data/spring.csv]"""
import json,glob,sys
D=[json.load(open(f)) for f in sorted(glob.glob((sys.argv[1] if len(sys.argv)>1 else 'data/finds_spring')+'/*.json'))];D=[j for j in D if j['zeros']<=.1*j['n']]
F=[(j['file'],r[1]-j['pad'],r[2]) for j in D for r in j['fwd'] if j['pad']<=r[1]<j['pad']+3600];B=[r[2] for j in D for r in j['rev'] if j['seconds']-j['pad']-3600<=r[1]<j['seconds']-j['pad']]
for c in(9,12):
    q=[f for f in F if f[2]>=c];h={}
    for f in q:h[f[0]]=h.get(f[0],0)+1
    print(f'cutoff {c}: {len(q)} finds in {len(D)} hours, {sum(b>=c for b in B)} backwards; by hour',h)
for f in F:
    if f[2]>=12:print('  strict find',f[0],'%.1f s into the hour, score %.1f'%(f[1],f[2]))
