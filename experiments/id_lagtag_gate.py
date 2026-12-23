"""Apply the post-score 384 acoustic veto without fitting parameters."""
from functools import lru_cache
from pathlib import Path
import sys
import hashlib
import numpy as np
import soundfile as sf
audio_dir = 'dual-audio'


@lru_cache(maxsize=1)
def audio(name, digest):
    path = folder/audio_dir/name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    x, fs = sf.read(path, frames=181*16000, dtype='float32')
    assert fs == 16000
    return x[:,1]


@lru_cache(maxsize=2048)
def describe(name,digest,time):
    j = round(time*16000)
    x = audio(name,digest)[j-64:j+64].astype(float)
    x -= x.mean()
    level = 20*np.log10(abs(x).max()+1e-12)
    p = abs(np.fft.rfft(x*np.hanning(128),256))**2
    hz = np.fft.rfftfreq(256,1/16000)
    edges = np.linspace(500,7800,13)
    p /= max(p[(hz >= 500) & (hz <= 7800)].sum(),1e-12)
    s = np.array([p[(hz >= l) & (hz < h)].mean() for l,h in zip(edges,edges[1:])])
    s = 10*np.log10(s+1e-12)
    return np.r_[s-s.mean(),level]


def gate(r,i,a,t,k,keys,name,call,split):
    def get(time):
        return describe(r['first'],r['first_sha256'],time+i*20)
    early = [np.stack([get(u) for u in a[key] if 2 <= u < 7]) for key in keys]
    popular = max(keys,key=lambda key:sum(2 <= u < 7 for u in a[key]))
    for cue,cols in [('spec',slice(12)),('level',slice(12,13))]:
        dist, radius = [], []
        for x in early:
            v = x[:,cols]
            mid = np.median(v,axis=0)
            dist.append(np.linalg.norm(get(t)[cols]-mid))
            radius.append(2*np.median(np.linalg.norm(v-mid,axis=1)))
        j = np.argmin(dist)
        pick = keys[j]
        inside = dist[j] <= radius[j]
        for rule,y in [('alone',pick), ('bounded',pick if inside else None),
                       ('agree',pick if call == pick else None),
                       ('both',pick if call == pick and inside else None)]:
            if name != 'pooled' and rule in ('alone','bounded'):
                continue
            method = ('local' if rule in ('alone','bounded') else name)+'_'+cue+'_'+rule
            if mode != 'main':
                if rule == 'both' and cue == 'spec':
                    yield split,r['first'].split('.')[1][:8],name,int(k in keys),int(k not in keys),int(call is not None),int(call == k),int(y is not None),int(y == k),int(y is not None and k not in keys)
                continue
            yield r['first'].split('.')[1][:8],method,int(y is not None),int(y == k),int(y is not None and k not in keys),int(y is not None and k == popular)


if __name__ == '__main__':
    source,replay,folder = map(Path,sys.argv[1:4])
    mode = sys.argv[4] if len(sys.argv)>4 else 'main'
    assert mode in ('main','mask','single')
    sys.path[:0] = [str(Path(__file__).parent),str(source.resolve()),str(replay.resolve())]
    import id_lagtag as test
    import id_twoarrays as old
    import id_relink as relink
    test.old, test.relink = old,relink
    rows = list(test.run(source,folder,gate,mode))
    if mode != 'main':
        print('mode split day input known outside timing_calls timing_correct veto_calls veto_correct veto_outside')
        for sample in sorted({r[0] for r in rows}):
            for day in ['all'] + sorted({r[1] for r in rows if r[0] == sample}):
                for name in ('pooled','dense','sparse'):
                    part = [r[3:] for r in rows if r[0] == sample and day in ('all',r[1]) and r[2] == name]
                    print(mode,sample,day,name,*np.sum(part,axis=0))
        sys.exit()
    print('date method calls correct outsider_calls popular_correct')
    for day in ['all']+sorted({r[0] for r in rows}):
        for method in sorted({r[1] for r in rows}):
            part = [r[2:] for r in rows if r[1] == method and day in ('all',r[0])]
            print(day,method,*np.sum(part,axis=0))
