"""Exploratory follow-up: live peer against the earlier local pool, never three-way cutoff tuning."""
import bisect, datetime as dt, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import score as S
import numpy as np

def ts(f):return dt.datetime.strptime(f,'%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc).timestamp()
def select(cache,manifest,original_dates):
    cache,dr,days,sites,recs=S.load(cache,manifest); counts=Counter();per=defaultdict(Counter);issues=[]
    for rec in recs:
        meta=dr[rec];stat=per[rec]
        ws=S.idx(S.read(cache/'whales'/f'{rec}.csv.gz'),['recording','whale']);rs=S.idx(S.read(cache/'recordings'/f'{rec}.csv.gz'),['recording'])
        ms=S.idx(S.read(cache/'minutes'/f'{rec}.csv.gz'),['recording','whale','minute'])
        files=defaultdict(lambda:defaultdict(dict))
        def inc(k,v=1):counts[k]+=v;stat[k]+=v
        for (f,w,m),r in ms.items():files[f][int(w)][int(m)]=r
        past=[]; validfiles=[]
        for f,tracks in sorted(files.items()):
            day0=f[:8];day=dt.datetime.strptime(day0,'%Y%m%d').date().isoformat()
            kind=days.get((rec,day0),{}).get('kind','');rr=rs[(f,)];secs=S.n(rr['seconds'])
            if day in original_dates:inc('initial_issue_date_files_excluded');continue
            if f[9:13]>='2340' or kind=='other' or not S.n(rr['fit'])>=70:inc('recording_screen');continue
            end=ts(f)+secs
            first={w:S.n(ws[(f,str(w))]['first']) for w in tracks}
            qgood={w:S.n(ws[(f,str(w))]['steady'])>=60 and .5<=S.n(ws[(f,str(w))]['uneven'])<10 for w in tracks}
            validfiles.append((f,tracks,day,kind,secs,first,qgood))
            for w,rows in tracks.items():
                if not qgood[w]:continue
                vv=[]
                for m,r in rows.items():
                    if m<1 or 60*(m+1)>secs or 60*(m-1)<first[w]-30 or first[w]+150>60*(m+1):continue
                    p=rows.get(m-1)
                    if S.minute_good(r) and S.minute_good(p):
                        x=math.log(S.n(r['interval']));d=x-math.log(S.n(p['interval']));vv.append((x,d))
                if vv:past.append((end,f,w,np.mean(vv,axis=0).tolist()))
        past.sort(key=lambda i:(i[0],i[1],i[2]));ends=[p[0] for p in past]
        for f,tracks,day,kind,secs,first,qgood in validfiles:
            end=ts(f);left=bisect.bisect_left(ends,end-21600);right=bisect.bisect_right(ends,end)
            pool=past[left:right]
            if len(pool)<2:
                inc('insufficient_prior_pool_files');continue
            inc('prior_pool_files');inc('prior_track_summaries_used',len(pool))
            values=np.array([p[3] for p in pool]);P,D=values.mean(0);sx,sd=values.std(0)
            dec=max(pool,key=lambda p:(p[0],p[1],-p[2]));age=end-dec[0]
            prev_issue={}
            for m in sorted(set(k for rows in tracks.values() for k in rows)):
                T=60*(m+1)
                if m<1 or T>secs:continue
                ready={w for w,rows in tracks.items() if qgood[w] and S.minute_good(rows.get(m-1)) and S.minute_good(rows.get(m)) and 60*(m-1)>=first[w]-30 and first[w]+150<=T}
                for B in sorted(ready):
                    inc('eligible_B_history')
                    if B in prev_issue and m-prev_issue[B]<3:
                        inc('history_cooldown');continue
                    def distance(w,j):return S.circ(S.n(tracks[w][j]['bearing']),S.n(tracks[B][j]['bearing']))
                    peers=ready-{B};ok=[w for w in peers if distance(w,m)>=15 and distance(w,m-1)>=15]
                    if not peers:inc('no_peer');continue
                    if not ok:inc('separation_fail');continue
                    A=min(ok,key=lambda w:(distance(w,m),w));prev_issue[B]=m;inc('issued')
                    bt,bp=tracks[B][m],tracks[B][m-1];at,ap=tracks[A][m],tracks[A][m-1]
                    bx,_,_,b=S.features(bt,bp,at,at,ap,ap,len(peers),f,T,meta,sites)
                    cx=bx+[P-b,D,abs(D),float(sx),float(sd),math.log1p(len(pool)),math.log1p(age),len(peers),distance(A,m),math.log1p(S.n(at['clicks'])),S.n(at['loud']),S.n(at['height']),S.circ(S.n(at['bearing']),S.n(ap['bearing']))]
                    a=math.log(S.n(at['interval']));da=a-math.log(S.n(ap['interval']))
                    q=[da-D,a-P];placebo=[dec[3][1]-D,dec[3][0]-P]
                    y=None
                    if 60*(m+2)>secs:inc('next_coverage')
                    elif tracks[B].get(m+1) is None:inc('next_missing')
                    elif not S.minute_good(tracks[B][m+1]):inc('next_quality')
                    else:y=math.log(S.n(tracks[B][m+1]['interval']))-b;inc('next_scored')
                    issues.append(dict(rec=rec,site=meta['place'],net=S.network(rec),date=day,week=S.week(day),file=f,m=m,B=B,A=A,C=-1,b=b,bx=bx,cx=cx,q=q,decoy=placebo,y=y,pool=len(pool)))
    return issues,dict(counts),{k:dict(v) for k,v in sorted(per.items())}
def main(cache,manifest):
    initial,_,_=S.select(cache,manifest);original_dates={r['date'] for r in initial}
    issues,counts,per=select(cache,manifest,original_dates);cases=[r for r in issues if r['y'] is not None]
    out={'excluded_initial_issue_dates':sorted(original_dates),'counts':counts,'recorders':per,'issue_days':len({r['date'] for r in issues}),'issue_files':len({(r['rec'],r['file']) for r in issues}),'score_files':len({(r['rec'],r['file']) for r in cases}),'score_tracks':len({(r['rec'],r['file'],r['B']) for r in cases}),'arms':{}}
    def cov(arm):
        d=defaultdict(Counter)
        for r in issues:
            q=r['q'][arm];k=r['net']+':'+('negative' if q<0 else 'positive' if q>0 else 'zero')
            d[k]['issued']+=1;d[k]['scored']+=r['y'] is not None
        return {k:dict(v) for k,v in sorted(d.items())}
    for arm in range(2):
        v=S.summary(cases,arm,full=True)
        if v is None:continue
        v.pop('bootstrap_98_33');W=defaultdict(list)
        for day,r in v['daily'].items():W[S.week(day)].append(r)
        W=np.array([[len(rows),sum(x['context'] for x in rows),sum(x['cue'] for x in rows)] for _,rows in sorted(W.items())])
        rng=np.random.default_rng(4127);sample=W[rng.integers(0,len(W),(3999,len(W)))].sum(1)
        g=(sample[:,1]-sample[:,2])/np.maximum(sample[:,1],1e-30)
        v['bootstrap_97_5']=[float(x) for x in np.quantile(g,[.0125,.9875])]
        v['rotation']=S.rotations(cases,arm,v['gain']);v['followup']=cov(arm);v['placebo']=S.summary(cases,arm,cue='decoy')
        both={d for d in {r['date'] for r in cases} if len({r['net'] for r in cases if r['date']==d})>1}
        tc=[r for r in cases if r['date'] not in both]
        v['cross_network']=S.summary(tc,arm,transfer=True) if all(sum(r['net']==k for r in tc)>=20 for k in ('AEON','ADEON')) else None
        v['support']=v['n']>=200 and v['days']>=30 and sum(s['n']>=10 for s in v['sites'].values())>=3
        v['candidate']=bool(v['support'] and v['gain']>=.05 and v['equal']['cue']<min(v['equal']['simple'],v['equal']['own'],v['placebo']['equal']['cue']) and all(k in v['networks'] and v['networks'][k]['n']>=20 and v['networks'][k]['gain']>0 for k in ('ADEON','AEON')) and all(z>0 for z in v['slopes'].values()) and v['bootstrap_97_5'][0]>0 and v['rotation']['at_least']/199<=.025 and v['omit_largest_gain'] is not None and v['omit_largest_gain']>0)
        out['arms']['H'+str(arm+4)]=v
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:3])
