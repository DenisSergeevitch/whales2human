"""Prints every number of our score from the tables in this folder and the published tables beside it. No sound needed; numpy, scipy, pandas and numba.
usage, in experiments/adeon/from-sound: python3 check.py [score|course|other|days|same|alike|two|h900|draws]   without a word: all, about half a minute"""
import os,sys,json; import numpy as np,pandas as pd,score,widen,final,tables
os.chdir(os.path.dirname(os.path.abspath(__file__))); A,B,C=score.HOW
# days of BLE2019-705 with kind = other in days.csv of #2986 (@lemonleks) as merged on 25 December 2026. Until 17:23 UTC that day its rule marked 12 days: these and 20191215 20200129 20200312 20200314 20200411 20200708 20200814. No pair of the rank lies on the seven
OTHER='20200315 20200317 20200407 20200503 20200520'.split()
def head(t): print('\n== '+t,flush=True)
def depth(D,label=''): return final.shared(D,label)
def page_way(D,label='',mins=None):
    """added after the first score: range removed as vertical.py of the author does it, a parabola in the logarithm of range. score.py takes a parabola in range itself, though the plan says "as on the page" """
    M=score.minutes(D) if mins is None else mins; ok=[(w[np.isfinite(w)],x) for d,m in zip(D,M) for w,x in zip(m,d['far'])]; z=np.concatenate([w for w,_ in ok]); x=np.concatenate([np.full(len(w),np.log(x)) for w,x in ok if len(w)]); c=np.polyfit(x,z,2); sd=(z-np.polyval(c,x)).std(); v=[];k=[]
    for d,m in zip(D,M):
        for i,j in np.argwhere(np.triu(d['apart'],1)): q=(m[i]-np.polyval(c,np.log(d['far'][i])))*(m[j]-np.polyval(c,np.log(d['far'][j])))/sd**2; q=q[np.isfinite(q)]; v+=q.tolist(); k+=[d['day']]*len(q)
    k=np.array(k); w=np.ones(len(v)); final.say(label+'depth, range removed as on the page',score.boot(k,np.array(v),w),k,w)
def one():
    head('The first score: every row of the plan, by final.py from tables/base. outputs/first.txt is the first output, saved at 15:12:09 UTC on 25 December 2026'); import runpy,tempfile; f=os.path.join(tempfile.mkdtemp(),'again.json'); sys.argv=['final.py','tables/base',f]; runpy.run_path('final.py',run_name='__main__')
    new,first=(json.load(open(x)) for x in (f,'outputs/first.json')); d=[(k,q) for k in first for q,v in first[k].items() if k not in new or q not in new[k] or (abs(new[k][q]-v)>5e-4 if isinstance(v,(int,float)) else new[k][q]!=v)]; print('rows here and in the first output:',len(new),len(first),'; numbers that differ by more than 0.0005:',[(k,q,round(first[k][q],4),round(new[k][q],4)) for k,q in d] or 'none'); print('not in the first output:'); page_way(tables.load('tables/base'))
def plain():
    """after the first score: what the rule for the course does. score.py pulls the course to zero, weighs each speed by its error, counts each whale once and wants two windows of it (rule of experiments/rank-third-season/rank.py). Here: plain least squares over all sideways speeds"""
    head('After the first score: the course by plain least squares, no pull to zero, no weights, every window once')
    keep=score.moments,score.solve
    def moments(v):
        g=np.isfinite(v[:,0]); s,b=v[g,0],v[g,2]; q=np.c_[-np.sin(b),np.cos(b)]; return np.r_[(q[:,0]**2).sum(),(q[:,0]*q[:,1]).sum(),(q[:,1]**2).sum(),(q[:,0]*s).sum(),(q[:,1]*s).sum()] if g.any() else None
    score.moments,score.solve=moments,lambda M: np.linalg.pinv(np.array([[M[0],M[1]],[M[1],M[2]]]))@M[3:]
    D=tables.load('tables/base'); final.rank(D,'plain, ',parts=('real','strangers','less')); final.rank([d for d in D if d['date'][3:] not in OTHER],'plain, without the marked days, ',(A,C),parts=('real','strangers','less')); score.moments,score.solve=keep
