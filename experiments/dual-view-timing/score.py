"""Exploratory cross-view gap measurement diagnostic, not recipient prediction."""
import argparse,csv,hashlib,json,math
from collections import Counter,defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED={'retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','coda-pairs.csv':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'}
MODELS=('uncorrected','additive','scale','adjacent')
def read(d,n):
    p=d/n
    assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED[n],n
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def date(s):
    try:
        a,b,c=s.split('-')
        return datetime.strptime('-'.join([a,{'מרץ':'03','מאי':'05'}.get(b,b),c]),'%d-%m-%Y').date().isoformat()
    except ValueError:return None
def cases(d):
    raw=read(d,'retag.csv');edge=[x for x in read(d,'coda-pairs.csv') if x['table']=='S19A'];degree=Counter(int(x[k]) for x in edge for k in ('line','other_line'))
    out=[];flow=Counter(input_rows=len(raw),listed_pairs=len(edge))
    for e in edge:
        i,j=(int(e[k]) for k in ('line','other_line'))
        assert 2<=i<=len(raw)+1 and 2<=j<=len(raw)+1
        a,b=raw[i-2],raw[j-2];na,nb=int(a['nClicks']),int(b['nClicks'])
        assert (a['Tag'],b['Tag'],na,nb)==(e['tag'],e['other_tag'],int(e['clicks']),int(e['other_clicks']))
        if degree[i]!=1 or degree[j]!=1:flow['multi_edge']+=1;continue
        if e['part']!='0' or e['click_twice'].strip():flow['part_or_double_click']+=1;continue
        dt=date(a['Date'])
        if not dt or dt!=date(b['Date']) or a['Tag']==b['Tag']:flow['date_or_tag']+=1;continue
        if na!=nb or not 4<=na<=10:flow['count']+=1;continue
        try:v,w=[np.array([float(x['ICI'+str(k)]) for k in range(1,na)]) for x in (a,b)]
        except (ValueError,TypeError):flow['invalid_gap']+=1;continue
        if not all(np.isfinite(z).all() and (z>=.015).all() for z in (v,w)):flow['invalid_gap']+=1;continue
        full=int(e['together'])==na;usual=e['usual_rule']=='1';literal=a['Date']==b['Date']
        out.append((dt,v,w,full,usual,literal));flow['base_eligible']+=1
        if full:flow['full']+=1
    return out,dict(flow)
def calc(a,b):
    # Inputs: rows are paired measurements, columns are aligned gaps.
    allerr=[]
    for x,y in ((a,b),(b,a)):
        d=y-x;m=d.shape[1]
        other=(d.sum(1,keepdims=True)-d)/(m-1)
        ratio=((x*y).sum(1,keepdims=True)-x*y)/((x*x).sum(1,keepdims=True)-x*x)
        neigh=np.zeros_like(d);neigh[:,1:]+=d[:,:-1];neigh[:,:-1]+=d[:,1:]
        allerr.append(np.stack([d,d-other,y-x*ratio,d+.5*neigh],axis=-1)*1000)
    err=np.concatenate(allerr,axis=1)
    delta=b-a;energy=(delta*delta).mean(1)
    adj=(delta[:,:-1]*delta[:,1:]).mean(1)
    non=np.mean([delta[:,i]*delta[:,j] for i in range(delta.shape[1]) for j in range(i+2,delta.shape[1])],axis=0)
    norm=lambda z:np.divide(z,energy,out=np.zeros_like(z),where=energy>0)
    return abs(err).mean(1),(err*err).mean(1),np.stack([norm(adj),norm(non),norm(adj-non)],axis=1),energy==0
def dates_summary(case,floor):
    by=defaultdict(list)
    for dt,a,b,*_ in case:
        aa,ss,nn,zero=calc(a[None,:],b[None,:]);by[dt].append((aa[0],ss[0],nn[0],bool(zero[0])))
    all_dates={dt:{'pairs':len(z),'mae_ms':np.mean([x[0] for x in z],axis=0).tolist(),'mse_ms2':np.mean([x[1] for x in z],axis=0).tolist(),'products':np.mean([x[2] for x in z],axis=0).tolist(),'exact_pairs':sum(x[3] for x in z)} for dt,z in sorted(by.items())}
    dates={dt:z for dt,z in all_dates.items() if z['pairs']>=floor}
    result={'eligible_pairs':len(case),'date_floor':floor,'dates_all':all_dates,'included_dates':list(dates),'pairs_scored':sum(z['pairs'] for z in dates.values())}
    if not dates:return result
    a=np.array([z['mae_ms'] for z in dates.values()]);mae=a.mean(0);diff=a[:,0,None]-a[:,1:];rng=np.random.default_rng(20261228);boot=diff[rng.integers(len(a),size=(10000,len(a)))].mean(1)
    omit={dt:(np.delete(diff,i,0).mean(0).tolist() if len(a)>1 else None) for i,dt in enumerate(dates)}
    largest=max(dates,key=lambda d:dates[d]['pairs'])
    gain=100*(mae[0]-mae[1:])/mae[0] if mae[0]>0 else np.zeros(3)
    ci=np.quantile(boot,[.025,.975],axis=0).T
    pass_model=[bool(gain[j]>=10 and ci[j,0]>0 and all(v is not None and v[j]>0 for v in omit.values())) for j in range(2)]
    support=result['pairs_scored']>=100 and len(dates)>=4
    result.update(mae_ms=mae.tolist(),rmse_ms=np.sqrt(np.mean([z['mse_ms2'] for z in dates.values()],axis=0)).tolist(),products=np.mean([z['products'] for z in dates.values()],axis=0).tolist(),gain_pct=gain.tolist(),gain_ci_ms=ci.tolist(),omit_date_gain_ms=omit,largest_date=largest,largest_omitted_gain_ms=omit[largest],support=support,pass_model=pass_model,verdict=('SUPPORTED_CORRECTION' if any(pass_model) else 'NOT_SUPPORTED') if support else 'UNDER_SUPPORTED')
    return result
def synthetic():
    rng=np.random.default_rng(20261229);result={}
    for m in range(3,10):
        a0=np.resize([.08,.20,.12,.30],m)
        a=np.broadcast_to(a0,(2000,m))
        for kind in ('iid_gap','timestamp','common_scale'):
            for sig in (.5,1.,2.):
                s=sig/1000
                if kind=='iid_gap':d=rng.normal(0,s,size=a.shape)
                elif kind=='timestamp':d=np.diff(rng.normal(0,s/np.sqrt(2),size=(len(a),m+1)),axis=1)
                else:d=a*rng.normal(0,s/np.sqrt(np.mean(a0*a0)),size=(len(a),1))
                b=a+d;valid=(b>0).all(1);spread=np.ptp(np.c_[np.zeros(len(a)),np.cumsum(d,axis=1)],axis=1)
                aa,ss,products,_=calc(a[valid],b[valid])
                cells={}
                for gate in ('unselected','5ms','10ms'):
                    sel=np.ones(valid.sum(),bool) if gate=='unselected' else spread[valid]<=(.005 if gate=='5ms' else .010)
                    if sel.any():
                        means=aa[sel].mean(0)
                        cells[gate]={'retained':int(sel.sum()),'mae_ms':means.tolist(),'gain_pct':(100*(means[0]-means[1:])/means[0]).tolist(),'products':products[sel].mean(0).tolist()}
                    else:cells[gate]={'retained':0}
                result[f'{m}/{kind}/{sig}']=cells
    return result
def main():
    parser=argparse.ArgumentParser();parser.add_argument('data',type=Path);args=parser.parse_args()
    case,flow=cases(args.data);primary=[x for x in case if x[3]]
    out={'flow':flow,'models':MODELS,'products':['adjacent','nonadjacent','difference'],'primary':dates_summary(primary,10),'all_dates':dates_summary(primary,1),'partial_allowed':dates_summary(case,10),'usual_rule':dates_summary([x for x in primary if x[4]],10),'literal_label':dates_summary([x for x in primary if x[5]],10),'synthetic_draws':7*3*3*2000,'synthetic':synthetic()}
    print(json.dumps(out,indent=2,sort_keys=True,allow_nan=False))
if __name__=='__main__':main()
