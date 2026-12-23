# Independent calculation. Uses positional CSV reads and a separate window enumerator.
import csv, hashlib, random, sys
from collections import defaultdict
from pathlib import Path

SEED=20261223
REPS=9999
EXPECTED='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'

def val(row,i): return row[i].strip() if i<len(row) else ''
def num(x):
    try: return float(x)
    except ValueError: return None

def main(path):
    raw=Path(path).read_bytes()
    h=hashlib.sha256(raw).hexdigest()
    if h!=EXPECTED: raise SystemExit('input hash mismatch')
    with open(path,encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f); hdr=next(reader); ix={name:i for i,name in enumerate(hdr)}
        needed=['Tag','Date','REC','Whale','TsTo','Duration','guy_coda_type','decision_tree_coda_type']
        if any(n not in ix for n in needed): raise SystemExit('required column absent')
        recs=[]
        for line,row in enumerate(reader,2):
            parts=[val(row,ix[k]) for k in needed[:4]]
            parts[1]=parts[1].replace('מרץ','03').replace('מאי','05')
            key=tuple(parts)
            t,d=num(val(row,ix['TsTo'])),num(val(row,ix['Duration']))
            if not all(key) or t is None or d is None or d<=0: continue
            recs.append((key,t,d,val(row,ix['guy_coda_type']),val(row,ix['decision_tree_coda_type']),line))
    by=defaultdict(list)
    for r in recs: by[r[0]].append(r[1:])
    streams=[]
    for key in sorted(by):
        rows=sorted(by[key],key=lambda z:z[0]); freq=defaultdict(int)
        for z in rows: freq[z[0]]+=1
        rows=[z if freq[z[0]]==1 else None for z in rows]
        runs=[]; current=[]
        for z in rows:
            if z is None:
                if current:runs.append(current);current=[]
                continue
            if not z[2] or not z[3]:
                if current:runs.append(current);current=[]
                continue
            if current and z[0] < current[-1][0]+current[-1][1]:
                runs.append(current);current=[]
            current.append(z)
        if current:runs.append(current)
        streams.extend((key,r) for r in runs)
    obs=defaultdict(lambda:[0,0]); bydate=defaultdict(lambda:[0,0]); disagreements=defaultdict(lambda:[0,0])
    for key,run in streams:
        for i in range(2,len(run)):
            tri=run[i-2:i+1]
            stratum=0 if all(q[2]==q[3] for q in tri) else 1
            results=[]
            for lab in range(2):
                labels=[q[2+lab] for q in tri]
                k=(lab,stratum);obs[k][0]+=1;bydate[(key[1],lab,stratum)][0]+=1
                ret=labels[0]==labels[2] and labels[0]!=labels[1];results.append(ret)
                if ret:obs[k][1]+=1;bydate[(key[1],lab,stratum)][1]+=1
            disagreements[stratum][0]+=1
            if results[0]!=results[1]:disagreements[stratum][1]+=1
    print('INPUT_SHA256',h,'RUNS',len(streams),'WINDOWS',sum(max(0,len(r)-2) for _,r in streams))
    print('OBSERVED labeler stratum windows returns rate')
    for (lab,stratum),(n,k) in sorted(obs.items()):
        print('AB'[lab],('unanimous','discordant')[stratum],n,k,f'{k/n:.8f}')
    for (date,lab,stratum),(n,k) in sorted(bydate.items()):
        print('DATE',ascii(date),'AB'[lab],('unanimous','discordant')[stratum],n,k,f'{k/n:.8f}')
    for stratum,(n,k) in sorted(disagreements.items()):
        print('ABA_OUTCOME_DISAGREEMENT',('unanimous','discordant')[stratum],n,k,f'{k/n:.8f}')
    # Independent null implementation: explicit Fisher-Yates over each paired-label run.
    rng=random.Random(SEED); dist={key:[] for key in obs}
    for _ in range(REPS):
        tmp=defaultdict(lambda:[0,0])
        for _,run in streams:
            pairs=[(z[2],z[3]) for z in run]
            for a in range(len(pairs)-1,0,-1):
                b=rng.randrange(a+1);pairs[a],pairs[b]=pairs[b],pairs[a]
            for i in range(2,len(pairs)):
                tri=pairs[i-2:i+1]; st=0 if all(q[0]==q[1] for q in tri) else 1
                for lab in range(2):
                    q=[x[lab] for x in tri]; tmp[(lab,st)][0]+=1
                    if q[0]==q[2] and q[0]!=q[1]:tmp[(lab,st)][1]+=1
        for key,(n,k) in tmp.items(): dist[key].append(k/n if n else 0)
    print('NULL labeler stratum mean p025 p975 p_upper')
    for key,(n,k) in sorted(obs.items()):
        vals=sorted(dist[key]); rate=k/n if n else 0
        def q(p):
            x=(len(vals)-1)*p;lo=int(x);hi=min(lo+1,len(vals)-1);return vals[lo]+(vals[hi]-vals[lo])*(x-lo)
        print('AB'[key[0]],('unanimous','discordant')[key[1]],f'{sum(vals)/len(vals):.8f}',f'{q(.025):.8f}',f'{q(.975):.8f}',f'{(1+sum(x>=rate for x in vals))/(REPS+1):.5f}')

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: python -I experiments/return_type_labels/check.py S19A_CSV')
    main(sys.argv[1])
