"""Known-track three-peer forecasts; no raw source rows published."""
import csv, datetime as dt, gzip, hashlib, itertools, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

def n(s):
    try:
        x=float(s)
        return x if math.isfinite(x) else math.nan
    except (ValueError,TypeError):return math.nan
def circ(a,b):return abs((a-b+180)%360-180)
def idx(rows,keys):
    out={}
    for r in rows:
        k=tuple(r[z] for z in keys)
        assert k not in out,k
        out[k]=r
    return out
def read(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def load(cache,manifest):
    m=json.loads(Path(manifest).read_text());cache=Path(cache)
    for r in m['files']:
        p=cache/r['path'].split('whale-minutes/')[1];b=p.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['sha'],p.name
    dr={r['recorder']:r for r in read(cache/'recorders.csv')}
    days=idx(read(cache/'days.csv'),['recorder','day'])
    sites=sorted({r['place'] for r in dr.values()})
    return cache,dr,days,sites,sorted(p.name[:-7] for p in (cache/'minutes').glob('*.csv.gz'))
def week(day):return (dt.date.fromisoformat(day)-dt.date(1970,1,1)).days//7
def network(rec):return 'AEON' if rec in {'2022','2023','2024','AE22023-705','WIL2020-371'} else 'ADEON'
def minute_good(r):
    return r is not None and n(r['clicks'])>=30 and .35<=n(r['interval'])<=2 and all(math.isfinite(n(r[k])) for k in ('bearing','height','loud'))
def features(curr,prev,peer1,peer2,p1,p2,company,record,tm,meta,sites):
    b=math.log(n(curr['interval']));d=b-math.log(n(prev['interval']))
    a,c=(math.log(n(r['interval'])) for r in (peer1,peer2));da=a-math.log(n(p1['interval']));dc=c-math.log(n(p2['interval']))
    t=dt.datetime.strptime(record,'%Y%m%dT%H%M%SZ')+dt.timedelta(seconds=tm)
    hour=t.hour+t.minute/60+t.second/3600
    bx=[b,d,abs(d),math.log1p(n(curr['clicks'])),math.log1p(n(curr['clicks']))-math.log1p(n(prev['clicks'])),circ(n(curr['bearing']),n(prev['bearing'])),n(curr['height']),n(curr['loud']),math.sin(2*math.pi*hour/24),math.cos(2*math.pi*hour/24)]
    bx += [int(meta['place']==site) for site in sites]+[int(meta['samples_per_s']=='16000')]
    mean=(a+c)/2;trend=(da+dc)/2
    cx=[company,mean-b,trend,abs(trend),da,abs(da),abs(a-c),(math.log1p(n(peer1['clicks']))+math.log1p(n(peer2['clicks'])))/2,(n(peer1['loud'])+n(peer2['loud']))/2,(circ(n(peer1['bearing']),n(curr['bearing']))+circ(n(peer2['bearing']),n(curr['bearing'])))/2]
    return bx,bx+cx,cues(b,a,c,da,dc),b
def cues(b,a,c,da,dc):
    return [math.copysign(min(abs(da),abs(dc)),da) if da*dc>0 else 0., ((a+c)/2-b)*math.exp(-abs(a-c)/.10),abs(da-dc)]
def select(cache,manifest,deep=False):
    cache,dr,days,sites,recs=load(cache,manifest); counts=Counter(); per=defaultdict(Counter); allissues=[]
    for rec in recs:
        meta=dr[rec]; site=meta['place']; net=network(rec); stats=per[rec]
        ws=idx(read(cache/'whales'/f'{rec}.csv.gz'),['recording','whale'])
        rs=idx(read(cache/'recordings'/f'{rec}.csv.gz'),['recording'])
        ms=idx(read(cache/'minutes'/f'{rec}.csv.gz'),['recording','whale','minute'])
        files=defaultdict(lambda:defaultdict(dict))
        def inc(k,v=1):counts[k]+=v;stats[k]+=v
        inc('recording_rows',len(rs));inc('track_rows',len(ws));inc('minute_rows',len(ms))
        for (f,w,m),r in ms.items():
            assert (f,w) in ws and (f,) in rs
            files[f][int(w)][int(m)]=r
        for f,tracks in sorted(files.items()):
            inc('listed_recordings')
            day0=f[:8]; day=dt.datetime.strptime(day0,'%Y%m%d').date().isoformat()
            kind=days.get((rec,day0),{}).get('kind','')
            rr=rs[(f,)];secs=n(rr['seconds'])
            if f[9:13]>='2340':inc('late_recording_excluded');continue
            if kind=='other':inc('other_recording_excluded');continue
            if not n(rr['fit'])>=70:inc('fit_recording_excluded');continue
            inc('eligible_recordings')
            first={w:n(ws[(f,str(w))]['first']) for w in tracks}
            qgood={w:n(ws[(f,str(w))]['steady'])>=60 and .5<=n(ws[(f,str(w))]['uneven'])<10 for w in tracks}
            last_issue={}
            for m in sorted(set(k for rows in tracks.values() for k in rows)):
                T=60*(m+1)
                if m<1 or T>secs:continue
                eligible={w for w,rows in tracks.items() if qgood[w] and minute_good(rows.get(m-1)) and minute_good(rows.get(m)) and 60*(m-1)>=first[w]-30 and first[w]+150<=T}
                for B in sorted(eligible):
                    inc('eligible_B_history')
                    if B in last_issue and m-last_issue[B]<3:
                        inc('history_cooldown');continue
                    peer=sorted(eligible-{B})
                    if len(peer)<2:
                        inc('fewer_than_two_peers');continue
                    def distance(w,z,t):return circ(n(tracks[w][t]['bearing']),n(tracks[z][t]['bearing']))
                    triples=[]
                    for u,v in itertools.combinations(peer,2):
                        if all(distance(w,z,j)>=15 for w,z in ((B,u),(B,v),(u,v)) for j in (m-1,m)):
                            triples.append((distance(B,u,m)+distance(B,v,m),u,v))
                    if not triples:inc('separation_fail');continue
                    _,a,c=min(triples)
                    A,C=sorted((a,c),key=lambda w:(distance(B,w,m),w))
                    last_issue[B]=m;inc('issued')
                    bx,cx,q,b=features(tracks[B][m],tracks[B][m-1],tracks[A][m],tracks[C][m],tracks[A][m-1],tracks[C][m-1],len(peer),f,T,meta,sites)
                    case=dict(rec=rec,site=site,net=net,date=day,week=week(day),file=f,m=m,B=B,A=A,C=C,b=b,bx=bx,cx=cx,q=q,kind=kind)
                    def target(k):
                        if 60*(m+k+1)>secs:return None,'coverage'
                        r=tracks[B].get(m+k)
                        if r is None:return None,'missing'
                        if not minute_good(r):return None,'quality'
                        return math.log(n(r['interval']))-b,'scored'
                    case['y'],s=target(1);inc('next_'+s)
                    case['y2'],s2=target(2);inc('delayed_'+s2)
                    case['late']=None
                    if 60*(m+3)<=secs and all(minute_good(tracks[w].get(j)) for w in (A,C) for j in (m+1,m+2)):
                        a,c=(math.log(n(tracks[w][m+2]['interval'])) for w in (A,C))
                        da=a-math.log(n(tracks[A][m+1]['interval']));dc=c-math.log(n(tracks[C][m+1]['interval']))
                        case['late']=cues(b,a,c,da,dc);inc('late_feature')
                    allissues.append(case)
    return allissues,dict(counts),{k:dict(v) for k,v in sorted(per.items())}
def matrices(cases,arm,target='y',cue='q'):
    bx=np.array([r['bx'] for r in cases]);cx=np.array([r['cx'] for r in cases]);q=np.array([r[cue][arm] for r in cases]);b=np.array([r['b'] for r in cases])
    y=np.array([r[target] for r in cases]); y=abs(y) if arm==2 else y
    lo=np.log(.35)-b;hi=np.log(2)-b
    if arm==2:hi=np.maximum(abs(lo),abs(hi));lo=np.zeros(len(b))
    return bx,cx,q,y,lo,hi
def model(X,y,tr,te):
    mu=X[tr].mean(0);sd=X[tr].std(0);sd[sd==0]=1
    Z=(X[tr]-mu)/sd;center=y[tr].mean()
    coef=np.linalg.solve(Z.T@Z+10*np.eye(X.shape[1]),Z.T@(y[tr]-center))
    return center+(X[te]-mu)/sd@coef,float(coef[-1])
def predict(cases,arm,target='y',cue='q',override=None,transfer=False,context_only=False):
    bx,cx,q,y,lo,hi=matrices(cases,arm,target,cue)
    if override is not None:q=override
    fold=np.array([r['net'] if transfer else r['week']%5 for r in cases]);fset=sorted(set(fold))
    if len(fset)<2:return None
    pred={k:np.full(len(y),np.nan) for k in ('simple','own','context','cue')};slopes={}
    for f in fset:
        te=fold==f;tr=~te
        if not context_only:
            pred['simple'][te]=y[tr].mean() if arm==2 else 0.
            pred['own'][te],_=model(bx,y,tr,te)
            pred['context'][te],_=model(cx,y,tr,te)
        pred['cue'][te],slopes[str(f)]=model(np.column_stack((cx,q)),y,tr,te)
    for k in pred:pred[k]=np.clip(pred[k],lo,hi)
    return y,pred,slopes
def means(cases,loss,group='date'):
    gs=defaultdict(list)
    for i,r in enumerate(cases):gs[r[group]].append(i)
    return {str(k):{p:float(np.mean(v[ix])) for p,v in loss.items()}|{'n':len(ix)} for k,ix in sorted(gs.items())}
def equal(d):return {k:float(np.mean([x[k] for x in d.values()])) for k in ('simple','own','context','cue')}
def gain(x):return (x['context']-x['cue'])/x['context'] if x['context']>0 else 0.
def summary(cases,arm,target='y',cue='q',transfer=False,full=False):
    if len(cases)<2:return None
    fit=predict(cases,arm,target,cue,transfer=transfer)
    if fit is None:return None
    y,pred,slopes=fit;loss={k:(v-y)**2 for k,v in pred.items()};daily=means(cases,loss);eq=equal(daily)
    networks={};sites={}
    for field,out in [('net',networks),('site',sites)]:
        for v in sorted({r[field] for r in cases}):
            ix=[i for i,r in enumerate(cases) if r[field]==v];z=[cases[i] for i in ix];vals=equal(means(z,{k:u[ix] for k,u in loss.items()}));out[v]={'n':len(ix),'dates':len({r['date'] for r in z}),'equal':vals,'gain':gain(vals)}
    o=dict(n=len(cases),days=len(daily),weeks=len({r['week'] for r in cases}),equal=eq,gain=gain(eq),pooled={k:float(np.mean(x)) for k,x in loss.items()},slopes=slopes,networks=networks,sites=sites)
    if full:
        byweek=defaultdict(list)
        for day,r in daily.items():byweek[week(day)].append(r)
        W=np.array([[len(rows),sum(x['context'] for x in rows),sum(x['cue'] for x in rows)] for _,rows in sorted(byweek.items())]);rng=np.random.default_rng(4127)
        sample=W[rng.integers(0,len(W),(3999,len(W)))].sum(1)
        g=(sample[:,1]-sample[:,2])/np.maximum(sample[:,1],1e-30)
        o['bootstrap_98_33']=[float(x) for x in np.quantile(g,[.05/6,1-.05/6])]
        largest=sorted(daily,key=lambda d:(-daily[d]['n'],d))[0]
        o['largest_date']=largest;o['omit_largest_gain']=gain(equal({k:v for k,v in daily.items() if k!=largest})) if len(daily)>1 else None
        o['daily']=daily
        o['worst']=[{'rec':cases[i]['rec'],'file':cases[i]['file'],'m':cases[i]['m'],'B':cases[i]['B'],'A':cases[i]['A'],'C':cases[i]['C'],'excess_loss':float(loss['cue'][i]-loss['context'][i])} for i in np.argsort(loss['cue']-loss['context'])[-5:][::-1]]
        o['predictions']=[dict(locator=[r['rec'],r['file'],r['m'],r['B'],r['A'],r['C']],target=float(y[i]),**{k:float(v[i]) for k,v in pred.items()}) for i,r in enumerate(cases)]
    return o
def rotations(cases,arm,actual):
    strata=defaultdict(list)
    for i,r in enumerate(cases):strata[(r['rec'],r['date'])].append(i)
    for v in strata.values():v.sort(key=lambda i:(cases[i]['file'],cases[i]['m'],cases[i]['B']))
    rng=random.Random(4128);q=np.array([r['q'][arm] for r in cases])
    y,pred,_=predict(cases,arm);base=(pred['context']-y)**2;daily=means(cases,{'context':base});base_eq=np.mean([v['context'] for v in daily.values()])
    count=0
    for _ in range(199):
        perm=q.copy()
        for k,ix in sorted(strata.items()):
            if len(ix)>1:
                s=rng.randrange(1,len(ix));perm[ix]=q[ix[s:]+ix[:s]]
        _,p,_=predict(cases,arm,override=perm,context_only=True)
        mse=np.mean([v['cue'] for v in means(cases,{'cue':(p['cue']-y)**2}).values()])
        count+=(base_eq-mse)/base_eq>=actual-1e-14
    return {'at_least':int(count),'draws':199,'rotatable':sum(len(v) for v in strata.values() if len(v)>1)}
def main(cache,manifest):
    issues,counts,per=select(cache,manifest);cases=[r for r in issues if r['y'] is not None]
    out={'counts':counts,'recorders':per,'folds':dict(Counter(str(r['week']%5) for r in cases)),'issues_days':len({r['date'] for r in issues}),'issues_files':len({(r['rec'],r['file']) for r in issues}), 'score_files':len({(r['rec'],r['file']) for r in cases}), 'score_tracks':len({(r['rec'],r['file'],r['B']) for r in cases}), 'arms':{}}
    def followup(arm):
        d=defaultdict(Counter)
        for r in issues:
            q=r['q'][arm]; k=r['net']+':'+('negative' if q<0 else 'positive' if q>0 else 'zero')
            d[k]['issued']+=1;d[k]['scored']+=r['y'] is not None
        return {k:dict(v) for k,v in sorted(d.items())}
    for arm in range(3):
        v=summary(cases,arm,full=True)
        if v is None:continue
        v['followup']=followup(arm);v['rotation']=rotations(cases,arm,v['gain'])
        late=[r for r in cases if r['late'] is not None]
        v['late_same_subset']={'early':summary(late,arm),'late':summary(late,arm,cue='late')}
        v['delayed_target']=summary([r for r in issues if r['y2'] is not None],arm,target='y2')
        v['known_day_only']=summary([r for r in cases if r['kind'] not in ('','other')],arm)
        onboth={d for d in {r['date'] for r in cases} if len({r['net'] for r in cases if r['date']==d})>1}
        tc=[r for r in cases if r['date'] not in onboth]
        v['cross_network']=summary(tc,arm,transfer=True) if all(sum(r['net']==k for r in tc)>=20 for k in ('AEON','ADEON')) else None
        v['support']=v['n']>=200 and v['days']>=30 and sum(s['n']>=10 for s in v['sites'].values())>=3
        early=v['late_same_subset']['early'];later=v['late_same_subset']['late']
        v['late_gate']=bool(early and later and early['n']>=50 and early['days']>=10 and early['equal']['cue']<later['equal']['cue'])
        v['candidate']=bool(v['support'] and v['gain']>=.05 and v['equal']['cue']<min(v['equal']['own'],v['equal']['simple']) and all(k in v['networks'] and v['networks'][k]['n']>=20 and v['networks'][k]['gain']>0 for k in ('ADEON','AEON')) and all(z>0 for z in v['slopes'].values()) and v['bootstrap_98_33'][0]>0 and v['rotation']['at_least']/199<=.05/3 and v['omit_largest_gain'] is not None and v['omit_largest_gain']>0 and v['late_gate'])
        out['arms']['H'+str(arm+1)]=v
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:3])
