"""Audit T-2158's clock on published depth scores and a separate T-3834 roster."""
from collections import defaultdict
from math import cos, radians, isfinite, sqrt
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from links import read, numerical, connect, eligible, separation, HEAVY


def opposite(a,b):
    sep=separation(a['bearing'],b['bearing'])
    c=np.cos(np.radians(a['bearing']-b['bearing']))
    return (sep>=15 and abs(c)>.5 and abs(a['course'])>.5 and
            abs(b['course'])>.5 and a['course']*b['course']*c<0)


def company(rows):
    result={}
    for i,a in enumerate(rows):
        if not a['depth'] or not abs(a['course'])>.5:
            continue
        x=float(a['depth'])
        no=a['not_with'].split()
        for j,b in enumerate(rows[:i]):
            gap=abs(a['hour']-b['hour'])
            if gap>1.5 or a['station']!=b['station'] or not b['depth']:
                continue
            same=a['recording']==b['recording']
            if same and b['whale'] in no:
                continue
            if not opposite(a,b):
                continue
            y=float(b['depth'])
            assert isfinite(x*y)
            def point(r):
                theta=radians(r['bearing'])
                return r['range']*complex(cos(theta),np.sin(theta))
            far=abs(point(a)-point(b))>=7200*max(gap,1/3)
            result[i,j]=(a['station_day'],b['stamp'][:8],x*y,far,same)
    return result


def group(rows):
    cells=defaultdict(list)
    for day,_,xy,*_ in rows:
        cells[day].append(xy)
    return {k:(sum(x)/sqrt(len(x)),sqrt(len(x)),len(x)) for k,x in cells.items()}


def stats(rows):
    cells=group(rows)
    days=sorted({k[-8:] for k in cells})
    d=len(days)
    if not d:
        return 0,0,0,*([float('nan')]*5)
    a=np.zeros((d,2))
    for k,(x,w,n) in cells.items():
        a[days.index(k[-8:])]+=(x,w)
    all_x,all_w=a.sum(axis=0)
    if d==1:
        return len(rows),1,len(cells),all_x/all_w,*([float('nan')]*4)
    z=np.random.default_rng(21583834).integers(d,size=(10000,d))
    p,q=a[z].sum(axis=1).T
    leave=(all_x-a[:,0])/(all_w-a[:,1])
    return len(rows),d,len(cells),all_x/all_w,*np.percentile(p/q,[2.5,97.5]),min(leave),max(leave)


def tidy(rows):
    return [r for r in rows if r[0][-8:] not in HEAVY and r[1] not in HEAVY]


def show(name,rows,dates=False):
    rows=list(rows)
    print(name,'crossing midnight',sum(r[0][-8:]!=r[1] for r in rows))
    for label,part in [('all',rows),('omit',tidy(rows))]:
        print('  %4s %4d pairs %2d dates %2d station-days %+.5f [%+.5f,%+.5f] omit-one [%+.5f,%+.5f]'%(
            label,*stats(part)))
    if dates:
        for k,(s,w,n) in sorted(group(rows).items()):
            print('    ',k,n,'%+.6f'%(s/w))


def baseline(old,rows):
    raw=company(old)
    far=[p for p in raw.values() if p[3]]
    print('old test',len(raw),'far',len(far),'without heavy (published assignment)',
          sum(z[0][-8:] not in HEAVY for z in far),'estimate %.6f'%stats(far)[3])
    assert (len(raw),len(far),round(stats(far)[3],2),sum(z[0][-8:] not in HEAVY for z in far))==(512,51,1.37,10)
    t=company(rows)
    assert (len(t),round(stats(t.values())[3],2),sum(z[3] for z in t.values()))==(977,.54,99)
    print('corrected pairs lost under folded cosine',sum(abs(cos(radians(separation(rows[i]['bearing'],rows[j]['bearing']))))<=.5 for i,j in t))
    show('corrected company',t.values())
    show('old far rule on corrected company',[z for z in t.values() if z[3]])
    show('same file on corrected company',[z for z in t.values() if z[4]])
    return t


def native(ends,pairs):
    # The independent roster uses neither company course nor company depth.
    for dep in sorted({a['dep'] for a in ends}):
        part=[a for a in ends if a['dep']==dep]
        speed=np.array([a['speed'] for a in part])
        s=np.sqrt(np.nanmean(speed**2)) if np.isfinite(speed).sum()>=20 else np.nan
        r=np.array([a['range'] for a in part])/1000
        bearing=np.radians([a['bearing'] for a in part])
        X=np.column_stack([np.ones(len(r)),r,r**2,np.cos(bearing),np.sin(bearing)])
        y=np.array([float(a['depth']) for a in part])
        e=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
        for row,v,z in zip(part,speed/s,e/e.std()):
            row['course'],row['z']=v,z
    result={}
    for key,(i,j,sure,_,_) in pairs.items():
        a,b=ends[i],ends[j]
        if sure and opposite(a,b):
            result[key]=(b['dep'][:3]+b['stamp'][:8],a['stamp'][:8],a['z']*b['z'])
    return result


def audit(t,rows,ends,link,single,pairs):
    parts=defaultdict(list)
    linked={}
    for (i,j),obs in t.items():
        if i not in link or j not in link:
            parts['missing'].append(obs)
            continue
        key=tuple(sorted((link[i],link[j])))
        assert key not in linked
        linked[key]=obs
        if key not in pairs:
            parts['other gap'].append(obs)
            continue
        a,b,sure,hard,wait=pairs[key]
        parts['eligible gap'].append(obs)
        if hard:
            parts['bearing'].append(obs)
        if sure:
            parts['sure'].append(obs)
            if single.get(i)==link[i] and single.get(j)==link[j]:
                parts['unique angle'].append(obs)
    names=['missing','other gap','eligible gap','sure','unique angle','bearing']
    assert sum(len(parts[k]) for k in names[:3])==len(t)
    print('pair flow: name, pairs, also old far, also same file, retained after omission')
    for k in names:
        z=parts[k]
        print(k,len(z),sum(o[3] for o in z),sum(o[4] for o in z),len(tidy(z)))
    for name in ('sure','unique angle','bearing'):
        show(name,parts[name],name=='sure')
    if any(a[-8:]!=b for a,b,*_ in parts['sure']):
        show('sure within date',[z for z in parts['sure'] if z[0][-8:]==z[1]])
    show('intersection with old far',[z for z in parts['sure'] if z[3]])
    n=native(ends,pairs)
    show('T-3834 native roster',n.values(),True)
    # Post hoc review of the most influential date in the 50-pair comparison.
    rest=[r for r in tidy(n.values()) if '20191105' not in (r[0][-8:],r[1])]
    print('native omit 10-11 Sep 2018 and 5 Nov 2019: %d pairs %d dates %d station-days '
          '%+.5f [%+.5f,%+.5f]'%stats(rest)[:6])
    print('native that are linked company opposite pairs',len(set(n)&set(linked)))
    print('footnote only',all(stats(s)[1]>=2 and stats(s)[4]>0 for s in (parts['sure'],tidy(parts['sure']))))


if __name__=='__main__':
    old,rows,ends=numerical(*read())
    link,single=connect(rows,ends)
    pairs=eligible(ends)
    t=baseline(old,rows)
    audit(t,rows,ends,link,single,pairs)
