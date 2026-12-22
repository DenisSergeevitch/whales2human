"""Rebuild return-layer tests by buzz predecessor and UTC lookups."""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import sys

import numpy as np
import pandas as pd
import rdata

DIGESTS = [
    '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d',
    '2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5',
    '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb']
CLOCK = dict(zip(['182a','182b','186a','186b'],[60953,62236,61431,83338]))


def load(paths):
    for file,pin in zip(paths,DIGESTS,strict=True):
        assert sha256(Path(file).read_bytes()).hexdigest() == pin
    trains = pd.read_csv(paths[0],index_col=0,dtype=str)
    with ZipFile(paths[1]) as archive:
        depths = pd.read_csv(archive.open('IsojunnoMiller_2018_btab.csv'),dtype=str)
    mt = rdata.read_rda(paths[2])['mtab']
    keep = ['sw17_'+k for k in CLOCK]
    trains = trains[trains.ind.isin(keep)].copy()
    depths = depths[depths.ind.isin(keep)].copy()
    for frame in trains,depths:
        frame['ms'] = frame.sfromtot.map(lambda v: round(Decimal(v)*1000))
    df = trains
    df['row'] = df.index.astype(int)
    df['width'] = df.duration.map(lambda v: round(Decimal(v)*1000))
    df = df[df.width>0].drop_duplicates(['ind','ms']).sort_values(['ind','ms'])
    df = df.merge(depths[['ind','ms','depth_mean']],how='left',on=['ind','ms'],validate='1:1')
    for name in ['depth_first','pitch_first','depth_last','depth_mean','Lat_whale','Lon_whale']:
        df[name] = df[name].astype(float)
    return df,mt


def duration(a,b):
    lat,lon = np.deg2rad([[a.Lat_whale,b.Lat_whale],[a.Lon_whale,b.Lon_whale]])
    unit = np.vstack([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)])
    arc = 2*np.arcsin(np.linalg.norm(unit[:,1]-unit[:,0])/2)
    return np.hypot(arc*6371000,a.depth_mean-b.depth_first)/1500


def opportunities(source,day,offset,extra):
    rows,minute = source
    if day=='182':
        start,end,on,delay,date = 62236,108052,89640,30,'2017-07-01'
    else:
        start,end,on,delay,date = 83338,128792,117120,38,'2017-07-05'
    base = pd.Timestamp(date,tz="UTC").timestamp()
    table = {}
    grid = {}
    cases = []
    screen = []
    for k in [day+'a',day+'b']:
        change = offset if k.endswith('b') else 0
        e = rows[rows.ind=='sw17_'+k].copy()
        e['begin'] = e.ms + (CLOCK[k]+change)*1000
        e['stop'] = e.begin + e.width
        assert np.all(e.stop.to_numpy()[:-1] <= e.begin.to_numpy()[1:])
        table[k] = list(e.itertuples())
        h = minute[minute.Tag_ID=='sw17_'+k]
        g = np.rint((h.Start_UTC.to_numpy(float)-base+change)*1000).astype(int)
        grid[k] = dict(zip(g,h.depth_first.to_numpy(float,na_value=np.nan)))
    for b,a in ((day+'a',day+'b'),(day+'b',day+'a')):
        track = table[b]
        buzz = [i for i,x in enumerate(track) if x.label=='BUZZ' and x.begin>=start*1000]
        candidates = [x for x in table[a] if x.label=='BUZZ']
        for j in range(1,len(buzz)):
            k = buzz[j]
            if k+1>=len(track) or track[k+1].label!='RC':
                continue
            u,v,r = track[buzz[j-1]],track[k],track[k+1]
            t = r.begin
            if t+180000>end*1000 or not abs(v.depth_mean-u.depth_mean)>=50:
                continue
            if offset==extra==0:
                # Descriptive recount of the preliminary histories only.
                pool = [x for x in reversed(candidates) if delay*1000<=t-x.stop<=180000]
                y = next((x for x in pool if np.isfinite(x.depth_mean)),None)
                if y is not None:
                    ahead = [track[i] for i in buzz if t<track[i].begin<=t+180000]
                    outcome = 3
                    if ahead:
                        f = ahead[0].depth_mean
                        outcome = (4 if np.isnan(f) else 0 if abs(f-u.depth_mean)<=20 else
                                   1 if abs(f-v.depth_mean)<=20 else 2)
                    screen.append([int(y.depth_mean>=500),int(y.row!=pool[0].row),
                                   *np.eye(5,dtype=int)[outcome],
                                   *np.isnan([r.depth_first,r.pitch_first,v.depth_last]).astype(int)])
            upto = t-(delay+extra)*1000
            tick = next((w for w in grid[a] if 0<=upto-w<60000),None)
            if tick is None or tick-60000 not in grid[a]:
                continue
            z = grid[a][tick]
            pause = (t-v.stop)/1000
            features = np.array([u.depth_mean/500,v.depth_mean/500,np.sign(v.depth_mean-u.depth_mean),
                         r.depth_first/500,r.pitch_first,min(1,pause/180),
                         (r.depth_first-v.depth_last)/max(1,pause),
                         z/500,(z-grid[a][tick-60000])/100,float(t>=1000*on)])
            if not np.isfinite(features).all():
                continue
            event = next((x for x in reversed(candidates) if t-180000<=x.stop<=upto),None)
            cue,seconds,flight,key = 'none',np.nan,np.nan,0
            if event:
                cue = 'deep' if event.depth_mean>=500 else 'shallow' if event.depth_mean<500 else 'unknown'
                seconds,flight,key = (t-event.stop)/1000,duration(event,r),event.row
            label,placebo,future = 3,0,0
            if j+1<len(buzz):
                w = track[buzz[j+1]]
                if w.begin<=t+180000:
                    future = w.row
                    old = u.depth_mean
                    last = v.depth_mean
                    f = w.depth_mean
                    fake = old-50*np.sign(last-old)
                    label = next((i for i,p in enumerate([old,last]) if p-20<=f<=p+20),
                                 2 if np.isfinite(f) else 4)
                    placebo = int(fake-20<=f<=fake+20)
            cases.append(dict(b=b,t=t,old=u.depth_mean,last=v.depth_mean,z=z,cue=cue,
                        labels=label,false=placebo,lead=seconds,flight=flight,
                        keys=(u.row,v.row,r.row,key,future),early=t<(on-180)*1000,x=features))
    if screen:
        print('screen',day,len(screen),*np.sum(screen,axis=0))
    return cases