def other():
    head('Other versions of the positions')
    for s,t in (('period','upright fitted for seven parts of the season'),('mis3','echo height within 3 degrees'),('bent','sound paths bent by a typical warm-water column, assumed'),('guide','after the first score: right-angled array with the arms of #2986, own upright')):
        print('\n'+s+': '+t); D=tables.load('tables/'+s); final.rank(D,s+', ',(A,C),parts=('real','less')); depth(D,s+', '); page_way(D,s+', ')
    X,Y=tables.load('tables/base'),tables.load('tables/bent')
    for t,D in (('straight',X),('bent',Y)):
        r=np.array([x for d in X for x in d['far']]); z=np.array([np.nanmedian(w[:,4]) for d in D for w in d['W']]); print(t,'paths, middle depth of the same whales, sorted by their range on straight paths:',', '.join(f'{a}-{b} m {np.nanmedian(z[(r>=a)&(r<b)]):.0f} m ({((r>=a)&(r<b)).sum()} whales)' for a,b in ((0,1000),(1000,2000),(2000,3000),(3000,4000))))
    MA=score.minutes(X); far=[[x<=3500 for x in d['far']] for d in X]; MB=[score.minutes([{**b,'far':[0. if f else 9e9 for f in k]}])[0] for b,k in zip(Y,far)]
    for M,N in ((MA,MB),(MB,MA)):
        for p,q in zip(M,N):
            for x,y in zip(p,q): x[~np.isfinite(y)]=np.nan
    for t,D,M in (('straight paths, ',X,MA),('bent paths, same whales and minutes, ',[{**a,'far':b['far']} for a,b in zip(X,Y)],MB)):
        o=score.shared(D,mins=M); g=np.isfinite(o['met']); w=np.ones(o['n']); final.say(t+'depth, same minute',o['real'],o['day'],w); [final.say(t+'depth, '+m,o[m],o['day'][g],w[g]) for m in ('strangers','less')]
def theirs(E,Z,label):
    o=score.shared(E,mins=Z); g=np.isfinite(o['met']); w=np.ones(o['n']); [final.say(label+'depth, '+n,o[m],o['day'],w) for n,m in (('same minute','real'),('range removed','free'))]; page_way(E,label,Z); [final.say(label+'depth, '+m,o[m],o['day'][g],w[g]) for m in ('strangers','less')]
def days():
    head('After the first score: without the days marked `other` in #2986 by @lemonleks')
    for s in ('base','guide'):
        D=tables.load('tables/'+s); m=[d['date'][3:] in OTHER for d in D]; print('\n'+s+':',len({d['date'] for d,k in zip(D,m) if k}),'marked dates with whales,',sum(m),'recordings'); E=[d for d,k in zip(D,m) if not k]; O=[d for d,k in zip(D,m) if k]; R=score.rows(D); print('  pair-minutes on marked days',sum(m[r[0]] for r in R),'of',len(R)); R,G=final.rank(E,s+' without, ',parts=('real','less')); 
        for h in (A,C): final.random_courses(E,R,h,G[h]['real']['value'])
        depth(E,s+' without, '); page_way(E,s+' without, '); final.rank(O,s+' only the marked days, ',(A,C),parts=('real',))
    import published; print('\nthe published positions of this site'); Q=[(d,z) for d,z in zip(*published.load()) if d['station']=='ble']; date=lambda d:d['name'].split('T')[0][-8:]; R=score.rows([d for d,_ in Q]); print('  pair-minutes on marked days',sum(date(Q[r[0]][0]) in OTHER for r in R),'of',len(R)); E,Z=zip(*[(d,z) for d,z in Q if date(d) not in OTHER]); final.rank(E,'published without, ',parts=('real','strangers','less')); theirs(E,Z,'published without, ')
def same():
    head('Our whales beside those of the published tables'); import match,swap,runpy; sys.argv=['match.py','tables/base']; runpy.run_path('match.py',run_name='__main__'); print('\nthe same pair-minutes, their places or ours'); swap.main('tables/base'); head('Pairs that both programs have, and pairs only we have (after the first score)'); sys.argv=['only.py','tables/base']; runpy.run_path('only.py',run_name='__main__'); D=tables.load('tables/base'); E=[{**d,'apart':d['apart']&np.outer(d['rule'],d['rule'])} for d in D]; head(f"Only our whales that keep the author's entry rule, {sum(int(d['rule'].sum()) for d in D)} (after the first score)"); final.rank(E,'their entry rule, ',(A,C),parts=('real','less')); depth(E,'their entry rule, '); head('The published tables by our score program'); runpy.run_path('published.py',run_name='__main__'); import published; E,Z=zip(*[(d,z) for d,z in zip(*published.load()) if d['station']=='ble']); print('Blake Escarpment alone, with widened intervals'); final.rank(E,'published, ',parts=('real','strangers','less')); theirs(E,Z,'published, ')
def alike():
    head('After the first score: every day alike, and without the three heaviest days, on the published positions and on ours'); import alike as a; a.main('tables/base')
def two():
    head('The same whales from two landers, 28 October to 16 November 2019; AMAR705 with array and upright of the scored season'); T=pd.read_csv('tables/two-landers.csv')
    for u,w in T.groupby('upright_AMAR384',sort=False):
        for hi in (2500,4000):
            x=w[w.range_705<hi]; dz=x.depth_384-x.depth_705; dr=x.range_384_moved-x.range_705; print(f'upright of AMAR384 by {u}, within {hi} m: {len(x)} whales on {x.date.nunique()} days; places apart: middle {x.place_apart.median():.0f} m, 90% within {x.place_apart.quantile(.9):.0f} m; range: middle {dr.median():+.0f} m, half within {dr.abs().median():.0f} m; depth: middle {dz.median():+.0f} m, half within {dz.abs().median():.0f} m, over 100 m apart {np.mean(dz.abs()>100):.0%}, r {np.corrcoef(x.depth_384,x.depth_705)[0,1]:.2f}')
            y=x[x.date<20191105]; print(f'    of these to 4 November, before AMAR384 moved again: {len(y)} whales on {y.date.nunique()} days; places apart: middle {y.place_apart.median():.0f} m; depth: half within {(y.depth_384-y.depth_705).abs().median():.0f} m')
