"""Second program: questions 1 to 5 and test C from its own measurements"""
import os
import json,collections,datetime,numpy as np
S=os.environ['TICKS'].rstrip('/')+'/second/'
V=json.load(open(S+'measured-virginia.json')); L=json.load(open(S+'measured-listed.json')); O=json.load(open(S+'measured-pilot.json')); N=json.load(open(S+'measured-north.json')); SP=json.load(open(S+'measured-sperm.json'))
for r in V+L+O+N+SP: r['day']=r['recorder']+r['recording'][:8]; r['ms']=r['a_spacing'] if r['a_clear'] else r['b_spacing']; r['fms']=r.get('firsta_spacing') if r.get('firsta_clear') else r.get('firstb_spacing')
vote=[r for r in V if r['role']=='slow' and r['interval']<=2.0]; rest=[r for r in V if r['role']=='slow' and r['interval']>2.0]; vm={r['mate'] for r in vote}
use=[r for r in V if r['role']=='usual']; umine=[r for r in use if r['mate'] in vm]; urest=[r for r in use if r['mate'] not in vm]
def cnt(q,k): return f"{sum(bool(r[k]) for r in q)} of {len(q)} ({np.mean([bool(r[k]) for r in q]):.0%}), {len({r['day'] for r in q})} days"
def draws(q,k,rng,n=4000,days=None):
    d=days or sorted({r['day'] for r in q}); at={x:i for i,x in enumerate(d)}; a=np.zeros((len(d),2))
    for r in q: a[at[r['day']]]+=(bool(r[k]),1)
    return a
def boot(s,u,o,k='clear',pool=True,n=4000,seed=2,fixed=None):
    rng=np.random.default_rng(seed)
    if pool:
        d=sorted({r['day'] for r in s+u}); A=draws(s,k,rng,days=d); B=draws(u,k,rng,days=d); w=rng.multinomial(len(d),np.ones(len(d))/len(d),n); a=w@A; b=w@B
    else:
        A=draws(s,k,rng); B=draws(u,k,rng); a=rng.multinomial(len(A),np.ones(len(A))/len(A),n)@A; b=rng.multinomial(len(B),np.ones(len(B))/len(B),n)@B
    C=draws(o,k,rng); c=rng.multinomial(len(C),np.ones(len(C))/len(C),n)@C
    sh=lambda x:x[:,0]/np.maximum(x[:,1],1)
    f=np.full(n,fixed) if fixed is not None else sh(c); ss,uu=sh(a),sh(b); good=uu>f; v=np.where(good,(ss-f)/np.where(good,uu-f,1),np.nan); m=lambda q:np.mean([bool(r[k]) for r in q])
    of=fixed if fixed is not None else m(o); p=(m(s)-of)/(m(u)-of) if m(u)!=of else np.nan
    lo,hi=np.nanpercentile(v,[2.5,97.5]); nogood=1-good.mean()
    verdict='undecided (usual no clearer)' if nogood>.025 else 'sperm whales make most' if lo>.5 else 'somebody else' if hi<.5 else 'undecided'
    return p,lo,hi,nogood,verdict
say=lambda x:f"{x[0]:.2f} ({x[1]:.2f} to {x[2]:.2f}), usual not clearer in {x[3]:.1%}: {x[4]}"
print('== clear pulses'); 
for n,q in (('slow 1.5-2.0, vote',vote),('slow 2-3',rest),('usual of the vote',umine),('usual of 2-3',urest),('usual, all',use),('listed',L),('pilot days',O),('north slow',[r for r in N if r['role']=='slow']),('north usual',[r for r in N if r['role']=='usual']),('sperm days',SP)):
    print(f"{n:22s} clear {cnt(q,'clear')}; band 1.8 {sum(r['a_clear'] for r in q)}, 0.6 {sum(r['b_clear'] for r in q)}; both halves in time agree {sum(r['clear'] and (r['a_intime'] if r['a_clear'] else r['b_intime']) for r in q)}; spacing under 2.2 ms {sum(r['clear'] and r['ms']<2.2 for r in q)}; double {cnt(q,'t_double')}; machine {sum(r['machine'] for r in q)}; halfway >2 dB {sum(r['halfway']>2 for r in q)}")
    c=[r['ms'] for r in q if r['clear']]; d=[r['t_delay'] for r in q if r['t_double']]
    print(' '*23+f"spacing of clear ones 10/50/90%: {np.percentile(c,[10,50,90]).round(2)}"+(f"; delay of double ones {np.percentile(d,[0,10,50,90,100]).round(2)}" if d else '')+f"; not double {sum(not r['t_double'] for r in q)}, of them clear {sum(r['clear'] and not r['t_double'] for r in q)}")
