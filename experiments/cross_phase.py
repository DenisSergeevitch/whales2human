"""Paired coda waveform phase, with no mark times in the assignment score."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import runpy
from statistics import median
import subprocess

import numpy as np


HERE = Path(__file__).parent
FS = 60000
PIN = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
READER = '6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26'
ORDERS = list(permutations(range(3)))
PAIR = list(combinations(range(3),2))


def verify(path,key,size=3000000):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>size:
        raise ValueError('Check flags or input')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=key:
        raise ValueError('Check version of '+path.name)
    return raw


def roster(opt):
    reader = HERE/'burst_input.py'
    verify(reader,READER)
    lib = runpy.run_path(str(reader))
    text = verify(HERE/'sensor-shape.sha256',PIN).decode()
    pins = {f:key for key,f in map(str.split,text.splitlines())}
    rows = []
    roles = {}
    for name in sorted(pins):
        if not name.endswith('.xls'):
            continue
        raw = verify(opt.data/name,pins[name])
        sheet = lib['cells'](lib['workbook'](raw))
        for line,row in sorted(sheet.items()):
            ts = tuple(round(row[k]*FS) for k in sorted(row) if k>=4)
            if row.get(1) not in (0,1) or len(ts)!=row[0] or not ts or ts[0]<0 or any(
                    y<=x for x,y in zip(ts,ts[1:])):
                continue
            roles[name[:-4],line+1] = int(row[1])
            rows.append((name[:-4],line+1,ts))
    print('valid and >=4',len(rows),sum(len(x[2])>=4 for x in rows))
    a,b = [[v for v in rows if v[0][5]==tag and len(v[2])>=4] for tag in 'ab']
    links = [(x,y) for x in a for y in b if len(x[2])==len(y[2])
             and max(abs(np.diff(x[2])-np.diff(y[2])))<=120]
    freq = Counter(v for pair in links for v in pair)
    by = defaultdict(list)
    for x,y in links:
        if freq[x]==freq[y]==1:
            by[x[0],y[0]].append((x,y))
    selected = {}
    for pair,group in sorted(by.items()):
        if len(group)<4:
            continue
        offsets = [y[2][0]-x[2][0] for x,y in group]
        keep = [v for j,v in enumerate(group)
                if abs(offsets[j]-median(offsets[:j]+offsets[j+1:]))<=900]
        selected[pair] = sorted(keep,key=lambda v:v[0][2][0])
        print('roster',pair,len(group),len(keep))
    assert len(rows)==177 and sum(len(x[2])>=4 for x in rows)==176
    assert [len(g) for g in selected.values()]==[9,13]
    return selected,rows,pins,roles


def decode(root,decoder,name,pins):
    raw = verify(root/(name+'.flac'),pins[name+'.flac'],40000000)
    assert raw[:4]==b'fLaC' and raw[4]&127==0 and raw[5:8]==b'\x00\x00\x22'
    bits = int.from_bytes(raw[18:26],'big')
    n = bits%2**36
    assert bits>>36==(FS<<8)|15 and 0<n<=45000000
    pcm = subprocess.run([decoder,'-d','-s','-c','--force-raw-format','--endian=little',
                          '--sign=signed','-'],input=raw,stdout=subprocess.PIPE,
                         timeout=90,check=True).stdout
    assert len(pcm)==2*n
    return np.frombuffer(pcm,dtype='<i2')


def unit(z):
    amp = np.abs(z)
    # A bin with no energy carries no phase. Its contribution is zero.
    return np.divide(z,amp,out=np.zeros_like(z),where=amp>0)


def peak(z):
    # The unpadded control has 57 bins. In each case use 8 delays per sample.
    return np.max(np.abs(np.fft.fft(z,n=(1920 if z.shape[-1]==57 else 2048),axis=-1)),axis=-1)/z.shape[-1]


def phase(x,y):
    # Inputs have shape (series, 3, frequency).
    q = unit(x)[:, :, None, :]*unit(y)[:, None, :, :].conj()
    direct = peak(q)
    joint = []
    for order in ORDERS:
        assigned = q[:,range(3),order,:]
        dif = np.stack([assigned[:,i]*assigned[:,j].conj() for i,j in PAIR],axis=1)
        joint.append(peak(dif).mean(axis=1))
    return np.array(joint).T,by_order(direct)


def by_order(matrix):
    return np.stack([matrix[:,range(3),order].mean(axis=-1) for order in ORDERS],axis=1)


def rivals(x,y):
    a,b = abs(x)**2,abs(y)**2
    unit_a = a/np.linalg.norm(a,axis=-1,keepdims=True)
    unit_b = b/np.linalg.norm(b,axis=-1,keepdims=True)
    shape = by_order(unit_a@unit_b.transpose(0,2,1))
    rank = [np.argsort(np.argsort(z.sum(axis=-1),axis=1),axis=1) for z in (a,b)]
    energy = by_order(-(rank[0][:,:,None]-rank[1][:,None,:])**2)
    return shape,energy


def summary(scores,keep=None):
    s = scores if keep is None else scores[keep]
    if not len(s):
        return 0.,0.,0.
    weights = s>=s.max(axis=1,keepdims=True)-1e-12
    prob = weights/weights.sum(axis=1,keepdims=True)
    right = (np.array(ORDERS)==np.arange(3)).sum(axis=1)
    return prob[:,0].sum(),(prob@right).sum(),np.mean(s[:,0]-s[:,1:].max(axis=1))


def snippets(audio,group,shift):
    return np.array([[[audio[name][t+shift:t+shift+240] for t in ts[:3]]
                          for name,_,ts in pair] for pair in group])


def spectrum(pcm,low=9,high=69):
    x = np.fft.rfft(pcm,n=256,axis=-1)[...,low:high]
    return x[:,0],x[:,1]


def test():
    rng = np.random.default_rng(140)
    x = rng.normal(size=(8,3,60))+1j*rng.normal(size=(8,3,60))
    a,b = np.exp(1j*rng.uniform(-np.pi,np.pi,(2,8,1,60)))
    k = rng.integers(-80,80,(8,3,1))
    y = x*b*np.exp(2j*np.pi*k*np.arange(60)/2048)
    clean = phase(x*a,y)[0]
    assert np.allclose(clean[:,0],1) and summary(clean)[0]==len(x)
    w = rng.permutation(y.reshape(-1,60)).reshape(y.shape)
    base = phase(x,w)[0]
    assert np.allclose(phase(x*a,w*b)[0],base)
    assert (base[:,0]<.95).all()
    # Direct dot products at each shift for one trial.
    q = unit(x[0])*unit(w[0]).conj()
    kernel = np.exp(2j*np.pi*np.arange(60)[:,None]*np.arange(2048)/2048)
    val = np.mean([max(abs((q[i]*q[j].conj())@kernel))/60 for i,j in PAIR])
    assert abs(val-base[0,0])<1e-12


def run(audio,group,rows):
    pcm = snippets(audio,group,0)
    x,y = spectrum(pcm)
    full = np.any((pcm<=-32768)|(pcm>=32767),axis=(1,2,3))
    nearby = np.array([any(abs(u-v)<=300 for name,i,t in pair
                    for other,k,ts in rows if other==name and k!=i
                    for u in t[:3] for v in ts) for pair in group])
    joint,direct = phase(x,y)
    shape,energy = rivals(x,y)
    results = {'joint':joint,'direct':direct,'shape':shape,'energy':energy}
    for shift in (-30,30,720,1440):
        xx,yy = spectrum(snippets(audio,group,shift))
        results['shift'+str(shift)] = phase(xx,yy)[0]
        if shift==720:
            results['late shape'] = rivals(xx,yy)[0]
    for lo,hi in [(9,39),(39,69)]:
        results['band'+str(lo)] = phase(*spectrum(pcm,lo,hi))[0]
    print('full scale / competing',int(sum(full)),int(sum(nearby)))
    for key,scores in results.items():
        print(key,'all',*[round(float(x),6) for x in summary(scores)],
              'clean exact',summary(scores,~full)[0],'no nearby',summary(scores,~nearby)[0])
    controls = [phase(x,np.roll(y,d,axis=0))[0] for d in range(1,len(x))]
    print('wrong-series exact',*[summary(s)[0] for s in controls])
    for key in ('direct','shape','energy','shift720'):
        v = np.array([summary(joint,keep)[0]-summary(results[key],keep)[0]
                      for keep in np.arange(len(x))!=np.arange(len(x))[:,None]])
        print('drop one vs',key,min(v),max(v))
    for j,(aa,bb) in enumerate(group):
        order = [''.join(str(k+1) for k in ORDERS[v[j].argmax()]) for v in results.values()]
        print('rows',aa[1],bb[1],int(full[j]),*order,round(joint[j,0]-max(joint[j,1:]),7))


def panel(data):
    true = data[...,0]
    return np.stack((true,
                     true-data[...,1:].mean(axis=-1),
                     true-data[...,1:].max(axis=-1),
                     (true>=data.max(axis=-1)-1e-12)/
                     (data>=data.max(axis=-1,keepdims=True)-1e-12).sum(axis=-1)),axis=-1)


def contrast(v):
    assert v.ndim==3 and v.shape[0]==v.shape[1]
    n = len(v)
    diag = np.arange(n)
    means = np.stack([v[diag,(diag+i)%n].mean(axis=0) for i in range(n)])
    centered = v-v.mean(axis=0,keepdims=True)-v.mean(axis=1,keepdims=True)+v.mean(axis=(0,1))
    interaction = centered[diag,diag].mean(axis=0)
    assert np.allclose(interaction,(means[0]-means[1:].mean(axis=0))*(n-1)/n)
    return interaction,means[0]-means[1:].mean(axis=0),1+(means[1:]>=means[0]).sum(axis=0)


def grid(audio,group,rows):
    shifts = np.arange(-40,41,4)
    narrow = np.arange(-2,3)
    fs = FS//1000
    use = [xy for xy in group if all(t[0]>=40*fs and t[2]+44*fs<=len(audio[name])
                                     for name,_,t in xy)]
    print('grid cases',len(use),flush=True)
    by = {}
    contaminated = []
    for z in sorted(set(shifts)|set(narrow)):
        by[z] = spectrum(snippets(audio,use,int(z*fs)))
    for z in shifts:
        contaminated.append([any(-2*fs<=v-u-z*fs<6*fs for name,i,t in pair
                                for other,k,ts in rows if other==name and k!=i
                                for u in t[:3] for v in ts) for pair in use])
    good = ~np.any(contaminated,axis=0)
    print('common grid, marks from other series, retained',np.sum(contaminated,axis=1).tolist(),int(sum(good)))
    def score(i,j):
        return np.stack([panel(s) for s in phase(by[i][0],by[j][1])])
    full = np.array([[score(i,j) for j in shifts] for i in shifts])
    area = np.array([[score(i,j) for j in narrow] for i in narrow])
    # Offsets on tag A, tag B, method, call, metric.
    assert full.shape==(21,21,2,len(use),4)
    assert np.allclose(full[10,10],area[2,2])
    for name,idx in [('all',np.ones(len(use),dtype=bool)),('clear',good)]:
        if not sum(idx):
            continue
        v = full[:,:,:,idx,:].mean(axis=3)
        for k in (0,1):
            table = v[:,:,k,:]
            trace = table[np.arange(21),np.arange(21)]
            print(name,k,'diagonal mean margin',trace[:,1].round(5).tolist())
            print(name,k,'diagonal exact',np.round(trace[:,3]*sum(idx),4).tolist())
            for subset in (np.ones(21,dtype=bool),abs(shifts)>8):
                out = contrast(table[subset][:,subset])
                print('matched bins',int(sum(subset)),'interaction gap rank',
                      *[r.round(6).tolist() for r in out])
            vals = np.stack([trace[j:j+3].mean(axis=0) for j in range(19)])
            other = vals[abs(np.arange(19)-9)>=3]
            print('center minus best disjoint', (vals[9]-other.max(axis=0)).round(6).tolist())
            gains = []
            for h in np.where(idx)[0]:
                leave = idx.copy()
                leave[h] = False
                if leave.any():
                    gains.append(contrast(full[:,:,k,leave,:].mean(axis=2))[0][1])
            if gains:
                print('omission range, margin interaction',min(gains),max(gains))
    print('joint margin narrow')
    print(area[:,:,0,:,1].mean(axis=-1).round(5))
    print('full joint mean margin')
    for row in full[:,:,0,:,1].mean(axis=-1):
        print(' '.join(format(v,'.6f') for v in row))


def fourth(audio,group,rows,roles,rank):
    fs = FS//1000
    use = [xy for xy in group if all(
        len(t)>=rank and 24*fs<=t[rank-1]<=len(audio[name])-24*fs and
        not any(abs(v-t[rank-1])<=26*fs for other,k,ts in rows if other==name
                for j,v in enumerate(ts) if k!=i or j!=rank-1)
        for name,i,t in xy)]
    n = len(use)
    print('rank',rank,'complete',n)
    if n<2:
        return
    waves = np.array([[audio[name][ts[rank-1]-24*fs:ts[rank-1]+24*fs]
                      for name,i,ts in xy] for xy in use])
    clear = np.all((waves>-32768)&(waves<32767),axis=(1,2))
    role = np.array([[roles[name,i] for name,i,ts in xy] for xy in use])
    fewer = np.array([not (a[0]=='sw140a_Coda_16' and a[1] in (20,21,24)) for a,_ in use])
    # Each window is 4 ms. B reversal changes only the phase information.
    def features(chunk):
        return np.fft.rfft(chunk,n=256,axis=-1)[...,9:69]
    def match(a,b):
        return peak(unit(a)[:,None,:]*unit(b)[None,:,:].conj())
    def evaluate(matrix):
        v = matrix.diagonal()
        dif = (v[:,None]+v[None,:]-matrix-matrix.T)[np.triu_indices(len(v),1)]
        win = (dif>1e-12).sum()
        tie = (abs(dif)<=1e-12).sum()
        return int(win),int(tie),len(dif),float((win+.5*tie)/len(dif))
    def closest(matrix):
        best = matrix>=matrix.max(axis=1,keepdims=True)-1e-12
        return float(np.sum(best.diagonal()/best.sum(axis=1)))
    def show(label,m,subset=None):
        if subset is not None:
            m = m[np.ix_(subset,subset)]
        if len(m)<2:
            print(label,'unsupported',len(m))
            return
        leave = [evaluate(m[np.ix_(idx,idx)])[-1] for idx in
                 np.arange(len(m))!=np.arange(len(m))[:,None]] if len(m)>2 else []
        r = [evaluate(np.roll(m,k,axis=1))[-1] for k in range(len(m))]
        print(label,len(m),*evaluate(m),'nearest',closest(m),closest(m.T),
              'leave',min(leave,default=None),max(leave,default=None),
              'cyclic rank',sum(v>=r[0] for v in r))
    clips = waves.reshape(n,2,12,240)
    A,B = (features(clips[:,i]) for i in range(2))
    results = [match(A[:,j],B[:,j]) for j in range(12)]
    pre = np.mean(results[:5],axis=0)
    main = results[6]
    post = np.mean(results[7:],axis=0)
    shape = abs(features(clips[:,:,7:]))**2
    shape /= np.linalg.norm(shape,axis=-1,keepdims=True)
    levels = np.log(np.maximum(1,np.mean(np.square(clips[:,:,7:].astype(float)),axis=(2,3))))
    assert np.allclose(abs(features(clips[:,1,:,::-1])),abs(B))
    show('early',pre)
    show('mark',main)
    show('later',post)
    show('power',np.einsum('ijk,ljk->il',shape[:,0],shape[:,1])/5)
    show('level',-abs(levels[:,0,None]-levels[None,:,1]))
    print('level ranges',levels.min(axis=0).tolist(),levels.max(axis=0).tolist())
    ranks = np.argsort(np.argsort(levels,axis=0),axis=0)
    assert all(len(set(col))==len(col) for col in levels.T)
    show('level ranks',-(ranks[:,0,None]-ranks[None,:,1])**2)
    show('rotated windows',np.mean([match(A[:,7+i],B[:,7+(i+1)%5]) for i in range(5)],axis=0))
    rev = features(clips[:,1,:,::-1])
    show('reversed',np.mean([match(A[:,i],rev[:,i]) for i in range(7,12)],axis=0))
    for label,idx in [('no full scale',clear),('both nonwearer',role.sum(axis=1)==0),
                      ('one credit',role.sum(axis=1)==1),('broader sheet screen',fewer)]:
        show(label+' pre',pre,idx)
        show(label+' post',post,idx)
    print('all cuts',[(4*i-24,evaluate(m)[0]) for i,m in enumerate(results)])
    # Avoid exposing recordings in saved output. Small aggregate scores only.


def edge_scores(batch):
    # Per call, precompute each unique combination of four windows in a
    # pair comparison. Then gather the three scores for each full order.
    opts = np.indices((3,)*6).reshape(6,-1).T
    local = np.indices((3,)*4).reshape(4,-1)
    results = []
    for z in batch:
        a,b = unit(z)
        joint = np.zeros((len(opts),6))
        for i,j in PAIR:
            ac = a[i,local[0]]*a[j,local[1]].conj()
            for r,perm in enumerate(ORDERS):
                h,k = perm[i],perm[j]
                bc = b[h,local[2]].conj()*b[k,local[3]]
                scores = peak(ac*bc)
                index = np.ravel_multi_index(opts[:,[i,j,h+3,k+3]].T,(3,)*4)
                joint[:,r] += scores[index]/3
        shape,energy = rivals(z[0][np.arange(3),opts[:,:3]],z[1][np.arange(3),opts[:,3:]])
        for t in (0,364,617):
            assert np.allclose(joint[t],phase(
                z[0][np.arange(3),opts[t,:3]][None],
                z[1][np.arange(3),opts[t,3:]][None])[0],rtol=0,atol=2e-12)
        results.append(np.stack([joint,shape,energy]))
    return np.stack(results),opts


def edges(audio,group):
    m = np.stack([snippets(audio,group,k) for k in (-1,0,1)],axis=3).astype(float)
    q = np.exp(-2j*np.pi*np.arange(9,69)/256)
    fft = np.fft.rfft(m,n=256,axis=-1)[...,9:69]
    x = m[...,1,:]
    mid = fft[...,1,:]
    minus = mid+m[...,0,:1]/q-x[...,-1:]*q**239
    plus = mid-x[...,:1]+m[...,2,-1:]*q**240
    aligned = np.stack([minus,mid,plus],axis=3)
    assert np.allclose(minus*q,fft[...,0,:],rtol=1e-10,atol=1e-7)
    assert np.allclose(plus/q,fft[...,2,:],rtol=1e-10,atol=1e-7)
    shifted = np.stack([np.roll(np.pad(x[:,tag],((0,0),(0,0),(0,16))),tag+1,axis=-1)
                        for tag in (0,1)],axis=1)
    shifted[:,0,0] = np.roll(shifted[:,0,0],3,axis=-1)
    shifted[:,1,2] = np.roll(shifted[:,1,2],-13,axis=-1)
    assert np.allclose(phase(*spectrum(shifted))[0],phase(*spectrum(x))[0],atol=1e-12,rtol=0)
    fewer = np.array([not (a[0]=='sw140a_Coda_16' and a[1] in (20,21,24)) for a,_ in group])
    for name,batch in [('box',aligned),('hann',np.fft.rfft(m*np.hanning(240),n=256)[...,9:69])]:
        all_scores,opts = edge_scores(batch)
        single = (opts!=1).sum(axis=1)==1
        common = np.ptp(opts,axis=1)==0
        per_tag = (np.ptp(opts[:,:3],axis=1)==0)&(np.ptp(opts[:,3:],axis=1)==0)
        assert np.all(opts[364]==1) and sum(single)==12 and sum(common)==3 and sum(per_tag)==9
        for key,scores in zip(('phase','shape','energy'),all_scores.transpose(1,0,2,3)):
            top = scores>=scores.max(axis=-1,keepdims=True)-1e-12
            flag = top[...,0]/top.sum(axis=-1)
            ref = flag[:,364]
            print(name,key,'exact',ref.sum(),'ties',int((top.sum(axis=-1)>1).sum()),
                  'single losses gains',int(sum(np.min(flag[:,single],axis=1)<ref)),
                  int(sum(np.max(flag[:,single],axis=1)>ref)))
            for label,idx in [('common',common),('per tag',per_tag),('all',slice(None))]:
                part = flag[:,idx]
                lo,hi = part.min(axis=1),part.max(axis=1)
                print(label,'always ever',lo.sum(),hi.sum(),'reduced',lo[fewer].sum(),hi[fewer].sum(),
                      'reference reduced',ref[fewer].sum())
            print('wins per link',flag.sum(axis=1).tolist())


PREP = ('raw','center','file','hann','center hann','native')


def transform(v,kind,offset):
    n,lo,hi = (240,8,65) if kind=='native' else (256,9,69)
    if kind=='file':
        v = v-offset
    if 'center' in kind:
        v = v-v.mean(axis=-1,keepdims=True)
    if 'hann' in kind:
        v = v*np.hanning(240)
    return np.fft.rfft(v,n=n,axis=-1)[...,lo:hi]


def best_two(m):
    # For each possible subset of columns, retain the two best assignments
    # to the first popcount(subset) rows. Remaining rows see only the subset.
    n = len(m)
    state = [[(0.,())]]
    for mask in range(1,1<<n):
        i = mask.bit_count()-1
        candidates = [(score+m[i,j],path+(j,)) for j in range(n) if mask&(1<<j)
                      for score,path in state[mask^(1<<j)]]
        state.append(sorted(candidates,reverse=True)[:2])
    return state[-1]


def verify_two():
    for m in (np.zeros((4,4)),np.random.default_rng(26).normal(size=(6,6))):
        brute = sorted([(sum(m[i,j] for i,j in enumerate(path)),path)
                        for path in permutations(range(len(m)))],reverse=True)[:2]
        assert best_two(m)==brute
    # Strictly prefer every true pair over its swap. Lose the whole order.
    m = np.array([[.5,.9,0.],[0.,.5,.9],[.9,0.,.5]])
    assert all(m[i,i]+m[j,j]>m[i,j]+m[j,i] for i,j in PAIR)
    assert best_two(m)[0][1]==(1,2,0)


def scores_open(pcm,late,kind,offset):
    x,y = transform(pcm,kind,offset).transpose(1,0,2,3)
    a,b = transform(late,kind,offset).transpose(1,0,2,3)
    return np.stack((phase(x,y)[0],*rivals(x,y),rivals(a,b)[0]))


def levels(audio,group):
    def cuts(z):
        return snippets(audio,group,z).astype(float)
    pcm,late = cuts(0),cuts(720)
    pre = np.array([[audio[name][t[3]-1440:t[3]-240] for name,i,t in pair] for pair in group])
    offset = np.median(pre.reshape(len(group),2,5,240).mean(axis=-1),axis=(0,2))[None,:,None,None]
    print('offset',offset.ravel().tolist())
    original = scores_open(pcm,late,'raw',offset)
    raw = transform(pcm,'raw',offset)
    centered = transform(pcm,'file',offset)
    q = np.exp(-2j*np.pi*np.arange(9,69)/256)
    leakage = offset*(1-q**240)/(1-q)
    assert np.allclose(raw-centered,leakage,atol=1e-7,rtol=0)
    ratio = np.linalg.norm(leakage,axis=-1)/np.linalg.norm(centered,axis=-1)
    print('offset norm relative to residual per tag',
          np.quantile(ratio,[0,.5,1],axis=(0,2)).round(5).tolist())
    assert np.min(np.abs(transform(pcm,'native',offset)))>1e-7
    assert np.min(np.abs(transform(pcm,'center',offset)))>1e-7
    def changes(label,arr):
        top = arr>=arr.max(axis=-1,keepdims=True)-1e-12
        assert np.all(top.sum(axis=-1)==1)
        win = top[...,0]
        ref = original.argmax(axis=-1)==0
        print(label,'correct',win.sum(axis=1).tolist(),'lost',(ref&~win).sum(axis=1).tolist(),
              'gained',(win&~ref).sum(axis=1).tolist())
    for name in PREP:
        out = scores_open(pcm,late,name,offset)
        changes(name,out)
        for ia in (-1,0,1):
            for ib in (-1,0,1):
                if ia==ib==0:
                    continue
                add = offset*np.array([ia,ib])[None,:,None,None]
                if name in ('raw','center','native'):
                    alt = scores_open(pcm+add,late+add,name,offset)
                    if name=='raw':
                        changes(str((ia,ib)),alt)
                    else:
                        assert np.allclose(out,alt,rtol=0,atol=1e-9)
    return offset


def link_test(audio,group,offset):
    waves = np.array([[audio[name][t[3]-1440:t[3]+1440] for name,i,t in pair]
                      for pair in group]).reshape(len(group),2,12,240).astype(float)
    n = len(group)
    def summarize(m):
        v = m.diagonal()
        dif = (v[:,None]+v[None,:]-m-m.T)[np.triu_indices(len(v),1)]
        (first,order),(second,_) = best_two(m)
        assert first-second>1e-10
        return [int(sum(dif>1e-12)),int(sum(abs(dif)<=1e-12)),
                sum(i==j for i,j in enumerate(order)),round(float(first-second),8)]
    def match(a,b):
        return peak(unit(a)[:,None]*unit(b)[None].conj()).mean(axis=-1)
    for name in PREP:
        a,b = transform(waves,name,offset).transpose(1,0,2,3)
        rev = transform(waves[...,::-1],name,offset)[:,1]
        power = np.abs(np.stack((a,b))[:,:,7:])**2
        power /= np.linalg.norm(power,axis=-1,keepdims=True)
        for label,m in [('early',match(a[:,:5],b[:,:5])),('at',match(a[:,6:7],b[:,6:7])),
                        ('late',match(a[:,7:],b[:,7:])),
                        ('rotated',match(a[:,7:],np.roll(b[:,7:],-1,axis=1))),
                        ('reversed',match(a[:,7:],rev[:,7:])),
                        ('power',np.einsum('ijk,ljk->il',*power)/5)]:
            print('match',name,label,*summarize(m))


def main():
    parser = ArgumentParser()
    parser.add_argument('data',type=Path)
    parser.add_argument('--decoder',type=Path,required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--grid',action='store_true')
    mode.add_argument('--tail',action='store_true')
    mode.add_argument('--edges',action='store_true')
    mode.add_argument('--levels',action='store_true')
    opt = parser.parse_args()
    test()
    selected,rows,pins,roles = roster(opt)
    for files,group in selected.items():
        audio = {name:decode(opt.data,opt.decoder,name,pins) for name in files}
        for xy in group:
            assert all(x[2][0]>=30 and x[2][2]+1680<=len(audio[x[0]]) for x in xy)
        print('complete windows',len(group))
        if opt.levels:
            verify_two()
            assert all(t[3]>=1440 and t[3]+1440<=len(audio[name]) and
                       not any(abs(v-t[3])<=1560 for other,k,ts in rows if other==name
                               for j,v in enumerate(ts) if k!=i or j!=3)
                       for xy in group for name,i,t in xy)
            link_test(audio,group,levels(audio,group))
        elif opt.edges:
            edges(audio,group)
        elif opt.tail:
            for rank in (4,5):
                fourth(audio,group,rows,roles,rank)
        else:
            (grid if opt.grid else run)(audio,group,rows)


if __name__=='__main__':
    main()
