"""Incremental matched-mark coverage, extending only the comparison list."""
import csv
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

here = Path(__file__).parent.resolve()
sos = butter(4,(3000,20000),btype='bandpass',fs=120000,output='sos')


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return {(r['second'],int(r['channel'])):r for r in csv.DictReader(f)
                if r.get('method','gap')=='gap'}


def rebuild(root,row):
    path = root/'S07'/(row['clip']+'.wav')
    x,rate = sf.read(path,start=int(row['start'])-2400,frames=124800,always_2d=True)
    assert rate==120000 and x.shape==(124800,2)
    y = abs(sosfiltfilt(sos,x[:,0]))
    p = find_peaks(y)[0]
    p = p[(p>=2400)&(p<122400)]
    picks = []
    for _ in range(26):
        if not len(p):
            raise ValueError('Insufficient first-channel peaks at '+row['second'])
        b = p[np.argmax(y[p])]
        picks.append(b-2400)
        p = p[abs(p-b)>1200]
    assert picks[:13]==list(map(int,row['picks'].split()))
    return picks


def credit(t,peaks):
    out = np.zeros(len(t))
    for p in peaks:
        d = abs(t-p)
        if min(d)<=240:
            mask = d==min(d)
            out[mask] += 1/mask.sum()
    assert max(out)<=1
    return out


def evaluate(root,saved,roles):
    for line in (here/'stereo-caller-label.sha256').read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if sha256((root/name).read_bytes()).hexdigest()!=digest:
                raise ValueError(name)
    data = read(saved,'2384192bb2efbc82c20ef522da1d5669fcc71d8626b5f0283de1160051278978')
    flags = read(roles,'677f25c023bb83ae90bfeda2878cf82fc8650aa94e677f0ca1e021ef4c14a200')
    for (s,c),row in flags.items():
        if c!=1:
            continue
        a,b = data[s,1],data[s,2]
        t = np.fromstring(row['targets'],dtype=int,sep=' ')
        roles = np.fromstring(row['roles'],dtype=int,sep=' ')
        assert row['targets']==a['targets']==b['targets']
        p = rebuild(root,a)
        q = list(map(int,b['picks'].split()))
        for mode,k,m in [('gap',int(a['gap']),int(b['gap'])),('pool',13,13)]:
            first = credit(t,p[:k])
            if mode=='gap':
                for i,h in enumerate([first,credit(t,q[:m])],1):
                    assert list(h)==list(map(float,flags[s,i]['credits'].split()))
            for rule in ['all','distinct']:
                extra = [v for v in q[:m] if rule=='all' or min(abs(v-u) for u in p[:k])>480]
                n = len(extra)
                second = credit(t,extra)
                joint = np.maximum(first,second)
                single = credit(t,p[:k+n])
                r = dict(mode=mode,rule=rule,cluster=row['cluster'],second=s,base=k,added=n)
                for role in [0,1]:
                    mask = roles==role
                    for key,v in [('n',mask),('first',first),('extra',second),('joint',joint),
                                  ('single',single),('rescue',joint-first),('next',single-first)]:
                        r[key+str(role)] = v[mask].sum()
                yield dict(r,added_peaks=' '.join(map(str,extra)),next_peaks=' '.join(map(str,p[k:k+n])),
                           recovered0=' '.join(map(str,t[(roles==0)&(joint>first)])))


if __name__=='__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    assert len(rows)==264
    with (here/'id-stereorescue-decisions.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    keys = list(rows[0])[4:-3]
    print('mode rule cluster seconds',*keys)
    for mode in ('gap','pool'):
        for rule in ('all','distinct'):
            for cluster in ['all',*sorted({r['cluster'] for r in rows})]:
                sub = [r for r in rows if r['mode']==mode and r['rule']==rule
                       and cluster in ('all',r['cluster'])]
                print(mode,rule,cluster,len(sub),*(f'{sum(r[key] for r in sub):g}' for key in keys))
