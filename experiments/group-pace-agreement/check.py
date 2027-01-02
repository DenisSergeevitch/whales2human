"""Independent census via track-centric histories, alternative least-squares fits."""
import csv, datetime as dt, gzip, hashlib, itertools, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

def entries(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt') as f:return list(csv.DictReader(f))
def val(r,k):
    try:return float(r[k])
    except (ValueError,TypeError,KeyError):return float('nan')
def good(r):
    if r is None:return False
    return val(r,'clicks')>=30 and .35<=val(r,'interval')<=2 and all(np.isfinite(val(r,k)) for k in ('bearing','height','loud'))
def angle(a,b):return abs(math.remainder(val(a,'bearing')-val(b,'bearing'),360))
def time(f):return dt.datetime.strptime(f,'%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc)
def date(f):return time(f).date().isoformat()
def tick(day):return (dt.date.fromisoformat(day)-dt.date(1970,1,1)).days//7
def logi(r):return math.log(val(r,'interval'))
def change(i):return logi(i[1])-logi(i[0])
def bx(B,meta,sites,f,m):
    r,s=B; x=logi(s);d=change(B)
    now=time(f)+dt.timedelta(seconds=60*(m+1));h=now.hour+now.minute/60+now.second/3600
    return [x,d,abs(d),np.log1p(val(s,'clicks')),np.log1p(val(s,'clicks'))-np.log1p(val(r,'clicks')),angle(r,s),val(s,'height'),val(s,'loud'),math.sin(math.tau*h/24),math.cos(math.tau*h/24)]+[int(meta['place']==site) for site in sites]+[int(meta['samples_per_s']=='16000')]
def tables(cache,manifest):
    cache=Path(cache);pins=json.load(open(manifest))['files']
    for pin in pins:
        fp=cache/pin['path'].split('whale-minutes/')[1];data=fp.read_bytes()
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==pin['sha']
    meta={r['recorder']:r for r in entries(cache/'recorders.csv')};sites=sorted({r['place'] for r in meta.values()})
    kinds={(r['recorder'],r['day']):r['kind'] for r in entries(cache/'days.csv')}
    for fp in sorted((cache/'minutes').glob('*.csv.gz')):
        rec=fp.name[:-7]
        rr={r['recording']:r for r in entries(cache/'recordings'/fp.name)}
        ww={(r['recording'],int(r['whale'])):r for r in entries(cache/'whales'/fp.name)}
        tracks=defaultdict(lambda:defaultdict(dict))
        for r in entries(fp):tracks[r['recording']][int(r['whale'])][int(r['minute'])]=r
        files={}
        for f,tt in tracks.items():
            R=rr[f];sec=val(R,'seconds');kind=kinds.get((rec,f[:8]),'')
            if f[9:13]>='2340' or kind=='other' or not val(R,'fit')>=70:continue
            hist=defaultdict(dict)
            # Generate two-minute histories separately for each track.
            for w,mins in tt.items():
                W=ww[f,w];first=val(W,'first')
                if not (val(W,'steady')>=60 and .5<=val(W,'uneven')<10):continue
                for m,r in sorted(mins.items()):
                    p=mins.get(m-1);T=(m+1)*60
                    if m>=1 and T<=sec and T>=first+150 and 60*(m-1)>=first-30 and good(p) and good(r):hist[m][w]=(p,r)
            files[f]=(sec,tt,hist)
        yield rec,meta[rec],sites,files
def verify_select(cache,manifest):
    trio=[];pair=[];counts=Counter()
    content=list(tables(cache,manifest))
    for rec,meta,sites,files in content:
        for f,(sec,tt,hist) in sorted(files.items()):
            prev={}
            for m,rows in sorted(hist.items()):
                for B,Bh in sorted(rows.items()):
                    if B in prev and m-prev[B]<3:continue
                    feasible=[]
                    for U,V in itertools.combinations(sorted(set(rows)-{B}),2):
                        if min(angle(rows[w][j],rows[z][j]) for w,z in ((B,U),(B,V),(U,V)) for j in (0,1))>=15:
                            feasible.append((angle(Bh[1],rows[U][1])+angle(Bh[1],rows[V][1]),U,V))
                    if not feasible:continue
                    _,U,V=min(feasible);A,C=sorted((U,V),key=lambda w:(angle(rows[w][1],Bh[1]),w));prev[B]=m
                    Ah,Ch=rows[A],rows[C];x=bx(Bh,meta,sites,f,m);b=logi(Bh[1]);a,c=logi(Ah[1]),logi(Ch[1]);da,dc=change(Ah),change(Ch);d=(da+dc)/2
                    cx=x+[len(rows)-1,(a+c)/2-b,d,abs(d),da,abs(da),abs(a-c),np.mean([np.log1p(val(Ah[1],'clicks')),np.log1p(val(Ch[1],'clicks'))]),np.mean([val(Ah[1],'loud'),val(Ch[1],'loud')]),np.mean([angle(Ah[1],Bh[1]),angle(Ch[1],Bh[1])])]
                    q=[math.copysign(min(abs(da),abs(dc)),da) if da*dc>0 else 0.,((a+c)/2-b)*math.exp(-abs(a-c)/.1),abs(da-dc)]
                    z=tt[B].get(m+1)
                    y=logi(z)-b if good(z) and (m+2)*60<=sec else None
                    trio.append(((rec,f,m,B,A,C),date(f),x,cx,q,b,y))
    excluded={r[1] for r in trio}
    for rec,meta,sites,files in content:
        # First group historical samples by file and track, then independently search full prior files.
        summaries={}
        for f,(sec,tt,hist) in files.items():
            if date(f) in excluded:continue
            by=defaultdict(list)
            for m,rr in hist.items():
                for w,h in rr.items():by[w].append([logi(h[1]),change(h)])
            summaries[f]=[(w,np.mean(v,axis=0)) for w,v in by.items()]
        for f,samples in sorted(summaries.items()):
            sec,tt,hist=files[f];start=time(f);pool=[]
            for g,ss in summaries.items():
                end=time(g)+dt.timedelta(seconds=files[g][0]);age=(start-end).total_seconds()
                if 0<=age<=21600:
                    pool.extend((age,g,w,v) for w,v in ss)
            if len(pool)<2:continue
            P,D=np.mean([p[3] for p in pool],axis=0);sx,sd=np.std([p[3] for p in pool],axis=0)
            age,g,w,dec=sorted(pool,key=lambda p:(p[0],-time(p[1]).timestamp(),p[2]))[0]
            prev={}
            for m,rows in sorted(hist.items()):
                for B,Bh in sorted(rows.items()):
                    if B in prev and m-prev[B]<3:continue
                    options=[w for w in rows if w!=B and min(angle(rows[w][j],Bh[j]) for j in (0,1))>=15]
                    if not options:continue
                    A=min(options,key=lambda w:(angle(rows[w][1],Bh[1]),w));Ah=rows[A];prev[B]=m
                    x=bx(Bh,meta,sites,f,m);b=logi(Bh[1]);a=logi(Ah[1]);da=change(Ah)
                    cx=x+[P-b,D,abs(D),sx,sd,np.log1p(len(pool)),np.log1p(age),len(rows)-1,angle(Ah[1],Bh[1]),np.log1p(val(Ah[1],'clicks')),val(Ah[1],'loud'),val(Ah[1],'height'),angle(Ah[0],Ah[1])]
                    z=tt[B].get(m+1);y=logi(z)-b if good(z) and (m+2)*60<=sec else None
                    pair.append(((rec,f,m,B,A,-1),date(f),x,cx,[da-D,a-P],b,y,[dec[1]-D,dec[0]-P]))
    return trio,pair,excluded
def ridge(X,y,tr,te):
    mu=X[tr].mean(0);sd=X[tr].std(0);sd[sd==0]=1
    trX=np.c_[np.ones(tr.sum()),(X[tr]-mu)/sd];teX=np.c_[np.ones(te.sum()),(X[te]-mu)/sd]
    penalty=np.c_[np.zeros(X.shape[1]),np.sqrt(10)*np.eye(X.shape[1])]
    beta=np.linalg.lstsq(np.r_[trX,penalty],np.r_[y[tr],np.zeros(X.shape[1])],rcond=None)[0]
    return teX@beta
def calc(rows,arm,label,out,is_pair=False):
    obs=out['arms'][label];locs={tuple(p['locator']):p for p in obs['predictions']}
    rows=sorted((r for r in rows if r[6] is not None),key=lambda r:r[0])
    assert len(rows)==len(locs)==obs['n']
    assert {r[0] for r in rows}==set(locs)
    da=np.array([r[1] for r in rows]);fold=np.array([tick(d)%5 for d in da]);b=np.array([r[5] for r in rows]);y=np.array([r[6] for r in rows]);lo=np.log(.35)-b;hi=np.log(2)-b
    if not is_pair and arm==2:y=abs(y);hi=np.maximum(abs(lo),abs(hi));lo=np.zeros(len(y))
    assert np.allclose(y,[locs[r[0]]['target'] for r in rows],atol=1e-12)
    own=np.array([r[2] for r in rows]);cx=np.array([r[3] for r in rows]);q=np.array([r[4][arm] for r in rows]);X={'own':own,'context':cx,'cue':np.c_[cx,q]}
    if is_pair:X['placebo']=np.c_[cx,[r[7][arm] for r in rows]]
    pred={k:np.zeros(len(y)) for k in list(X)+['simple']}
    for f in set(fold):
        te=fold==f;tr=~te
        pred['simple'][te]=y[tr].mean() if not is_pair and arm==2 else 0
        for k,xx in X.items():pred[k][te]=ridge(xx,y,tr,te)
    for k in pred:pred[k]=np.clip(pred[k],lo,hi)
    for k in ('simple','own','context','cue'):
        assert np.allclose(pred[k],[locs[r[0]][k] for r in rows],rtol=1e-8,atol=1e-10),(label,k)
    def equal(v):return float(np.mean([np.mean((v[da==d]-y[da==d])**2) for d in set(da)]))
    scores={k:equal(v) for k,v in pred.items()}
    for k,v in scores.items():
        expected=obs['placebo']['equal']['cue'] if k=='placebo' else obs['equal'][k]
        assert abs(v-expected)<1e-10
    print(label,len(rows),'locators, target and four published forecasts agree; equal-date MSE:',{k:round(v,9) for k,v in scores.items()})
def main(cache,manifest,result,follow):
    a,b,exclude=verify_select(cache,manifest);r=json.load(open(result));f=json.load(open(follow))
    assert len(a)==r['counts']['issued'];assert sum(x[6] is not None for x in a)==r['counts']['next_scored']
    assert len(b)==f['counts']['issued'];assert sum(x[6] is not None for x in b)==f['counts']['next_scored'];assert sorted(exclude)==f['excluded_initial_issue_dates']
    print('Independent issued/scored:',len(a),sum(x[6] is not None for x in a),len(b),sum(x[6] is not None for x in b))
    print('Independent scored UTC dates:',len({x[1] for x in a if x[6] is not None}),len({x[1] for x in b if x[6] is not None}))
    for arm in range(3):calc(a,arm,'H'+str(arm+1),r)
    for arm in range(2):calc(b,arm,'H'+str(arm+4),f,True)
    print('RECOUNT PASS')
if __name__=='__main__':main(*sys.argv[1:5])
