"""Single-mark attribution without early labels or selection on receiver B."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
import numpy as np


def delays(a, early):
    out = {}
    for key, times in a.items():
        v = repeat.votes(times, early)
        best = v.max()
        if best < 4 or 10*best < len(times)*7:
            continue
        tied = repeat.L[v == best]
        lag = tied[np.argmin(abs(tied))]
        if best-v[abs(repeat.L-lag) > 20].max() >= 2:
            out[key] = lag/1000
    return out


def evaluate(a, targets, streams, feature):
    templates = {}
    for k,t in a.items():
        v = np.stack([feature(x) for x in t])
        center = np.median(v,axis=0)
        templates[k] = center, 2*np.median(np.linalg.norm(v-center,axis=1))
    models = {n:delays(a,p[p < 10]) for n,p in streams.items()}
    for t,k in targets:
        x = feature(t)
        ranked = sorted((np.linalg.norm(x-m),j) for j,(m,_) in templates.items())
        for mask in ([False,True] if k in a else [False]):
            available = [(d,j) for d,j in ranked if not mask or j != k]
            if not available:
                continue
            distance,pick = available[0]
            accepted = pick if distance <= templates[pick][1] else None
            decisions = {'local':accepted}
            for name,model in models.items():
                usable = {j:d for j,d in model.items() if not mask or j != k}
                p = streams[name]
                for shift in (0,.5):
                    call = tag.choose(t+shift,usable,usable.values(),p)
                    if shift:
                        decisions[name+'_shift'] = call if call == accepted else None
                    else:
                        decisions[name+'_both'] = call if call == accepted else None
                        decisions[name+'_agree'] = call if call == pick else None
                        decisions[name+'_delay'] = call
            for method,y in decisions.items():
                yield method,mask,k in a,y is not None,y == k
    for name,m in models.items():
        yield name+'_seeds',False,len(a),len(m),0


def receiver(row,root,offset):
    from hashlib import sha256
    import soundfile as sf
    import id_crossmono_peaks as peaks
    import adeon_listener
    path = root/'dual-interior'/row['second']
    assert sha256(path.read_bytes()).hexdigest() == row['second_sha256']
    raw,fs = sf.read(path,dtype='float32')
    assert fs == 16000 and raw.shape[1] == 4
    return peaks.extract(raw[:,1].copy(),adeon_listener)[1]-offset


def run(src,root,extra=False):
    seen = set()
    manifest = lag/'id-lagtag-interior.csv' if extra else src/'id-twoarrays.csv'
    folder = root/('twoarrays-interior' if extra else 'twoarrays')
    with manifest.open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            split = 'transfer' if day in seen else 'screen'
            seen.add(day)
            offset = int(r['offset'])-51
            x = replay.series(folder,r['first'],0)
            y = replay.series(folder,r['second'],offset)
            if extra:
                split = 'interior'
                sparse = receiver(r,root,offset)
            else:
                _,sparse = tag.pools(root,r['second'],offset)
            for i,(a,b) in enumerate(zip(x,y)):
                seeds = {j:v[(v>=2)&(v<7)] for j,v in a.items()}
                seeds = {j:v for j,v in seeds.items() if len(v)>=5}
                if not seeds:
                    continue
                group = 'multi' if len(seeds)>1 else 'single'
                targets = [(t,j) for j,v in a.items() for t in v if 12.02 <= t < 16]
                streams = dict(sparse=sparse[(sparse>=20*i)&(sparse<20*i+20)]-20*i,
                               pooled=np.concatenate(list(b.values())) if b else np.array([]))
                def feature(t):
                    return gate.describe(r['first'],r['first_sha256'],t+20*i)[:12]
                counts = defaultdict(Counter)
                for name,mask,known,call,hit in evaluate(seeds,targets,streams,feature):
                    c = counts[name]
                    if name.endswith('_seeds'):
                        c['known'] += known
                        c['calls'] += call
                    elif mask:
                        c['masked'] += call
                    else:
                        c['known' if known else 'outside'] += 1
                        c['calls'] += call
                        c['correct'] += hit
                        c['outsider_calls'] += int(call and not known)
                yield split,group,day,stamp,i,counts


def summarize(rows):
    cols = 'known outside calls correct outsider_calls masked'.split()
    print('sample group day method files windows known outside calls correct outsider_calls masked')
    for split in ('transfer','screen','interior'):
        for group in ('multi','single'):
            part = [r for r in rows if r[:2] == (split,group)]
            days = sorted({r[2] for r in part})
            methods = sorted({name for r in part for name in r[-1]})
            for day in ['all'] + days + ['-'+d for d in days]:
                sub = [r for r in part if day in ('all',r[2]) or
                       (day.startswith('-') and r[2] != day[1:])]
                for method in methods:
                    c = Counter()
                    for r in sub:
                        c.update(r[-1][method])
                    print(split,group,day,method,len({r[3] for r in sub}),len(sub),*(c[k] for k in cols))


if __name__ == '__main__':
    source,relink,lag,mono,folder = map(Path,sys.argv[1:6])
    sys.path[:0] = [str(x.resolve()) for x in (source,relink,lag,mono)]
    import id_relink as replay
    import id_lagtag as tag
    import id_lagtag_gate as gate
    import id_crossmono_repeat as repeat
    gate.folder = folder
    extra = '--extra' in sys.argv
    if extra:
        gate.audio_dir = 'dual-interior'
    summarize(list(run(source,folder,extra)))