def h900():
    head('After the first score: AMAR705 at 900 m, as in NOAA\'s record, instead of 868 m. Every row of the plan, 868 m | 900 m'); import subprocess,tempfile; t=os.path.join(tempfile.mkdtemp(),'r.json'); O=[]
    for m,s in ((868,'base'),(900,'h900')):
        D=tables.load('tables/'+s); z=np.array([np.nanmedian(w[:,4]) for d in D for w in d['W']]); r=np.array([x for d in D for x in d['far']]); print(f"{m} m: {len(D)} recordings, {len(z)} whales, {len(pd.read_csv(f'tables/{s}/pairs.csv'))} pairs; middle range {np.median(r):.0f} m, middle depth {np.median(z):.0f} m; deeper than 800 m {(z>800).sum()}, 868 m {(z>868).sum()}, 900 m {(z>900).sum()}")
        subprocess.run([sys.executable,'final.py','tables/'+s,t],check=True,stdout=subprocess.DEVNULL); O.append(json.load(open(t)))
    a,b=O; sure=lambda v,l,h: v.get(l,0)*v.get(h,0)>0; w=lambda v: f"p {v['p']:.4f}" if 'p' in v else f"{v['value']:+.3f} ({v['lo']:+.3f}, {v['hi']:+.3f})"+(f" widened ({v['wlo']:+.3f}, {v['whi']:+.3f})" if 'wlo' in v else ''); c=[[],[]]; far=0
    for k in a:
        if not isinstance(a[k],dict) or not ('p' in a[k] or 'value' in a[k]): continue
        n=[i for i,(l,h) in enumerate((('lo','hi'),('wlo','whi'))) if sure(a[k],l,h)!=sure(b[k],l,h)]; [c[i].append(k) for i in n]; print(f'{k:82s} {w(a[k])} | {w(b[k])}'+('  <- '+' and '.join(('interval','widened interval')[i] for i in n)+(' now clear of 0' if sure(b[k],'wlo','whi') or n==[0] and sure(b[k],'lo','hi') else ' now holds 0') if n else ''))
        if 'value' in a[k]: far=max(far,abs(a[k]['value']-b[k]['value']))
    print(f'largest move of a value {far:.3f}; plain intervals that change between holding 0 and not: {len(c[0])}; widened: {len(c[1])}')
def draws():
    head('How far the ends of the intervals move with other draws: 20 seeds of 4,000, and one of 400,000; widened: 20 seeds for the draws and for the widening')
    for t,D in (('',tables.load('tables/base')),('without the marked days, ',[d for d in tables.load('tables/base') if d['date'][3:] not in OTHER])):
        R=score.rows(D); S={}
        for h in (A,C): o=score.rank(D,h,R); S[h+': real']=(o['day'],o['w']*o['cos'],o['w']); S[h+': less']=(o['day'],o['w']*(o['cos']-o['met']),o['w'])
        o=score.shared(D); g=np.isfinite(o['met']); w=np.ones(o['n']); S['depth, same minute']=(o['day'],o['x'],w); S['depth, less']=(o['day'][g],(o['x']-o['met'])[g],w[g])
        for k,(d,s,w) in S.items():
            b=[score.boot(d,s,w,seed=i) for i in range(20)]; q=np.array([(x['lo'],x['hi']) for x in b]); z=score.boot(d,s,w,B=400000,seed=99); m=np.bincount(np.unique(d,return_inverse=True)[1],w); f=[widen.factor(m,seed=i) for i in range(20)]; v=np.array([(x['value']-c*(x['value']-x['lo']),x['value']+c*(x['hi']-x['value'])) for x,c in zip(b,f)])
            print(f'{t+k:66s} low end {q[:,0].min():+.3f} to {q[:,0].max():+.3f}, high end {q[:,1].min():+.3f} to {q[:,1].max():+.3f}; 400,000 draws ({z["lo"]:+.3f}, {z["hi"]:+.3f}); widened x{min(f):.2f} to {max(f):.2f}: low end {v[:,0].min():+.3f} to {v[:,0].max():+.3f}, high end {v[:,1].min():+.3f} to {v[:,1].max():+.3f}',flush=True)
if __name__=='__main__':
    P=dict(score=one,course=plain,other=other,days=days,same=same,alike=alike,two=two,h900=h900,draws=draws); a=sys.argv[1:]
    for k in (a or P): P[k]()
