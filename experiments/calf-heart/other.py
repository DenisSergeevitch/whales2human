"""not part of the vote: the same count with each threshold moved. One tag at a time"""
import sys,io; import heart; from heart import *
t=sys.argv[1]; heart.NSH=199
cache={}; L0=heart.load
def L(f):
    if f not in cache: a,p,R=L0(f); e=envelope(a); cache[f]=(e,depth(p,len(e)),R)
    return cache[f]
heart.load=lambda f:(f,f,L(f)[2]); heart.envelope=lambda f:L(f)[0]; heart.depth=lambda f,n:L(f)[1]
for name,kw in (('as planned',{}),('stiller .9',dict(STILL=.9)),('less still 1.6',dict(STILL=1.6)),('peak .25',dict(TALL=.25)),('peak .40',dict(TALL=.40)),('20 s',dict(WIN=20,STEP=20)),('40 s',dict(WIN=40,STEP=40)),('deeper 40 counts',dict(DEEP=40))):
    old={k:getattr(heart,k) for k in kw}; [setattr(heart,k,v) for k,v in kw.items()]; heart.is_heart=lambda h,l: h>=heart.TALL and heart.HEART[0]<=l<=heart.HEART[1]
    r=heart.run(sys.argv[2],t); ok=r['windows']>=10; v='cannot vote' if not ok else 'yes' if r['beating']>=.25*r['windows'] and r['p']<=.01 and r['spread']<=.25 else 'no'
    print('%-8s %-17s %3d of %3d windows, dealt %.1f, %s a minute, spread %s: %s'%(t,name,r.get('beating',0),r['windows'],r.get('dealt_mean',0),r.get('per_minute'),r.get('spread'),v)); [setattr(heart,k,v2) for k,v2 in old.items()]
