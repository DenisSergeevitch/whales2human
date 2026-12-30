"""python post_test.py five | score : do echoes narrow the place of a whale heard by TWO microphones? Weights fixed on practice."""
from post import *;import itertools
B1,B2=6,1;PR2=list(itertools.combinations(range(4),2))
def table(W,kd,g=None):
    o=[]
    for u in W:
        for s in PR2:
            if not all((kd,r) in u['E'] for r in s):continue
            base=u['R'].setdefault(s,region(u['D'][s],u['xy']));E=u['E'] if g is None else W[int(g.integers(len(W)))]['E']
            if not all((kd,r) in E for r in s):continue
            o.append((u['tr'],PR2.index(s))+base+region(u['D'][s]+sum(B1*E[kd,r][0]+B2*E[kd,r][1] for r in s),u['xy']))
    return np.array(o,float)
def rule(o,say=False):
    T=np.unique(o[:,0]);me=lambda f,x=None:float(np.mean([f(o[o[:,0]==t]) for t in T if t!=x]))
    ar=lambda q:np.exp(np.median(np.log(q[:,6]/q[:,2])));cv=lambda q:q[:,7].mean();er=lambda q:np.median(q[:,9]);e0=lambda q:np.median(q[:,5]);lp=lambda q:(q[:,8]-q[:,4]).mean()
    f=lambda x=None:(me(ar,x)<=.5)and(me(cv,x)>=.8)and(me(lp,x)>0)
    ok=f()and all(f(x) for x in T)
    if say:
        print('PASS' if ok else 'NOT PASSED',f'| area with echo / without {me(ar):.2f} | 90% area holds the place {me(cv):.2f} (without echo {me(lambda q:q[:,3].mean()):.2f}) | gain in log probability {me(lp):.2f} | off by {me(er):.0f} m, without echo {me(e0):.0f} m | cases {len(o)} tracks {len(T)}')
        print('   by track',{int(t):(int((o[:,0]==t).sum()),round(float(ar(o[o[:,0]==t])),2),round(float(cv(o[o[:,0]==t])),2),f'{e0(o[o[:,0]==t]):.0f}->{er(o[o[:,0]==t]):.0f} m') for t in T});print('   by pair',{''.join('ABCD'[i] for i in PR2[int(p)]):(round(float(ar(o[o[:,1]==p])),2),round(float(cv(o[o[:,1]==p])),2),f'{e0(o[o[:,1]==p]):.0f}->{er(o[o[:,1]==p]):.0f}') for p in np.unique(o[:,1])})
        print('   plain medians: area',np.median(o[:,2]).round(3),'->',np.median(o[:,6]).round(3),'km2, off by',np.median(o[:,5]).round(),'->',np.median(o[:,9]).round())
    return ok
if __name__=='__main__':
    n=6;five=sys.argv[1]=='five';W=load(sys.argv[2] if len(sys.argv)>2 else 'test',('back',)+tuple(f'plant{i}' for i in range(n)) if five else ('fwd','back'))
    for u in W:u['D']={s:direct(u['T'],u['B'],s)+prior() for s in PR2};u['R']={}
    if five:
        print('whales x 30 s',len(W),'tracks',np.bincount([u['tr'] for u in W]).tolist());print('2 nothing there (sound before the click):');rule(table(W,'back'),True)
        g=np.random.default_rng(3);print('2 echoes of another moment, 20 draws, passes',sum(rule(table(W,'back',g)) for _ in range(10)),'of 10 (before the click),',sum(rule(table(W,'plant0',g)) for _ in range(10)),'of 10 (made-up echoes of another whale)')
        print('3 made-up echoes pass',[rule(table(W,f'plant{i}'),i==0) for i in range(n)])
    else:
        o=table(W,'fwd');rule(o,True);np.save(SP+'post_test.npy',o);print('sound before the click:');rule(table(W,'back'),True)