def show(v):
    return f"{v:.8f}"


def score(rows,train,mode,pair):
    train_design = np.stack([r['x'] for r in train])
    train_targets = np.eye(5)[[r['labels'] for r in train]]
    controls = [r for r in rows if r['cue']=='none']
    marked = [r for r in rows if r['cue'] in {'deep','shallow'}]
    print('support',mode,pair,len(train),len(rows),len(marked),len(controls),len(rows)-len(controls)-len(marked))
    print('controls',mode,pair,*np.bincount([r['labels'] for r in controls],minlength=5))
    print('pooled',mode,pair,*np.bincount([r['labels'] for r in rows],minlength=5))
    for r in marked:
        costs = np.abs(r['x']-train_design)
        ix = np.argsort(costs.sum(axis=1),kind='stable')[:10]
        ib = np.argsort(costs[:,:7].sum(axis=1),kind='stable')[:10]
        shared = (1+train_targets[ix].sum(axis=0))/15
        baseline = (1+train_targets[ib].sum(axis=0))/15
        move = np.array([1,-1,0,0,0])*.05
        predictions = np.stack([shared+move,shared,baseline,shared-move])
        r['errors'] = ((np.eye(5)[r['labels']]-predictions)**2).sum(axis=1)
        r['raw'],r['matches'] = {},{}
        candidates = []
        for y in controls:
            if y['x'][2]!=r['x'][2]:
                continue
            width = max(abs(r['old']-y['old']),abs(r['last']-y['last']))
            distance = np.linalg.norm(y['x']-r['x'],ord=1)
            candidates.append((width,abs(y['z']-r['z']),distance,y))
        for d in (25,50,100):
            r['raw'][d] = any(x[0]<=d for x in candidates)
            matches = [q for q in candidates if q[0]<=d and q[1]<=100]
            r['matches'][d] = min(matches,key=lambda x:x[2])[-1] if matches else None
        y = r['matches'][25]
        if '--cases' in sys.argv:
            print('case',mode,pair,r['b'],r['t'],*r['keys'],r['cue'],r['labels'],r['false'],
                  show(r['lead']),show(r['flight']),y['keys'][2] if y else 0,*map(show,predictions.ravel()))
    out = []
    for group,subset in [('deep',[r for r in marked if r['cue']=='deep']),('all',marked)]:
        print('travel',mode,pair,group,len(subset),sum(r['flight']<=r['lead'] for r in subset),
              sum(np.isnan(r['flight']) for r in subset))
        for width in (25,50,100):
            ok = [r for r in subset if r['matches'][width]]
            comp = [r['matches'][width] for r in ok]
            def stat(rows):
                return np.mean([(r['labels']==0,r['false']) for r in rows],axis=0)
            result = list(map(show,stat(ok)-stat(comp))) if ok else ['-','-']
            print('match',mode,pair,group,width,sum(r['raw'][width] for r in subset),len(ok),
                  len(set(y['keys'][2] for y in comp)),*result)
        kept = []
        for r in subset:
            if not any(r['b']==v['b'] and 0<=r['t']-v['t']<180000 for v in kept):
                kept.append(r)
        for name,selected in [('full',subset),('before',[r for r in subset if r['early']]),('spaced',kept)]:
            if selected:
                loss = np.mean([r['errors'] for r in selected],axis=0)
                gain = loss[1]-loss[0]
                counts = np.bincount([r['labels'] for r in selected],minlength=5)
                print('loss',mode,pair,group,name,len(selected),*counts,*map(show,loss),show(gain))
            else:
                gain = np.nan
                print('loss',mode,pair,group,name,0)
            if name=='full':
                out.append(gain)
    return out


if __name__=='__main__':
    data = load(sys.argv[1:4])
    for mode,offset,extra in [('base',0,0),('minus',-2,0),('plus',2,0),('late',0,30)]:
        a,b = [opportunities(data,k,offset,extra) for k in ['182','186']]
        m = np.mean([score(a,b,mode,'182'),score(b,a,mode,'186')],axis=0)
        print('pair-mean',mode,*(show(v) if np.isfinite(v) else '-' for v in m))
