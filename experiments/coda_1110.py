"""Which side does B move toward when A's depth opposes B's earlier buzz depth?"""
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import permutations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import rdata

SOURCES = [
    ('S148M/Manuscript_mtab_etab.Rd','966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
    ('S160W/Supplementary_data.Rdata','aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8')]
DAYS = [
    ['05_199a 05_199b 05_199c','17_182a 17_182b','17_186a 17_186b'],
    ['19_241a 19_241b','19_244a 19_245a','19_255b 19_255c','19_259a 19_259b']]
CLOSING = {'17_182':'2017-07-01T22:18','17_186':'2017-07-06T04:12'}


class Track(NamedTuple):
    time: np.ndarray
    depth: np.ndarray
    flag: np.ndarray
    strokes: np.ndarray
    mask: np.ndarray
    row: np.ndarray


class Trial(NamedTuple):
    key: tuple  # B tag, B boundary row, A tag, A boundary row
    lead: int
    event: str
    cue: int
    decoy: int
    features: tuple


def read(folder,which):
    name,digest = SOURCES[which]
    path = folder/name
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError('Wrong version of '+name)
    data = rdata.read_rda(path)
    m = data['mtab']
    m['use'] = data['fitBool_baseline'] if which else m.Session=='Baseline'
    cols = ('datetime','BUZZ_pres','fluken') if which else ('Start_UTC','nBUZZ','fl_rate')
    groups = {}
    for group in DAYS[which]:
        tracks = {}
        for tag in group.split():
            g = m[m['ind' if which else 'Tag_ID']=='sw'+tag]
            z = g[[*cols,'depth_first','use']].to_numpy(dtype=float,na_value=np.nan)
            clock,buzz,stroke,depth,use = z.T
            # Tenths of seconds on the published UTC grid.
            times = np.rint(clock*10).astype(np.int64)
            assert max(abs(times-clock*10))<1e-4 and np.all(np.diff(times)==600)
            if tag[:-1] in CLOSING:
                stop = datetime.fromisoformat(CLOSING[tag[:-1]]).replace(tzinfo=UTC)
                use[times>=stop.timestamp()*10] = 0
            valid = np.isfinite(buzz)
            assert min(buzz[valid])>=0
            if which:
                assert set(buzz[valid])<={0,1}
            flags = np.where(valid,buzz>0,np.nan)
            tracks[tag] = Track(times,depth,flags,stroke,use==1,np.asarray(g.index,dtype=int))
            print('track',tag,len(g),int(sum(use==1)),
                  *(datetime.fromtimestamp(x/10,UTC).isoformat() for x in (times[0],times[-1])))
        groups[group.split()[0][3:6]] = tracks
    return groups


def covered(track,i):
    return (10<=i<len(track.time) and track.mask[i-10:i+1].all()
            and np.isfinite(track.depth[i-10:i+1]).all()
            and np.isfinite(track.flag[i-10:i]).all()
            and np.isfinite(track.strokes[i-10:i]).all())


def motion(track,i,s):
    changes = [s*(track.depth[i]-track.depth[i-k])/100 for k in (1,2,5)]
    return [*changes,track.strokes[i-1]/10,track.strokes[i-5:i].mean()/10]


def trials(tracks,shift=0):
    cases = []
    drop = Counter()
    offset = {name:10*shift if name==max(tracks) else 0 for name in tracks}
    for a,b in permutations(tracks,2):
        A,B = tracks[a],tracks[b]
        at,bt = A.time+offset[a],B.time+offset[b]
        for i,t in enumerate(bt):
            if not covered(B,i):
                drop['B_history'] += 1
                continue
            j = np.searchsorted(at,t-600,side='right')-1
            if not covered(A,j) or t-at[j]>=1200:
                drop['A_history_or_clock'] += 1
                continue
            z = B.depth[i]
            if min(z,A.depth[j])<100:
                drop['depth'] += 1
                continue
            k = next((v for v in range(i-1,i-11,-1)
                      if B.flag[v] and bt[v+1]<=at[j-1]),None)
            if k is None:
                drop['no_prior_B'] += 1
                continue
            own = B.depth[k:k+2].mean()-z
            donor = A.depth[j-1:j+1].mean()-z
            if own*donor>=0 or min(abs(own),abs(donor))<5:
                drop['no_conflict'] += 1
                continue
            if (i+2>=len(bt) or not B.mask[i+1:i+3].all()
                    or not np.isfinite(B.depth[i+1:i+3]).all()):
                drop['followup'] += 1
                continue
            s = 1 if donor>0 else -1
            lead = int(t-at[j])
            x = (z/500,s,abs(own)/100,(i-k-1)/10,*motion(B,i,s),
                 B.flag[i-1],B.flag[i-5:i].mean(),A.depth[j]/500,abs(donor)/100,
                 *motion(A,j,s),A.flag[j-6:j-1].mean(),lead/1200)
            assert len(x)==20
            side = next((s*(v-z) for v in B.depth[i+1:i+3] if abs(v-z)>=5),0)
            event = 'A' if side>0 else 'B' if side<0 else 'none'
            cases.append(Trial((b,int(B.row[i]),a,int(A.row[j])),lead,event,
                               int(A.flag[j-1]),int(A.flag[j-4]),x))
    cases.sort()
    if not shift:
        print('exclusions',min(tracks),dict(drop))
        assert len(cases)+sum(drop.values())==(len(tracks)-1)*sum(len(x.time) for x in tracks.values())
    return cases


def fit(train):
    groups = []
    for name,rows in train.items():
        assert len(rows)>=10
        x = np.array([r.features for r in rows])
        y = np.array([[r.event=='A',r.cue,r.decoy] for r in rows])
        groups.append((x,y))

    def predict(row):
        b,full = 0,np.zeros(3)
        for x,y in groups:
            # Rows already in the specified tag and source-line tie order.
            d = np.abs(x-row.features)
            i = np.argsort(d[:,:11].sum(1),kind='stable')[:10]
            j = np.argsort(d.sum(1),kind='stable')[:10]
            b += y[i,0].sum()
            full += y[j].sum(0)
        base,q,old = (1+full)/32
        def add(residual):
            return min(1,max(0,base+0.05*residual))
        return (add(row.cue-q),base,(1+b)/32,add(row.decoy-old))
    return predict


def tally(records):
    y = np.array([r.event=='A' for r,p in records])
    p = np.array([p for r,p in records])
    errors = (p-y[:,None])**2
    scores = errors.mean(0)
    return scores


def run(root):
    train = {k:trials(t) for k,t in read(root,0).items()}
    groups = read(root,1)
    estimate = fit(train)
    for name,v in train.items():
        counts('train',name,v)
    for shift in (0,-20,20):
        protocols = defaultdict(dict)
        for name,tracks in groups.items():
            data = [(r,estimate(r)) for r in trials(tracks,shift)]
            if shift:
                protocols['clock'+str(shift)][name] = data
                continue
            protocols['main'][name] = data
            protocols['not_toward'][name] = [(r,p) for r,p in data if r.features[4]<=0]
            kept,latest = [],{}
            for r,p in data:
                tag,i,*_ = r.key
                time, = tracks[tag].time[tracks[tag].row==i]
                if time-latest.get(tag,-1e20)>=1200:
                    latest[tag] = time
                    kept.append((r,p))
            protocols['spaced'][name] = kept
        for label,by_group in protocols.items():
            summary(label,by_group)


def counts(mode,k,rows):
    print('counts',mode,k,len(rows),sum(r.cue for r in rows),
          *[sum(r.event==v for r in rows) for v in ('A','B','none')],
          min(r.lead for r in rows)/10,max(r.lead for r in rows)/10)


def fmt(v):
    return ' '.join(f'{x:.8f}' for x in v)


def summary(mode,groups):
    scores = {}
    for k,records in groups.items():
        counts(mode,k,[r for r,p in records])
        score = tally(records)
        scores[k] = score
        print('loss',mode,k,fmt(score))
        for r,p in sorted(records):
            if '--all' in sys.argv or ('--cases' in sys.argv and mode=='main'):
                print('case',mode,k,*r.key,r.lead,r.event,r.cue,r.decoy,fmt(p))
    pooled = [mean(v) for v in zip(*scores.values())]
    print('equal',mode,fmt(pooled))
    for group in scores:
        a,*rest = [mean(v) for v in zip(*(x for k,x in scores.items() if k!=group))]
        print('omit',mode,group,fmt([x-a for x in rest]))


if __name__=='__main__':
    run(Path(sys.argv[1]))
