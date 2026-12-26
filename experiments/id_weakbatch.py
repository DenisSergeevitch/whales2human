"""Audit masked lag geometry independently of visible vetoes."""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
sys.path.insert(0,str(src.resolve()))
from id_weakmask import waves, read, blocks, fs, band, key


def maximum(x,y,p):
    z = band(y,p)[608:1088]
    w = np.lib.stride_tricks.sliding_window_view(z,160)
    w = w-w.mean(axis=1,keepdims=True)
    s = np.abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    return float(max(s)),int(np.argmax(s))-160


def verify(panel):
    files = read(panel)
    current = None
    for b in blocks:
        if b['sample']!=panel:
            continue
        name = b['first']
        if name!=current:
            a,y = waves(panel, files[name])
            current = name
        pool = np.unique([round(t*fs) for _,v in b['receiver'] for t in v])
        seeds = {v[0]:v[2]*16 for v in b['seeds']}
        times = [round(v[0]*fs) for v in b['queries']]
        for idx,(t,k,*_) in enumerate(b['queries']):
            q = times[idx]
            sample = q+20*b['block']*fs
            x = band(a,sample)[768:928]
            x = x-x.mean()
            for mask in ([False,True] if k in seeds else [False]):
                avail = {j:d for j,d in seeds.items() if not mask or j!=k}
                choices = [j for j,d in avail.items() if np.any(abs(pool-q-d)<=160)]
                if len(choices)!=1:
                    continue
                call = choices[0]
                d = avail[call]
                center = q+d
                p = sample+d+b['offset']*fs
                nearby = pool[abs(pool-center)<=160]
                res = int(nearby[np.argmin(abs(nearby-center))])-center
                score,shift = maximum(x,y,p)
                rivals = [(i,j) for i,u in enumerate(times) for j,dj in avail.items()
                          if (i,j)!=(idx,call) and abs(u+dj-center)<=320]
                r = dict(panel=panel,day=name.split('.')[1][:8],file=name,block=b['block'],
                         sample=sample,kind='mask' if mask else 'known' if k in seeds else 'outside',
                         target=k,call=call,hit=int(k==call),winner=score,lag=d,shift=shift,
                         residual=res,marks=len(nearby),overlap=int(bool(rivals)),
                         same_query=int(any(i==idx for i,j in rivals)),outer=int(abs(shift)>80))
                if mask:
                    delta = seeds[k]-d
                    other,other_shift = maximum(x,y,p+delta)
                    r.update(hidden=seeds[k],delta=delta,gate=int(abs(delta)<=320),
                             shared=int(np.any(abs(nearby-center-delta)<=160)),
                             nearest_hidden=res-delta,shift_hidden=shift-delta,
                             inside=int(abs(shift-delta)<=160),removed_score=other,
                             removed_shift=other_shift,same_max=int(shift==delta+other_shift))
                yield r


rows = []
for panel,file in [('transfer','weakrecover'),('interior','weakmask')]:
    with (src/f'id-{file}-calls.csv').open() as f:
        ref = {key(v):v for v in csv.DictReader(f)}
    cuts = {}
    for name in sorted({v['file'] for v in ref.values()}):
        cuts[name] = min((float(v['winner']),-int(v['sample'])) for v in ref.values()
                         if v['file']==name and v['keep_winner']=='1')
    if panel=='interior':
        with (src/'id-weakfuture-calls.csv').open() as f:
            prev = {(key(v),v['kind']):v for v in csv.DictReader(f)}
    sub = list(verify(panel))
    for r in sub:
        cut,order = cuts[r['file']]
        # Treat floating point replay noise as equality at the recorded cutoff.
        r['quota'] = int((-r['sample']>=order) if abs(r['winner']-cut)<1e-12 else r['winner']>cut)
        if r['kind']!='mask':
            v = ref[key(r)]
            assert int(v['call'])==r['call'] and int(v['keep_winner'])==r['quota']
            assert abs(float(v['winner'])-r['winner'])<1e-8
        if panel=='interior':
            v = prev[key(r),r['kind']]
            assert int(v['quota_winner'])==r['quota'] and abs(float(v['winner'])-r['winner'])<1e-8
            r['prior'] = int(v['prior_winner'])
    assert tuple(sum((v['kind']=='mask')==m for v in sub) for m in (False,True))==(
        (244,33) if panel=='transfer' else (78,6))
    rows.extend(sub)
with (here/'id-weakbatch-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print('panel day selection veto kept_hit lost_hit wrong_known outside mask multiple_marks')
for panel in ('transfer','interior'):
    sub = [v for v in rows if v['panel']==panel]
    for day in ['all'] + sorted({v['day'] for v in sub}):
        for mode in ['initial','quota']+(['prior'] if panel=='interior' else []):
            z = [v for v in sub if day in ('all',v['day']) and v.get(mode,1)]
            for veto in ('none','overlap','outer'):
                ok = [v for v in z if not v.get(veto)]
                h = sum(v['hit'] for v in ok)
                print(panel,day,mode,veto,h,sum(v['hit'] for v in z)-h,
                      *(sum(v['kind']==k for v in ok)-(h if k=='known' else 0)
                        for k in ('known','outside','mask')),sum(v['marks']>1 for v in ok))
    for keep in (0,1):
        m = [v for v in sub if v['kind']=='mask' and v['quota']==keep]
        print(panel,'mask quota',keep,'n',len(m),*(f"{k}={sum(v[k] for v in m)}"
              for k in ('gate','shared','inside','same_max','overlap','outer')))
