"""Count-controlled coarse shape transfer and recorded-role specificity."""
import argparse,csv,hashlib,json
from collections import Counter,defaultdict,deque
from datetime import datetime
from pathlib import Path
import numpy as np
EXPECTED={'times.csv':'8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01','pacific_coda_data.csv':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf','retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','coda-pairs.csv':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'}
K=32;counts=np.arange(K)//4
def load(root):
    root=Path(root)
    for k,h in EXPECTED.items():assert hashlib.sha256((root/k).read_bytes()).hexdigest()==h,k
    return {k:list(csv.DictReader((root/k).open(encoding='utf-8-sig'))) for k in EXPECTED}
def date(r):return datetime.strptime(r.replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').strftime('%Y-%m-%d')
def classify(r,regular=1.5):
    n=int(r['nClicks'] if 'nClicks' in r else r['nclicks'])
    if not 3<=n<=10:return -1,0.
    z=[float(r['ICI'+str(i)]) for i in range(1,n)]
    if not all(np.isfinite(v) and v>=.015 for v in z):return -1,0.
    rat=z[-1]/z[0];s=0 if max(z)/min(z)<=regular else 1 if rat<2/3 else 2 if rat>1.5 else 3
    return 4*(n-3)+s,sum(z)
def groups(raw,reg=1.5,all_tags=False,all_links=False,omit_prefix=False):
    a=raw['pacific_coda_data.csv'];t=raw['times.csv'];bad={x['time'][:10] for x in t if x['gaps']=='doubled'};P=defaultdict(list);e=Counter()
    for x in t:
        row=a[int(x['row'])-1];d,h=x['time'].split();assert row['coda_number']==x['coda_number']
        if d in bad:e['doubled']+=1;continue
        if d[:4]>='2013':e['coarse']+=1;continue
        if x['note']=='year differs':e['year_mismatch']+=1;continue
        assert d==row['date'];H,M,S=map(int,h.split(':'));v,dur=classify(row,reg)
        P[d].append((H*3600+M*60+S,v,1,dur,int(x['row'])))
    p=[]
    for d,rows in sorted(P.items()):
        g=defaultdict(list)
        for r in rows:g[r[0]].append(r)
        s=[];last=None;i=0
        for tt,rr in sorted(g.items()):
            if last is not None and tt-last>300:p.append((d,'pacific',str(i),s));s=[];i+=1
            s.append((tt,rr));last=tt
        if s:p.append((d,'pacific',str(i),s))
    e['retained']=sum(len(rr) for _,_,_,s in p for _,rr in s);e['untyped']=sum(r[1]<0 for _,_,_,s in p for _,rr in s for r in rr);e['segments']=len(p)
    rows=raw['retag.csv'];flag=set();linked=set();types=Counter()
    for x in raw['coda-pairs.csv']:
        if x['table']!='S19A':continue
        i,j=int(x['line']),int(x['other_line']);r,s=rows[i-2],rows[j-2]
        assert r['Tag']==x['tag'] and s['Tag']==x['other_tag'] and int(r['nClicks'])==int(x['clicks']) and int(s['nClicks'])==int(x['other_clicks'])
        linked.update((i,j))
        if x['part']=='1':flag.update((i,j));types['part_pairs']+=1
        if r['Focal']==s['Focal']=='1.0':flag.update((i,j));types['both_focal_pairs']+=1
        if x['click_twice']:flag.add(int(x['click_twice']));types['double_click_pairs']+=1
    if all_links:flag|=linked
    n=Counter((date(r['Date']),r['Tag']) for r in rows if r['Tag']!='sw133b')
    choose={d:min((t for dd,t in n if dd==d),key=lambda t:(-n[d,t],t)) for d,t in n}
    h=defaultdict(list);de=Counter()
    for i,r in enumerate(rows,2):
        t=r['Tag'];d=date(r['Date']);rec=r['REC'].split('_')[0]
        if t=='sw133b':de['sw133b']+=1;continue
        if not all_tags and t!=choose[d]:de['unselected_view']+=1;continue
        if omit_prefix and rec=='sw061b00':de['ambiguous_prefix']+=1;continue
        c,du=classify(r,reg);role=int(float(r['Focal'])) if r['Focal'] in ('0.0','1.0') else -1
        if i in flag:c=-1;de['flagged']+=1
        if c<0:de['untyped_or_flagged']+=1
        if role<0:de['unknown_role']+=1
        h[d,t,rec].append((float(r['TsTo']),c,role,max(du,float(r['Duration'])),i))
    dset=[]
    for (d,t,r),rows in sorted(h.items()):
        stamps=defaultdict(list)
        for rr in rows:stamps[rr[0]].append(rr)
        dset.append((d,t,r,sorted(stamps.items())))
    de['retained']=sum(len(v) for _,_,_,g in dset for _,v in g);de['segments']=len(dset)
    return p,dset,{'pacific':dict(e),'dominica':dict(de),'selected_tags':choose,'pair_flags':{**types,'flagged_lines':len(flag),'linked_lines':len(linked)}}
def extract(groups,pacific,window=60,horizon=10):
    by=defaultdict(list);exc=Counter();guard=1 if pacific else .1
    for d,tag,seg,g in groups:
        for i in range(len(g)-1):
            t,L=g[i];u,U=g[i+1];dt=u-t
            if not 0<dt<=horizon:exc['gap']+=1;continue
            if len(L)!=1 or len(U)!=1:exc['ties']+=1;continue
            A,B=L[0],U[0]
            if min(A[1],B[1])<0:exc['invalid_shape']+=1;continue
            if B[2]!=1 or A[2]<0:exc['target_or_cue_role']+=1;continue
            if dt<=A[3]+guard:exc['uncertain_end']+=1;continue
            hist=[]
            for j in range(i-1,-1,-1):
                v,V=g[j]
                if v<t-window:break
                if len(V)==1 and V[0][1]>=0 and V[0][2]==1 and t-v>V[0][3]+guard:hist.append(V[0])
            if not hist:exc['no_prior_history']+=1;continue
            vec=np.bincount([r[1] for r in hist],minlength=K)
            by[d, A[2]].append((d,tag,seg,t,A[1],B[1],hist[0][1],vec,A[4],B[4]))
    if pacific:
        days={d for (d,r),v in by.items() if len(v)>=8}
        primary=[a for (d,r),v in sorted(by.items()) if d in days for a in v];same=[]
    else:
        days={d for (d,r),v in by.items() if r==0 and len(v)>=8}
        primary=[a for (d,r),v in sorted(by.items()) if d in days and r==0 for a in v]
        same=[a for (d,r),v in sorted(by.items()) if d in days and r==1 for a in v]
    if pacific:exc['below_floor_cases']=sum(len(v) for (d,r),v in by.items() if d not in days)
    else:
        exc['below_floor_cross_cases']=sum(len(v) for (d,r),v in by.items() if d not in days and r==0);exc['same_cases_outside_cross_dates']=sum(len(v) for (d,r),v in by.items() if d not in days and r==1)
    exc['below_floor_days']=len({d for (d,r),v in by.items() if d not in days and (pacific or r==0)})
    return primary,same,dict(exc)
def arrays(rows):
    return {'d':np.array([r[0] for r in rows]),'tag':np.array([r[1] for r in rows]),'seg':np.array([r[2] for r in rows]),'t':np.array([r[3] for r in rows]),'a':np.array([r[4] for r in rows],int),'b':np.array([r[5] for r in rows],int),'l':np.array([r[6] for r in rows],int),'h':np.array([r[7] for r in rows],int).reshape((-1,K))}
def subset(x,ii):return {k:v[ii] for k,v in x.items()}
def weights(x):
    d=x['d'];t=x['tag'];nd={k:len(set(t[d==k])) for k in set(d)};n=Counter(zip(d,t))
    return np.array([len(d)/(len(nd)*nd[k]*n[k,l]) for k,l in zip(d,t)])
def norm(P):return P/P.sum(axis=1,keepdims=True)
def R(x,p,alpha,beta):
    P=norm(x['h']+4*p);i=np.arange(len(P))
    P[i,x['l']]*=np.exp(alpha);P[i,x['a']]*=np.exp(beta)
    return norm(P)
def fitbase(x):
    w=weights(x);p=(np.bincount(x['b'],weights=w,minlength=K)+1)/(len(w)+K); loss=[]
    i=np.arange(len(w))
    # deterministic lexicographic grid
    ab=[(a/2,b/2) for a in range(7) for b in range(-2,7)]
    for a,b in ab:
        q=R(x,p,a,b);loss.append(-np.dot(w,np.log(q[i,x['b']])))
    alpha,beta=ab[int(np.argmin(loss))];return p,alpha,beta
def applycount(q,a,C):return norm(q*C[a//4][:,counts])
def applyshape(M,a,S):
    z=(M*S[a]).reshape((-1,8,4));mass=M.reshape((-1,8,4)).sum(axis=2,keepdims=True)
    res=(z/z.sum(axis=2,keepdims=True)*mass).reshape((-1,K))
    assert np.max(abs(res.reshape((-1,8,4)).sum(axis=2)-mass[:,:,0]))<1e-12
    return res
def kernel(x):
    p,alpha,beta=fitbase(x);r=R(x,p,alpha,beta);w=weights(x);a=x['a'];b=x['b']
    C=np.zeros((8,8));E=C.copy();np.add.at(C,(a//4,b//4),w);np.add.at(E,a//4,w[:,None]*r.reshape((-1,8,4)).sum(axis=2))
    kk=np.clip((C+C.T+5)/(E+E.T+5),.25,4);m=applycount(r,a,kk)
    C=np.zeros((K,K));E=C.copy();np.add.at(C,(a,b),w);np.add.at(E,a,w[:,None]*m)
    ks=np.clip((C+C.T+5)/(E+E.T+5),.25,4)
    return p,alpha,beta,kk,ks
def loss(P,b):return -np.log(P[np.arange(len(b)),b])
def daymean(x,v):
    out={}
    for d in sorted(set(x['d'])):
        g=x['d']==d;out[d]=np.mean([np.mean(v[g&(x['tag']==t)],axis=0) for t in sorted(set(x['tag'][g]))],axis=0)
    return out
def stats(x,by,a,b,year=False):
    g={d:float(v[a]-v[b]) for d,v in by.items()};k=sorted(g);group=defaultdict(list)
    for d in k:group[d[:4] if year else d].append(g[d])
    tot=np.array([sum(group[z]) for z in sorted(group)]);n=np.array([len(group[z]) for z in sorted(group)]);ix=np.random.default_rng(20261228).integers(0,len(n),(10000,len(n)))
    draws=tot[ix].sum(axis=1)/n[ix].sum(axis=1)
    largest=max(k,key=lambda d:sum(x['d']==d))
    return {'gain':float(np.mean(list(g.values()))),'positive_days':sum(v>0 for v in g.values()),'positive_groups':sum(bool(np.mean(v)>0) for v in group.values()),'groups':len(group),'boot95':np.quantile(draws,[.025,.975]).tolist(),'delete_largest':float(np.mean([v for d,v in g.items() if d!=largest])),'largest':largest,'delete_group':{z:float(np.mean([v for d,v in g.items() if (d[:4] if year else d)!=z])) for z in group if len(group)>1}}
def describe(x,losses,names,contrasts,year=False):
    by=daymean(x,losses);out={'n':len(x['d']),'dates':len(by),'score':dict(zip(names,np.mean(list(by.values()),axis=0).tolist())),'bydate':{d:{'n':int(sum(x['d']==d)),**dict(zip(names,v.tolist()))} for d,v in by.items()}}
    for a,b in contrasts:out[a+'-'+b]=stats(x,by,names.index(a),names.index(b),year)
    return out
def pacific_fit(P):
    x=arrays(P);y=np.array([d[:4] for d in x['d']]);L=np.zeros((len(y),3))
    for k in sorted(set(y)):
        tr=subset(x,y!=k);te=subset(x,y==k);p,a,b,C,S=kernel(tr);r=R(te,p,a,b);m=applycount(r,te['a'],C);s=applyshape(m,te['a'],S)
        L[y==k]=np.stack([loss(q,te['b']) for q in (r,m,s)],axis=1)
    return describe(x,L,['R','M','S'],[('M','S')],True),kernel(x)
def gate(s,days,threshold=.02):
    return s['gain']>=threshold and s['positive_days']>=.75*days and s['boot95'][0]>0 and s['delete_largest']>0 and bool(s['delete_group']) and min(s['delete_group'].values())>0
def dom_fit(C,W,pac,do_decoy=True,extra=False):
    x=arrays(C);w=arrays(W);n=len(C);L=np.zeros((n,6));base=np.zeros((n,K));sk=np.zeros((n,K,K));alphas={};same_n={}
    for d in sorted(set(x['d'])):
        tr=subset(x,x['d']!=d);te=subset(x,x['d']==d);tw=subset(w,w['d']!=d);same_n[d]=len(tw['d'])
        if not len(tw['d']):return {'verdict':'under-supported empty same-role training','n':n,'dates':len(set(x['d']))}
        p,a,b,CC,CS=kernel(tr);_,_,_,_,WS=kernel(tw);alphas[d]=[a,b];rr=R(te,p,a,b)
        pc=applycount(rr,te['a'],pac[3]);ps=applyshape(pc,te['a'],pac[4]);m=applycount(rr,te['a'],CC);z=applyshape(m,te['a'],CS);v=applyshape(m,te['a'],WS)
        idx=x['d']==d;L[idx]=np.stack([loss(q,te['b']) for q in (rr,pc,ps,m,z,v)],axis=1);base[idx]=m;sk[idx]=CS
    out=describe(x,L,['R','Pcount','Pshape','Mx','X','W'],[('Pcount','Pshape'),('R','Pshape'),('Mx','X'),('W','X')])
    out.update({'same_role_training_cases_total':len(W),'same_role_training_cases_by_fold':same_n,'alpha_beta':alphas})
    if do_decoy:
        cell=defaultdict(list)
        for i in range(n):cell[x['d'][i],x['tag'][i],x['seg'][i],int(x['t'][i]//60),int(x['a'][i]//4)].append(i)
        rot=[np.array(sorted(q,key=lambda i:x['t'][i])) for q in cell.values() if len(q)>1]
        rng=np.random.default_rng(20261229);gains=[];change=[]
        for _ in range(199):
            donor=x['a'].copy()
            for ix in rot:donor[ix]=np.roll(donor[ix],int(rng.integers(1,len(ix))))
            change.append(float(np.mean(donor!=x['a'])))
            zz=(base*sk[np.arange(n),donor]).reshape((-1,8,4));mass=base.reshape((-1,8,4)).sum(axis=2,keepdims=True);z=(zz/zz.sum(axis=2,keepdims=True)*mass).reshape((-1,K))
            gains.append(float(np.mean(list(daymean(x,L[:,3]-loss(z,x['b'])).values()))))
        real=out['Mx-X']['gain'];out['decoy']={'draws':199,'cells':len(cell),'rotatable':len(rot),'mean_changed_fraction':float(np.mean(change)),'mean_gain':float(np.mean(gains)),'q95':float(np.quantile(gains,.95)),'fraction_strictly_worse':float(np.mean(np.array(gains)<real))}
    out['A_transfer_gate']=bool(out['dates']>=6 and gate(out['Pcount-Pshape'],out['dates']) and out['R-Pshape']['gain']>=.02)
    out['B_role_gate']=bool(out['dates']>=6 and gate(out['W-X'],out['dates']) and out['Mx-X']['gain']>=.02 and do_decoy and out['decoy']['mean_changed_fraction']>=.1 and out['decoy']['fraction_strictly_worse']>=.95)
    return (out,L) if extra else out
def run(raw,reg=1.5,all_tags=False,all_links=False,omit_prefix=False,window=60,horizon=10,decoys=True):
    p,d,inv=groups(raw,reg,all_tags,all_links,omit_prefix);P,_,px=extract(p,True,window,horizon);C,W,dx=extract(d,False,window,horizon)
    if len(set(r[0] for r in P))<2 or len(set(r[0] for r in C))<2 or not W:return {'inventory':inv,'p_exclusions':px,'d_exclusions':dx,'n':{'P':len(P),'C':len(C),'W':len(W)},'verdict':'under-supported'}
    Pscore,PK=pacific_fit(P);D=dom_fit(C,W,PK,do_decoy=decoys)
    A=bool(Pscore['M-S']['groups']>=6 and Pscore['M-S']['gain']>=.02 and D.get('A_transfer_gate',False))
    return {'inventory':inv,'p_exclusions':px,'d_exclusions':dx,'pacific':Pscore,'dominica':D,'A_verdict':'supported' if A else 'not supported','B_verdict':'supported' if D.get('B_role_gate') else 'not supported'}
def main(root):
    raw=load(root);primary=run(raw);print('PRIMARY',primary.get('pacific',{}).get('score'),primary.get('dominica',{}).get('score'),primary.get('A_verdict'),primary.get('B_verdict'),flush=True)
    sens={}
    for name,kwargs in [('history30',{'window':30}),('history120',{'window':120}),('horizon5',{'horizon':5}),('all_tags',{'all_tags':True}),('all_links',{'all_links':True}),('omit_prefix',{'omit_prefix':True}),('regular2',{'reg':2})]:
        sens[name]=run(raw,**kwargs,decoys=False);print(name,sens[name].get('dominica',{}).get('score'),flush=True)
    return {'primary':primary,'sensitivities':sens}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_dir');p.add_argument('--output',required=True);a=p.parse_args();Path(a.output).write_text(json.dumps(main(a.input_dir),sort_keys=True,indent=2,allow_nan=False)+'\n')
