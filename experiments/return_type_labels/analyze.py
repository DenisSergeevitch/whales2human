import csv, hashlib, random, statistics, sys
from collections import defaultdict
from pathlib import Path

A='guy_coda_type'; B='decision_tree_coda_type'; KEYS=('Tag','Date','REC','Whale'); SEED=20261223; N=9999

def fnum(x):
    try:return float(x)
    except (ValueError,TypeError):return None

def read(path, *, by_bout=False):
    raw=Path(path).read_bytes(); h=hashlib.sha256(raw).hexdigest()
    if h!='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':raise SystemExit('input hash mismatch')
    groups=defaultdict(list); bad=defaultdict(int)
    with open(path,encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            parts=[(r.get(k) or '').strip() for k in KEYS]
            parts[1]=parts[1].replace('מרץ','03').replace('מאי','05')
            if by_bout:parts.append((r.get('Bout') or '').strip())
            key=tuple(parts); t=fnum((r.get('TsTo') or '').strip()); d=fnum((r.get('Duration') or '').strip())
            if not all(key) or t is None or d is None or d<=0:bad['invalid_key_time_duration']+=1;continue
            groups[key].append((t,d,(r.get(A) or '').strip(),(r.get(B) or '').strip(),line))
    runs=[]
    for key,rows in sorted(groups.items()):
        rows.sort(key=lambda x:x[0]); freq=defaultdict(int)
        for r in rows:freq[r[0]]+=1
        rows=[r if freq[r[0]]==1 else None for r in rows]
        bad['duplicate_ts_rows_excluded']+=sum(freq[r[0]]>1 for r in groups[key])
        run=[];prev=None
        for r in rows:
            if r is None or not r[2] or not r[3]:
                if r is None:bad['duplicate_ts_breaks']+=1
                else:bad['missing_label_breaks']+=1
                if run:runs.append((key,run));run=[]
                prev=None;continue
            if prev is not None and r[0]<prev[0]+prev[1]:
                bad['overlap_splits']+=1
                if run:runs.append((key,run));run=[]
            run.append(r);prev=r
        if run:runs.append((key,run))
    return runs,bad,h

def summarize(runs):
    obs=defaultdict(lambda:[0,0]); date=defaultdict(lambda:[0,0]); disagreements=defaultdict(lambda:[0,0])
    for key,run in runs:
        for i in range(len(run)-2):
            tri=run[i:i+3]; st='unanimous' if all(r[2]==r[3] for r in tri) else 'discordant'
            results=[]
            for j in (2,3):
                z=[r[j] for r in tri]; k=(j,st);obs[k][0]+=1;date[(key[1],j,st)][0]+=1
                ret=z[0]==z[2] and z[0]!=z[1]; results.append(ret)
                if ret:obs[k][1]+=1;date[(key[1],j,st)][1]+=1
            disagreements[st][0]+=1
            if results[0]!=results[1]:disagreements[st][1]+=1
    return obs,date,disagreements

def permute(runs,rng):
    glob=defaultdict(lambda:[0,0]); dates=defaultdict(lambda:[0,0])
    for key,run in runs:
        p=[(r[2],r[3]) for r in run]; rng.shuffle(p)
        for i in range(len(p)-2):
            tri=p[i:i+3]; st='unanimous' if all(x==y for x,y in tri) else 'discordant'
            for j in (0,1):
                z=[x[j] for x in tri]; k=(j+2,st);glob[k][0]+=1;dates[(key[1],j+2,st)][0]+=1
                if z[0]==z[2] and z[0]!=z[1]:glob[k][1]+=1;dates[(key[1],j+2,st)][1]+=1
    return glob,dates

def quant(v,p):
    v=sorted(v); x=(len(v)-1)*p; lo=int(x); hi=min(lo+1,len(v)-1); return v[lo]+(v[hi]-v[lo])*(x-lo)

def main(path):
    runs,bad,h=read(path);obs,dates,disagreements=summarize(runs);rng=random.Random(SEED)
    null={k:[] for k in obs};dn=defaultdict(list)
    for _ in range(N):
        g,d=permute(runs,rng)
        for k in null:
            n,q=g[k];null[k].append(q/n if n else 0)
        for k,(n,q) in d.items():dn[k].append(q/n if n else 0)
    print('INPUT_SHA256',h,'RUNS',len(runs),'RECORDINGS',len(set(k[:3] for k,r in runs)),'DATES',len(set(k[1] for k,r in runs)))
    print('RUN_ROWS',sum(len(r) for k,r in runs),'WINDOWS',sum(max(0,len(r)-2) for k,r in runs),'EXCLUSIONS',dict(bad))
    for (j,s),(n,q) in sorted(obs.items()):
        v=null[(j,s)];rate=q/n if n else 0;p=(1+sum(x>=rate for x in v))/(N+1) if n else 1
        print('POOL','A' if j==2 else 'B',s,n,q,f'{rate:.8f}',f'{statistics.fmean(v):.8f}',f'{quant(v,.025):.8f}',f'{quant(v,.975):.8f}',f'{p:.5f}')
    for (date,j,s),(n,q) in sorted(dates.items()):
        v=dn[(date,j,s)]; e=n*statistics.fmean(v) if v else 0
        print('DATE',ascii(date),'A' if j==2 else 'B',s,n,q,f'{q/n:.8f}',f'{e:.6f}',f'{q-e:.6f}')
    for j,s in sorted(obs):
        rates=[(q/n,statistics.fmean(dn[(d,j,s)])) for (d,jj,ss),(n,q) in dates.items()
               if jj==j and ss==s and n and dn[(d,j,s)]]
        print('EQUAL_DATE','A' if j==2 else 'B',s,'dates',len(rates),
              'observed',f'{statistics.fmean(a for a,b in rates):.8f}',
              'null',f'{statistics.fmean(b for a,b in rates):.8f}',
              'excess',f'{statistics.fmean(a-b for a,b in rates):.8f}')
    for s,(n,q) in sorted(disagreements.items()): print('ABA_OUTCOME_DISAGREEMENT',s,n,q,f'{q/n:.8f}')
    for j in (2,3):
        ds=[(d,n,q,n*statistics.fmean(dn[(d,j,'unanimous')]) if dn[(d,j,'unanimous')] else 0) for (d,jj,s),(n,q) in dates.items() if jj==j and s=='unanimous']
        elig=[x for x in ds if x[1]>=5];pos=sum(x[2]>x[3] for x in elig);exc=sum(x[2]-x[3] for x in ds)
        lodo=[]
        for drop in ds:
            keep=[x for x in ds if x[0]!=drop[0]]; den=sum(x[1] for x in keep); lodo.append(sum(x[2]-x[3] for x in keep)/den if den else 0)
        pex=[max(0,x[2]-x[3]) for x in ds];share=max(pex,default=0)/sum(pex) if sum(pex) else 0
        print('DECISION','A' if j==2 else 'B','dates_ge5',len(elig),'positive',pos,'excess_count',f'{exc:.6f}','max_positive_share',f'{share:.6f}','LODO_rate_excess_minmax',f'{min(lodo,default=0):.8f}',f'{max(lodo,default=0):.8f}')
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: python -I experiments/return_type_labels/analyze.py S19A_CSV')
    main(sys.argv[1])