print('usual measured on the first clicks instead of evenly spread ones:',sum(r['firstclear'] for r in umine if 'firstclear' in r)+sum(r['clear'] for r in umine if 'firstclear' not in r),'of',len(umine))
print('== question 1'); base=dict(s=vote,u=umine,o=O)
print('planned, Virginia days drawn together',say(boot(**base))); print('slow and usual days drawn apart',say(boot(**base,pool=False))); print('all usual trains',say(boot(vote,use,O)))
m=collections.Counter(r['day'] for r in vote+umine).most_common(1)[0]; print('without the day with most trains',m,say(boot([r for r in vote if r['day']!=m[0]],[r for r in umine if r['day']!=m[0]],O)))
hold=[f for f in np.arange(0,.9,.01) if boot(vote,umine,O,fixed=f)[1]>.5 and boot(vote,umine,O,fixed=f)[3]<=.025]; print('verdict holds up to a false rate of',max(hold) if hold else None)
print('without double trains, everywhere',say(boot([r for r in vote if not r['t_double']],[r for r in umine if not r['t_double']],O)),'slow left',sum(not r['t_double'] for r in vote))
for r in V: r['sperm_like']=r['clear'] and not r['t_double']
for r in O: r['sperm_like']=r['clear'] and not r['t_double']
print('double counted as not clear',say(boot(vote,umine,O,k='sperm_like')))
print('== question 2'); rng=np.random.default_rng(2)
def ratio(s,u):
    d=sorted({r['day'] for r in s+u}); a={x:[r['ms'] for r in s if r['day']==x and r['clear']] for x in d}; b={x:[r['ms'] for r in u if r['day']==x and r['clear']] for x in d}; R=[]
    for _ in range(4000):
        w=[d[i] for i in rng.integers(len(d),size=len(d))]; p=[y for x in w for y in a[x]]; q=[y for x in w for y in b[x]]
        if p and q: R.append(np.median(p)/np.median(q))
    return np.median(sum(a.values(),[]))/np.median(sum(b.values(),[])),*np.percentile(R,[2.5,97.5])
print('ratio of middle spacings slow/usual %.2f (%.2f to %.2f)'%ratio(vote,umine)); 
print('== question 3, halfway'); print('vote',sum(r['halfway']>2 for r in vote),'of',len(vote),'median dB',np.median([r['halfway'] for r in vote]).round(2),'if every second taken out',sum(r['halfway_taken']>2 for r in vote))
print('== question 4'); 
for n,q in (('vote',vote),('2-3',rest)):
    a=[[p for p in r['paces'] if p] for r in q]; print(n,'a half minute under 1.4 s:',sum(min(p)<1.4 for p in a if p),'of',len(q),'; faster at the end than at the start',sum(p[-1]<p[0] for p in a if len(p)>1),'of',sum(len(p)>1 for p in a),'; by more than 10%',sum(p[-1]<.9*p[0] for p in a if len(p)>1),'slower by more than 10%',sum(p[-1]>1.1*p[0] for p in a if len(p)>1))
print('== machines'); 
for r in V+L: 
    if r['machine'] or r['beat']<12 or r['uneven']<1: print({k:r[k] for k in ('role','recorder','recording','interval','uneven','run','beat','machine','clear','t_double','level','khz','loud')})
print('== test C')
def share(q,k='t_double',seed=5):
    A=draws(q,k,None); rng=np.random.default_rng(seed); w=rng.multinomial(len(A),np.ones(len(A))/len(A),4000)@A; return A[:,0].sum()/A[:,1].sum(),*np.percentile(w[:,0]/w[:,1],[2.5,97.5])
def testC(q,k='t_double',d='t_delay'):
    s=share(q,k); y=[r[d] for r in q if r[k]]; lo,hi=np.percentile(y,[10,90]) if y else (0,0); rec=collections.Counter(r['recorder'] for r in q if r[k]); yr=collections.Counter(r['recording'][:4] for r in q if r[k])
    v='one kind of double click makes most' if s[1]>.5 and hi-lo<=1 and len(rec)>1 else 'most are no double clicks' if s[2]<.5 else 'open'
    return f"{sum(r[k] for r in q)} of {len(q)}, {s[0]:.2f} ({s[1]:.2f} to {s[2]:.2f}); middle 80% of delays {lo:.2f} to {hi:.2f} = {hi-lo:.2f} ms; {dict(rec)} {dict(yr)}: {v}"
print('vote',testC(vote)); print('vote, energy pooled over clicks',testC(vote,'t_pooleddouble','t_pooleddelay')); print('2-3',testC(rest)); print('listed',testC(L)); print('usual',testC(use)); print('without days before 2020',testC([r for r in vote if r['recording']>='2020']))
for n,q in (('2018-510',[r for r in vote if r['recorder']=='VAC2018-510']),('2019-510',[r for r in vote if r['recorder']=='VAC2019-510'])): print(n,sum(r['t_double'] for r in q),'of',len(q),'delays',np.percentile([r['t_delay'] for r in q if r['t_double']],[10,50,90]).round(2))
print('second beat, highest: vote',np.percentile([r['t_second'] for r in vote],[0,10,50,90,100]).round(2),'usual',np.percentile([r['t_second'] for r in use],[50,90,99,100]).round(2),'controls',round(max(r['t_second'] for r in O+N+SP),3))
q=[r for r in vote if not r['t_double']]; print('vote not double:',[(r['recording'][:8],round(r['t_second'],2),round(r['t_third'],2),round(r['t_delay'],2),r['clear'],round(r['loud'],1),r['khz']) for r in q])
print('usual double:',[(r['recorder'],r['recording'],r['interval'],round(r['t_second'],2),round(r['t_delay'],2)) for r in use if r['t_double']])
json.dump([{k:r[k] for k in r if k!='paces'} for r in V],open(S+'mine-virginia.json','w'))
