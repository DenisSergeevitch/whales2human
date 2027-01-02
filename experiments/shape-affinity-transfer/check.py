"""Independent direct extraction and probability reconstruction for the primary tests."""
import argparse,csv,json,math,itertools
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import score

def read(root,name):
    with (root/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def stamp_date(s):
    d,m,y=s.split('-');return '-'.join([y,{'מרץ':'03','מאי':'05'}.get(m,m),d])
def mark(r):
    n=int(r.get('nClicks',r.get('nclicks')))
    if n not in range(3,11):return -1,0.
    a=tuple(float(r['ICI%d'%i]) for i in range(1,n))
    if any(not math.isfinite(x) or x<.015 for x in a):return -1,0.
    shape=3
    if max(a)/min(a)<=1.5:shape=0
    elif a[-1]/a[0]<2/3:shape=1
    elif a[-1]/a[0]>1.5:shape=2
    return 4*(n-3)+shape,sum(a)
def inputs(root):
    rr=read(root,'pacific_coda_data.csv');tt=read(root,'times.csv');doubled={x['time'].split()[0] for x in tt if x['gaps']=='doubled'}
    pd=defaultdict(list)
    for t in tt:
        d,h=t['time'].split();i=int(t['row']);r=rr[i-1]
        if d in doubled or int(d[:4])>=2013 or t['note']=='year differs':continue
        assert (r['date'],r['coda_number'])==(d,t['coda_number']);c,u=mark(r);hh,mm,ss=map(int,h.split(':'));pd[d].append((hh*3600+mm*60+ss,c,1,u,i))
    pg={}
    for d,rows in pd.items():
        last=-10000;seg=-1
        for row in sorted(rows):
            if row[0]-last>300:seg+=1
            pg.setdefault((d,'pacific',str(seg)),[]).append(row);last=row[0]
    rr=read(root,'retag.csv');flag=set()
    for pair in read(root,'coda-pairs.csv'):
        if pair['table']!='S19A':continue
        ids=[int(pair[x]) for x in ('line','other_line')];a,b=[rr[i-2] for i in ids]
        if pair['part']=='1' or (a['Focal'],b['Focal'])==('1.0','1.0'):flag.update(ids)
        if pair['click_twice']:flag.add(int(pair['click_twice']))
    cnt=Counter((stamp_date(r['Date']),r['Tag']) for r in rr if r['Tag']!='sw133b');chosen={}
    for (d,t),n in sorted(cnt.items(),key=lambda z:(-z[1],z[0][1])):chosen.setdefault(d,t)
    dg=defaultdict(list)
    for i,r in enumerate(rr,2):
        d=stamp_date(r['Date']);t=r['Tag']
        if chosen.get(d)!=t:continue
        c,u=mark(r);c=-1 if i in flag else c
        dg[d,t,r['REC'].partition('_')[0]].append((float(r['TsTo']),c,{'1.0':1,'0.0':0}.get(r['Focal'],-1),max(u,float(r['Duration'])),i))
    return pg,dg

def direct(groups,guard,pacific):
    by=defaultdict(list)
    for (d,tag,seg),rows in sorted(groups.items()):
        units=[(t,list(rs)) for t,rs in itertools.groupby(sorted(rows),key=lambda r:r[0])]
        for (t,a),(u,b) in zip(units,units[1:]):
            if len(a)!=1 or len(b)!=1:continue
            a,b=a[0],b[0]
            if not (0<u-t<=10 and u-t>a[3]+guard and a[1]>=0 and b[1]>=0 and b[2]==1 and a[2] in (0,1)):continue
            history=[rs[0] for v,rs in units if t-60<=v<t and len(rs)==1 and rs[0][1]>=0 and rs[0][2]==1 and t-v>rs[0][3]+guard]
            if not history:continue
            h=Counter(r[1] for r in history);by[d,a[2]].append((d,tag,seg,t,a[1],b[1],history[-1][1],tuple(h[j] for j in range(32)),a[4],b[4]))
    keep={d for (d,role),rs in by.items() if role==int(pacific) and len(rs)>=8}
    return [[r for (d,role),rs in sorted(by.items()) if d in keep and role==k for r in rs] for k in ([1] if pacific else [0,1])]

def canonical(r):return r[:7]+(tuple(r[7]),)+r[8:]
def dataset(rows):
    a,b,l=(np.array([r[i] for r in rows]) for i in (4,5,6));h=np.array([r[7] for r in rows]);return a,b,l,h

def base(rows,p,alpha,beta):
    a,b,l,h=dataset(rows);z=h+4*p;z[np.arange(len(rows)),l]*=math.exp(alpha);z[np.arange(len(rows)),a]*=math.exp(beta);return z/z.sum(1)[:,None]
def count(rows,q,C):
    a,b,l,h=dataset(rows);z=q*np.repeat(C[a//4],4,axis=1);return z/z.sum(1)[:,None]
def shape(rows,q,S):
    a,b,l,h=dataset(rows);z=q*S[a];out=z.copy()
    for j in range(0,32,4):out[:,j:j+4]=z[:,j:j+4]/z[:,j:j+4].sum(1)[:,None]*q[:,j:j+4].sum(1)[:,None]
    np.testing.assert_allclose(out.reshape(-1,8,4).sum(2),q.reshape(-1,8,4).sum(2),atol=1e-12,rtol=0);return out

def train(rows):
    a,b,l,h=dataset(rows);d=Counter(r[0] for r in rows);dt=Counter(r[:2] for r in rows);tags=Counter(k[0] for k in dt)
    w=np.array([len(rows)/len(d)/tags[r[0]]/dt[r[:2]] for r in rows]);N=len(rows);p=np.array([(1+w[b==j].sum())/(N+32) for j in range(32)])
    aa,bb=min(itertools.product(np.arange(7)/2,np.arange(-2,7)/2),key=lambda ab:sum(-w*np.log(base(rows,p,*ab)[np.arange(N),b])))
    q=base(rows,p,aa,bb)
    def affinity(a,b,q,k):
        observed=np.array([[w[(a==i)&(b==j)].sum() for j in range(k)] for i in range(k)]);expected=np.array([(w[a==i,None]*q[a==i]).sum(0) for i in range(k)])
        return np.maximum(.25,np.minimum(4,(observed+observed.T+5)/(expected+expected.T+5)))
    C=affinity(a//4,b//4,q.reshape(-1,8,4).sum(2),8);M=count(rows,q,C);S=affinity(a,b,M,32);return p,aa,bb,C,S

def evaluate(P,C,W):
    pk=train(P);out={}
    for rows,name,group in ((P,'pacific',lambda r:r[0][:4]),(C,'dominica',lambda r:r[0])):
        by=defaultdict(list)
        for g in sorted(set(map(group,rows))):
            tr=[r for r in rows if group(r)!=g];te=[r for r in rows if group(r)==g];p,a,b,K,S=train(tr);R=base(te,p,a,b);M=count(te,R,K);X=shape(te,M,S)
            if name=='pacific':pred=[R,M,X];labels=['R','M','S']
            else:
                own=train([r for r in W if group(r)!=g]);pc=count(te,R,pk[3]);pred=[R,pc,shape(te,pc,pk[4]),M,X,shape(te,M,own[4])];labels=['R','Pcount','Pshape','Mx','X','W']
            for i,r in enumerate(te):by[r[:2]].append([-math.log(q[i,r[5]]) for q in pred])
        days=defaultdict(list)
        for (d,t),vs in by.items():days[d].append(np.mean(vs,axis=0))
        out[name]={d:dict(zip(labels,np.mean(vs,axis=0))) for d,vs in days.items()}
    return out

def main(root,result):
    pg,dg=inputs(root);P,=direct(pg,1,True);C,W=direct(dg,.1,False);raw=score.load(root);p,d,_=score.groups(raw);pp,_,_=score.extract(p,True);cc,ww,_=score.extract(d,False)
    for x,y in zip((P,C,W),(pp,cc,ww)):assert sorted(x)==sorted(map(canonical,y)),(len(x),len(y))
    # Mutate one future target class in the original chronological input; cue context must remain identical.
    cue=C[0];key=cue[:3];old=next(r for r in dg[key] if r[4]==cue[9]);idx=dg[key].index(old);dg[key][idx]=(old[0],(old[1]+1)%32,old[2],old[3],old[4]);changed,_=direct(dg,.1,False);new=next(r for r in changed if r[:4]==cue[:4]);assert new[5]!=cue[5] and new[:5]==cue[:5] and new[6:]==cue[6:];dg[key][idx]=old
    actual=evaluate(P,C,W);expected=json.loads(result.read_text())['primary'];error=0.
    for pop,days in actual.items():
        assert set(days)==set(expected[pop]['bydate'])
        for day,v in days.items():
            for k,val in v.items():error=max(error,abs(val-expected[pop]['bydate'][day][k]))
    assert error<1e-10,error
    print(json.dumps({'cases':dict(zip(['Pacific','cross','same'],map(len,(P,C,W)))),'exact_case_match':True,'max_held_day_nll_abs_difference':error,'count_mass_invariant':True,'future_target_mutation_context_unchanged':True},indent=2,sort_keys=True))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_dir',type=Path);p.add_argument('result',type=Path);a=p.parse_args();main(a.input_dir,a.result)
