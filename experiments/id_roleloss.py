"""Audit each worksheet mark against the full greedy suppression path."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

here = Path(__file__).parent
sos = butter(4,(3000,20000),btype='bandpass',fs=120000,output='sos')


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return {(r['second'],r['channel']):r for r in csv.DictReader(f) if r.get('method','gap')=='gap'}


def write(name,rows):
    with (here/f'id-roleloss-{name}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def exhaust(root,r):
    x,rate = sf.read(root/'S07'/(r['clip']+'.wav'),start=int(r['start'])-2400,
                     frames=124800,always_2d=True)
    assert rate==120000 and x.shape==(124800,2)
    z = abs(sosfiltfilt(sos,x[:,int(r['channel'])-1]))
    p = find_peaks(z)[0]-2400
    p = p[(p>=0)&(p<120000)]
    y = z[2400:-2400]
    raw = p[np.argsort(-y[p],kind='stable')]
    block = np.zeros(120000,int)
    picks = []
    for p in raw:
        if block[p]:
            continue
        picks.append(p)
        neighborhood = block[max(0,p-1200):p+1201]
        neighborhood[neighborhood==0] = len(picks)
    picks = np.asarray(picks)
    assert list(picks[:13])==list(map(int,r['picks'].split()))
    h = y[picks[:13]]
    np.testing.assert_allclose(h,np.fromstring(r['heights'],sep=' '),rtol=1e-10,atol=0)
    k = int(np.argmax(np.log(h[:-1]/h[1:]))+1)
    assert k==int(r['gap'])
    return raw,picks,y,block,k


def credits(picks,t):
    # Shape (reference patterns, marks, picks). Preserve mark order under shifts.
    d = abs(t[:,:,None]-picks)
    near = (d==d.min(axis=1,keepdims=True)) & (d<=240)
    return near/np.maximum(1,near.sum(axis=1,keepdims=True))


def audit(root,tag,role):
    for line in (here/'stereo-caller-label.sha256').read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if sha256((root/name).read_bytes()).hexdigest()!=digest:
                raise ValueError(name)
    data = read(tag,'2384192bb2efbc82c20ef522da1d5669fcc71d8626b5f0283de1160051278978')
    flags = read(role,'677f25c023bb83ae90bfeda2878cf82fc8650aa94e677f0ca1e021ef4c14a200')
    cells,marks = [],[]
    for key,r in flags.items():
        src = data[key]
        raw,picks,y,block,k = exhaust(root,src)
        assert r['targets']==src['targets']
        t = np.fromstring(r['targets'],dtype=int,sep=' ')
        roles = np.fromstring(r['roles'],dtype=int,sep=' ')
        shifts = np.rint(np.arange(101)*120000/101).astype(int)
        patterns = (t+shifts[:,None])%120000
        mass = credits(picks,patterns)
        assert np.all(mass.sum(axis=2)<=1)
        np.testing.assert_array_equal(mass[0,:,:k].sum(axis=1),np.fromstring(r['credits'],sep=' '))
        eligible = abs(t[:,None]-picks)<=240
        assert np.all(eligible.sum(axis=1)<=1)
        meta = dict(second=key[0],channel=key[1],cluster=r['cluster'],k=k)
        for depth,n in [('gap',k),('pool',13),('full',len(picks))]:
            total = mass[:,:,:n].sum(axis=2)
            cell = dict(meta,depth=depth,picks=n,unmatched=n-total[0].sum(),
                        ambiguous=sum(eligible[:,:n].sum(axis=0)>1),
                        ties=sum((mass[0,:,:n]>0).sum(axis=0)>1))
            for role in (0,1):
                mask = roles==role
                cell[f'n{role}'] = sum(mask)
                cell[f'hit{role}'] = total[0,mask].sum()
                cell[f'shift{role}'] = total[1:,mask].sum(axis=1).mean()
            cell.update(possible=int(min(cell['n0'],cell['n1'])>=2),
                        joint=int(min(cell['hit0'],cell['hit1'])>=2))
            cells.append(cell)
        for i,v in enumerate(t):
            loc = raw[abs(raw-v)<=240]
            h = np.flatnonzero(eligible[i])
            w = mass[0,i]
            lost = 1-w.sum()
            mark = dict(meta,index=i,role=roles[i],offset=v,raw=len(loc),
                        survivor_rank=h[0]+1 if len(h) else '',
                        survivor=picks[h[0]] if len(h) else '',
                        initial=w[:k].sum(),to13=w[k:13].sum(),later=w[13:].sum(),
                        competition=lost if len(h) else 0,
                        suppression=int(not len(h) and len(loc)>0),empty=int(not len(loc)),
                        strongest=loc[0] if len(loc) else '',block_rank='',block_peak='',
                        block_strict='',block_matches='',block_role='')
            if mark['suppression']:
                ranks = block[loc]-1
                dist = abs(loc[:,None]-picks)
                assert np.all((dist<=1200).any(axis=1))
                np.testing.assert_array_equal((dist<=1200).argmax(axis=1),ranks)
                blockers = picks[ranks]
                assert np.all((y[blockers]>y[loc])|((y[blockers]==y[loc])&(blockers<loc)))
                b = ranks[0]
                credited = roles[mass[0,:,b]>0]
                mark.update(block_rank=b+1,block_peak=picks[b],block_strict=int(y[picks[b]]>y[loc[0]]),
                            block_matches=int(len(credited)>0),block_role=' '.join(map(str,credited)))
            assert sum(mark[k] for k in ('initial','to13','later','competition','suppression','empty'))==1
            marks.append(mark)
    return cells,marks


def summary(cells,marks):
    for channel in ('1','2'):
        for c in ['all',*sorted({r['cluster'] for r in cells})]:
            keep = lambda r:r['channel']==channel and c in ('all',r['cluster'])
            for depth in ('gap','pool','full'):
                sub = [r for r in cells if keep(r) and r['depth']==depth]
                keys = ('picks','unmatched','ambiguous','ties','n0','hit0','shift0','n1','hit1','shift1',
                        'possible','joint')
                yield dict(channel=channel,cluster=c,depth=depth,seconds=len(sub),
                           **{key:sum(r[key] for r in sub) for key in keys})
    print('channel cluster role marks initial to13 later competition suppression empty strict matched_blocker')
    for channel in ('1','2'):
        for c in ['all',*sorted({r['cluster'] for r in cells})]:
            for role in (0,1):
                sub = [r for r in marks if r['channel']==channel and c in ('all',r['cluster']) and r['role']==role]
                print(channel,c,role,len(sub),*(f'{sum(r[key] or 0 for r in sub):g}' for key in
                      ('initial','to13','later','competition','suppression','empty','block_strict','block_matches')))


if __name__=='__main__':
    cells,marks = audit(*map(Path,sys.argv[1:]))
    assert len(cells)==396 and len(marks)==828
    table = list(summary(cells,marks))
    write('marks',marks)
    write('cells',cells)
    write('summary',table)
