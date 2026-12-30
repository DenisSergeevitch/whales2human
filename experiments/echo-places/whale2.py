"""Repeat of the two-microphone test. Clicks are sorted into whales by the TWO microphones only; all four serve only to check the place.
whale2.py truth T0 T1 OUT | score OUT kinds...   (env NORWAY_FILE, NORWAY_MID)"""
import sys,pickle,itertools;from post_test import *;from whale_look import clicks;from whale_truth import tracks,job as tjob
P2=list(itertools.combinations(range(4),2));CD=__import__('os').environ.get('ECHO_DATA','data')+'/'
def sort2(X,a,b):
    """whales heard by two microphones: peaks of the arrival difference, and the click pairs of each peak"""
    A,B=X[a],X[b]
    if min(len(A),len(B))<10:return []
    d=(B[:,1][None]-A[:,1][:,None]);q=np.minimum(np.log(A[:,2])[:,None],np.log(B[:,2])[None]);out=[];ua=np.ones(len(A),bool);ub=np.ones(len(B),bool);mx=.45
    for _ in range(5):
        k=(np.abs(d)<mx)&ua[:,None]&ub[None];h=np.convolve(np.bincount(((d[k]+mx)/.001).astype(int),q[k],int(2*mx/.001)+2),np.ones(3),'same');m=np.median(h);s=(h-m)/(1.48*np.median(np.abs(h-m))+1e-9);i=int(s.argmax())
        if s[i]<10:break
        c=(i+.5)*.001-mx;w=np.argwhere(k&(np.abs(d-c)<.003));w=w[np.argsort(-q[w[:,0],w[:,1]])];sa,sb_,M=set(),set(),[]
        for i1,j1 in w:
            if i1 in sa or j1 in sb_:continue
            sa.add(i1);sb_.add(j1);M.append((i1,j1))
        if len(M)<15:break
        M=np.array(sorted(M));c=float(np.median(d[M[:,0],M[:,1]]));M=M[np.abs(d[M[:,0],M[:,1]]-c)<.002]
        if len(M)<15:break
        T=np.full((len(M),4),np.nan);T[:,a]=A[M[:,0],1];T[:,b]=B[M[:,1],1];out.append(dict(T=T,tau=c,score=float(s.max())));ua[M[:,0]]=False;ub[M[:,1]]=False
    return out
def geo2(a):return geo(a)
def main():
    if sys.argv[1]=='truth':
        t0,t1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(8) as p:
            K=list(p.map(clicks,[(r,s) for r in RR for s in range(t0,t1-20,20)]));X=np.array([(int('ABCD'.index(q[0][-1])),t,h) for q in K for t,h in zip(q[3],q[4]) if h>9]);J=[(w,[X[(X[:,0]==k)&(X[:,1]>=w)&(X[:,1]<w+31)].copy() for k in range(4)]) for w in range(t0,t1-31,15)];R=list(p.map(tjob,J))
        Tr=[t for t in tracks(R) if len(t)>=2];pickle.dump(dict(R=R,J=J,Tr=Tr),open(CD+out+'_truth.pkl','wb'));print('clicks per buoy',np.bincount(X[:,0].astype(int)).tolist(),'windows',len(R),'places',sum(len(o) for _,_,o in R),'tracks',[(len(t),t[0][0],t[-1][0],(t[0][2][:2]-M0).round().tolist(),(t[-1][2][:2]-M0).round().tolist(),round(float(np.median([e[2][2] for e in t])))) for t in Tr])
        lab={(e[0],e[1]):i for i,t in enumerate(Tr) for e in t};n=m=0;L=[]
        for (w,Xw),(_,_,O) in zip(J,R):
            if w%30:continue
            for a,b in P2:
                for g in sort2(Xw,a,b):
                    n+=1;best=None
                    for k,o in enumerate(O):
                        if (w,k) not in lab or o['n']<8:continue
                        same=(np.abs(g['T'][:,a][:,None]-o['T'][:,a][None]).min(1)<5e-4).sum()
                        if abs(np.median(o['T'][:,b]-o['T'][:,a])-g['tau'])<.003 and same>=8 and(best is None or same>best[0]):best=(same,k,o)
                    if best:m+=1;L.append(dict(w=w,k=best[1],a=a,b=b,T=g['T'],q=best[2]['q'],xy=best[2]['q'][:2]-M0,tr=lab[w,best[1]],share=best[0]/len(g['T'])))
        pickle.dump(L,open(CD+out+'_pairs.pkl','wb'));print('whales sorted by two microphones',n,'| with a four-microphone place to check',m,'| share of clicks the same',np.median([l['share'] for l in L]).round(2),'cases per track',np.bincount([l['tr'] for l in L]).tolist());return
    out=sys.argv[2];kinds=sys.argv[3:];L=pickle.load(open(CD+out+'_pairs.pkl','rb'));g=np.random.default_rng(5);J=[((l['w'],l['k'],r,dict(T=l['T'],q=l['q'])),kd!='back') for kd in ('fwd','back') if any((k=='back')==(kd=='back') or k=='plant' for k in kinds) for l in L for r in(l['a'],l['b'])]
    need=[kd for kd in('fwd','back') if (kd=='back' and ('back' in kinds or 'plant' in kinds)) or (kd=='fwd' and 'fwd' in kinds)]
    with ProcessPoolExecutor(8) as p:
        Y={kd:list(p.map(prep,[((l['w'],l['k'],r,dict(T=l['T'],q=l['q'])),kd=='fwd') for l in L for r in(l['a'],l['b'])],chunksize=4)) for kd in need};ts=sorted({(r,300*round((l['w']+15)/300)) for l in L for r in(l['a'],l['b'])});HE=dict(p.map(geo,ts))
    for l in L:l['E']={}
    for q in range(4):
        Tm=templates(DEP[q])
        for i,l in enumerate(L):
            for j,r in enumerate((l['a'],l['b'])):
                if r!=q:continue
                for kd in kinds:
                    x=Y['back' if kd=='plant' else kd][2*i+j]
                    if x is None:continue
                    m=plant(x,g) if kd=='plant' else x['m'];l['E'][kd,r]=late_early(x['t'],m,Tm,buoys(l['w']+15)[r],r,HE[r,300*round((l['w']+15)/300)])
        del Tm
    o={kd:[] for kd in kinds}
    for l in L:
        s=(l['a'],l['b']);l['D']=direct(l['T'],buoys(l['w']+15),s)+prior();b=region(l['D'],l['xy'])
        for kd in kinds:
            if all((kd,r) in l['E'] for r in s):o[kd].append((l['tr'],P2.index(s))+b+region(l['D']+sum(B1*l['E'][kd,r][0]+B2*l['E'][kd,r][1] for r in s),l['xy']))
    for kd in kinds:print('\n##',kd);rule(np.array(o[kd],float),True)
    pickle.dump(dict(L=[{k:v for k,v in l.items() if k not in('D','E')} for l in L],o=o),open(CD+out+f'_{"_".join(kinds)}.pkl','wb'))
if __name__=='__main__':main()
