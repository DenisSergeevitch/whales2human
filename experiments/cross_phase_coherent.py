"""Independent audit of shared phase, delay and assignment on the fixed May roster."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from struct import unpack_from as read, pack
from collections import Counter, defaultdict
from statistics import median
from itertools import product, permutations, combinations
import numpy as np
import subprocess


if not __debug__:
    raise RuntimeError('Assertions required')
PIN = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
BINS = np.arange(9,69)
DELAYS = 2048
EPS = 1e-12


def pinned(p,h):
    assert not p.is_symlink() and p.is_file() and p.stat().st_size<10_000_000
    raw=p.read_bytes()
    assert sha256(raw).hexdigest()==h
    return raw


def book(raw):
    # Read numbers in the pinned, single-sheet BIFF workbooks. Do not evaluate formulas.
    assert raw[:8]==bytes.fromhex("d0cf11e0a1b11ae1")
    sec=[raw[n:n+512] for n in range(512,len(raw),512)]
    assert read('<I',raw,44)==(1,)
    fat=read('<128I',sec[read('<I',raw,76)[0]])
    def chain(k):
        used=set()
        buf=bytearray()
        while k<0xfffffffa:
            assert k not in used
            used.add(k)
            buf.extend(sec[k])
            k=fat[k]
        assert k==0xfffffffe
        return buf
    root=chain(read('<I',raw,48)[0])
    offset=root.find("Workbook\0".encode("utf-16le"))
    assert offset>=0 and not offset%128
    start,size=read('<IQ',root,offset+116)
    assert 4096<=size<len(raw)
    stream=chain(start)[:size]
    def walk(k):
        while k<size:
            op,n=read('<HH',stream,k)
            if op==10: return
            assert k+n+4<=size and op not in (6,0x206,0x406,0x4bc,0x221,0x2f)
            yield op,stream[k+4:k+n+4]
            k+=n+4
    [sheet]=[read('<I',b)[0] for op,b in walk(0) if op==0x85]
    result=defaultdict(dict)
    for op,b in walk(sheet):
        if op in (0x203,0x27e,0xbd):
            i,j=read('<HH',b)
            if op==0x203:
                nums=[read('<d',b,6)[0]]
            else:
                nums=[]
                for k in range(6,len(b)-3,6):
                    v=read('<i',b,k)[0]
                    n=(v>>2) if v&2 else read('<d',pack('<ii',0,v&~3))[0]
                    nums.append(n/100 if v&1 else n)
            for x,v in enumerate(nums,j):
                assert x not in result[i+1] and np.isfinite(v)
                result[i+1][x]=v
    return result


def decode(source,decoder):
    assert source[:4]==b'fLaC'
    fields=int.from_bytes(source[18:26],'big')
    assert fields>>36==60000*256+15
    output=subprocess.run([decoder,'-d','-s','-c','--force-raw-format','--endian=little',
                           '--sign=signed','-'],input=source,stdout=subprocess.PIPE,
                          timeout=60,check=True)
    y=np.frombuffer(output.stdout,dtype="<i2")
    assert len(y)==fields%(1<<36)
    return y


def inputs(root,decoder):
    text=pinned(Path(__file__).with_name('sensor-shape.sha256'),PIN).decode()
    pins={f:h for h,f in map(str.split,text.splitlines())}
    marks={}
    for name in sorted(pins):
        if not name.endswith('.xls'):
            continue
        for line,row in book(pinned(root/name,pins[name])).items():
            ticks=np.array([round(60000*row[j]) for j in sorted(row) if j>=4])
            assert len(ticks)==row[0] and row[1] in (0,1) and min(np.diff(ticks))>0
            marks[name[:-4],line]=ticks
    pool=[k for k in marks if len(marks[k])>=4]
    assert len(marks)==177 and len(pool)==176
    a,b=[[k for k in pool if k[0][5]==s] for s in 'ab']
    edges=[(i,j) for i,j in product(a,b) if len(marks[i])==len(marks[j])
           and max(abs(np.diff(marks[i]-marks[j])))<=120]
    degree=Counter(v for pair in edges for v in pair)
    groups=defaultdict(list)
    for i,j in edges:
        if degree[i]==degree[j]==1:
            groups[i[0],j[0]].append((i,j))
    assert sorted(map(len,groups.values()))==[9,13]
    for labels,pairs in sorted(groups.items()):
        pairs.sort(key=lambda ij:marks[ij[0]][0])
        times=[marks[j][0]-marks[i][0] for i,j in pairs]
        assert all(abs(t-median(times[:k]+times[k+1:]))<=900 for k,t in enumerate(times))
        audio_by_file={}
        opening=[]
        later=[]
        for side,key in enumerate(labels):
            audio=decode(pinned(root/(key+'.flac'),pins[key+'.flac']),decoder)
            audio_by_file[key]=audio
            peaks=np.array([marks[p[side]][:4] for p in pairs])
            all_marks=np.concatenate([m for (k,_),m in marks.items() if k==key])
            assert all(np.count_nonzero(abs(all_marks-t)<=1560)==1 for t in peaks[:,3])
            assert np.min(peaks)>=0 and peaks[:,3].min()>1440 and peaks[:,3].max()+1441<=len(audio)
            opening.append(audio[peaks[:,:3,None]+np.arange(240)])
            later.append(audio[peaks[:,3,None]+np.arange(-1441,1441)])
        use=[not (i[0].endswith('_16') and i[1] in (20,21,24)) for i,j in pairs]
        yield labels,np.array(opening,float),np.array(later,float),np.array(use),pairs,marks,audio_by_file


def unit(x,mode,amplitude=False):
    a=x.copy()
    if 'center' in mode:
        a-=a.mean(axis=-1,keepdims=True)
    if 'hann' in mode:
        a*=np.hanning(240)
    z=np.fft.rfft(a,256)[...,BINS]
    den=np.sqrt((abs(z)**2).mean(axis=-1,keepdims=True)) if amplitude else abs(z)
    return np.divide(z,den,where=den>0,out=np.zeros_like(z))


def sweep(q):
    # The bin offset supplies a phase ramp. Include it for complex comparisons.
    a=np.zeros(q.shape[:-1]+(DELAYS,),complex)
    a[...,BINS]=q
    return np.fft.ifft(a,axis=-1)*(DELAYS/len(BINS))


def closed(surface):
    # For each possible delay d12, optimize d23 with d13=d12+d23.
    x,y,z=surface
    peak_bound=y.max()+z.max()
    best=-1
    for i in np.argsort(-x):
        if x[i]+peak_bound<=best:
            break
        best=max(best,x[i]+(np.roll(y,-i)+z).max())
    return best/3


def check_opening(segments,mode):
    a,b=unit(segments,mode)
    perms=np.array(list(permutations(range(3))))
    loose=[]
    constrained=[]
    residual=[]
    for x,y in zip(a,b):
        q=x[None]*y[perms].conj()
        curves=abs(sweep(q[:,[0,0,1]]*q[:,[1,2,2]].conj()))
        values=curves.max(axis=-1).mean(axis=-1)
        limited=np.array([closed(grid) for grid in curves])
        assert (limited<=values+EPS).all()
        for v in (values,limited):
            assert np.sort(v)[-1]-np.sort(v)[-2]>EPS
        loose.append(values.argmax())
        constrained.append(limited.argmax())
        i,j,k=curves[0].argmax(axis=1)
        residual.append(abs((i+k-j+1024)%DELAYS-1024)/8)
    print(mode,'opening free, closed, changed, identity closure >1 sample',
          loose.count(0),constrained.count(0),sum(i!=j for i,j in zip(loose,constrained)),
          sum(v>1 for v in residual))


def hungarian(matrix):
    # One augmenting path per row. Solve the minimum-cost problem on negated scores.
    n,m=matrix.shape
    assert n<=m
    cost=(-matrix).tolist()
    u,v,owner,prev=([0]*(m+1) for _ in range(4))
    for row in range(1,n+1):
        seen=[False]*(m+1)
        dist=[float('inf')]*(m+1)
        owner[0]=row
        j=0
        while owner[j]:
            seen[j]=True
            i=owner[j]
            best=float('inf')
            for k in range(1,m+1):
                if not seen[k]:
                    reduced=cost[i-1][k-1]-u[i]-v[k]
                    if reduced<dist[k]:
                        dist[k],prev[k]=reduced,j
                    if dist[k]<best:
                        best,chosen=dist[k],k
            for k in range(m+1):
                if seen[k]:
                    u[owner[k]]+=best
                    v[k]-=best
                else:
                    dist[k]-=best
            j=chosen
        while j:
            owner[j]=owner[prev[j]]
            j=prev[j]
    idx=np.empty(n,dtype=int)
    for j,i in enumerate(owner[1:]):
        if i:
            idx[i-1]=j
    total=matrix[np.arange(n),idx].sum()
    assert len(set(idx))==n and abs(total-v[0])<1e-9
    return total,idx


def score(m):
    n=len(m)
    diag=np.diag(m)
    delta=diag[:,None]+diag[None,:]-m-m.T
    i,j=np.triu_indices(n,1)
    win=np.count_nonzero(delta[i,j]>EPS)
    tie=np.count_nonzero(abs(delta[i,j])<=EPS)
    idx=unique(m)
    return (float(win+.5*tie),int(sum(idx==np.arange(n))))


def unique(m):
    best,idx=hungarian(m)
    # Certify uniqueness by forbidding each assigned edge in turn.
    for j,k in enumerate(idx):
        alt=m.copy()
        alt[j,k]=-100.
        assert best-hungarian(alt)[0]>EPS
    return idx


def cycles(m):
    eligible=improved=0
    for a,b,c in combinations(range(len(m)),3):
        triple=m[np.ix_([a,b,c],[a,b,c])]
        baseline=triple.trace()
        if all(triple[i,i]+triple[j,j]-triple[i,j]-triple[j,i]>EPS
               for i,j in combinations(range(3),2)):
            eligible+=1
            improved+=int(max(triple[np.arange(3),idx].sum()
                              for idx in ([1,2,0],[2,0,1]))>baseline+EPS)
    return int(improved),eligible


def matrices(a,b):
    q=a[:,None]*b[None].conj()
    z=sweep(q)
    free=abs(z).max(axis=-1).mean(axis=2)
    shared=abs(z).mean(axis=2).max(axis=-1)
    curve=abs(z.mean(axis=2))
    peak=curve.max(axis=-1)
    assert (peak<=shared+EPS).all() and (shared<=free+EPS).all()
    return free,shared,curve


def coherent(a,b):
    return abs(sweep((a[:,None]*b[None].conj()).mean(axis=2))).max(axis=-1)


def challenge(a,b):
    # Arbitrary per-bin phase response and, separately, fit odd and score even.
    q=a[:,None]*b[None].conj()
    unrestricted=abs(q.mean(axis=2)).mean(axis=-1)
    train=sweep(q[:,:,::2].mean(axis=2))
    test=sweep(q[:,:,1::2].mean(axis=2))
    index=np.argmax(abs(train),axis=-1)[...,None]
    fit=np.take_along_axis(train,index,axis=-1)
    held=np.take_along_axis(test,index,axis=-1)
    signed=(held*fit.conj()/abs(fit)).real[...,0]
    return score(unrestricted),score(signed)


def excerpts(w,shift=0):
    return w[:,1+shift:2881+shift].reshape(len(w),12,240)


def fourth(raw,use,mode):
    clips=np.stack([excerpts(w) for w in raw])
    a,b=unit(clips,mode)
    for label,sl in [('before',slice(0,5)),('after',slice(7,12))]:
        free,shared,curve=matrices(a[:,sl],b[:,sl])
        choice=curve.max(axis=-1)
        print(mode,label,'independent, common delay, coherent, cycles',
              score(free),score(shared),score(choice),cycles(free))
    left,right=a[:,7:],b[:,7:]
    rev=unit(clips[1,:,7:,::-1],mode)
    print('rotations',[score(coherent(left,np.roll(right,h,axis=1))) for h in range(1,5)],
          'reversed',score(coherent(left,rev)))
    loud=unit(clips[:,:,7:],mode,amplitude=True)
    print('with amplitude',score(coherent(*loud)))
    clean=np.all((clips>-32768)&(clips<32767),axis=(0,2,3))
    print('no clipping, omit disputed, both',[(int(k.sum()),score(choice[np.ix_(k,k)]))
          for k in (clean,use,clean&use)])
    lag=(np.arange(DELAYS)+1024)%DELAYS-1024
    print('bounded delay',[(k,score(curve[:,:,np.abs(lag)<=k*8].max(axis=2)))
                           for k in (30,6,0)])
    print('drop window',[score(coherent(np.delete(left,i,axis=1),np.delete(right,i,axis=1)))
                         for i in range(5)])
    shifts=[[unit(excerpts(w,k)[:,7:],mode) for k in (-1,0,1)] for w in raw]
    print('shift by file',[score(coherent(x,y)) for x,y in product(*shifts)])
    if mode=='hann':
        print('identity offsets in samples',list(map(float,lag[curve[np.arange(len(a)),
              np.arange(len(a))].argmax(axis=1)]/8)))
        print('fixed phase per bin, then fit odd and score even')
        print('before',challenge(a[:,:5],b[:,:5]),'after',challenge(left,right))
        print('rotations',[challenge(left,np.roll(right,k,axis=1)) for k in range(1,5)])
        print('reverse',challenge(left,rev))


def stable(a,b):
    # A separate constant phase per frequency is absorbed by the modulus.
    return abs((a[:,None]*b[None].conj()).mean(axis=2)).mean(axis=-1)


def projected(a,b):
    q=a[:,None]*b[None].conj()
    t=q[:,:,::2].mean(axis=2)
    v=q[:,:,1::2].mean(axis=2)
    return (v*t.conj()/abs(t)).real.mean(axis=-1)


def cycle_gap(grid):
    """Min cost of a nonempty walk returning to a state, if all cycles are positive."""
    k,h,n,m=grid.shape
    assert k==h and n==m
    i,a,b=np.indices((n,k,k)).reshape(3,-1)
    diagonal=grid[a,b,i,i]
    cost=diagonal[:,None]-grid[a[:,None],b[None,:],i[:,None],i[None,:]]
    cost[i[:,None]==i[None,:]]=np.inf
    # Positive diagonal after Floyd-Warshall certifies no nonpositive cycle.
    # No zero-length walks. Even repeat visits to a link with new offsets are allowed.
    for j in range(len(cost)):
        cost=np.minimum(cost,cost[:,j,None]+cost[None,j,:])
        if np.min(np.diag(cost))<=EPS:
            return float(np.min(np.diag(cost)))
    return float(np.min(np.diag(cost)))


def phase_checks(clips):
    raw=np.stack([excerpts(w) for w in clips])
    a,b=unit(raw,'hann')
    x,y=a[:,7:],b[:,7:]
    base=stable(x,y)
    assert score(base)[1]==len(x)
    rng=np.random.default_rng(1403)
    # Independent row and column permutations must give the same physical links.
    ia,ib=rng.permutation(len(x)),rng.permutation(len(y))
    shuffled=stable(x[ia],y[ib])
    assert np.allclose(shuffled,base[np.ix_(ia,ib)])
    assert np.array_equal(ib[hungarian(shuffled)[1]],ia)
    fixed=np.exp(1j*rng.uniform(-np.pi,np.pi,(len(y),1,len(BINS))))
    assert np.max(abs(stable(x,y*fixed)-base))<EPS
    # Second expression via cosines of within-tag phase increments.
    assert min(abs(x).min(),abs(y).min())>.99
    z,r=np.angle(x),np.angle(y)
    s=5.
    for i,j in combinations(range(5),2):
        s=s+2*np.cos((z[:,i]-z[:,j])[:,None]-(r[:,i]-r[:,j])[None,:])
    assert abs(np.sqrt(np.maximum(s,0)).mean(axis=2)/5-base).max()<1.e-10
    identity=tuple(range(5))
    histogram=Counter()
    wins=set()
    for order in permutations(identity):
        hits=score(stable(x,y[:,order]))[1]
        histogram[hits]+=1
        if hits==len(x):
            wins.add(order)
    print('arbitrary phase, full histogram of B window permutations',dict(sorted(histogram.items())))
    print('held per-bin projection before/after',score(projected(a[:,:5],b[:,:5])),score(projected(x,y)))
    restored=unit(raw[1,:,7:,::-1],'hann')
    print('held rotations',[score(projected(x,np.roll(y,k,axis=1))) for k in range(1,5)],
          'reversal',score(projected(x,restored)))
    for mode in ('raw','center','hann','center hann'):
        v,w=unit(raw[:,:,7:],mode)
        print('arbitrary phase',mode,score(stable(v,w)))
    shift=[[unit(excerpts(w,k)[:,7:],'hann') for k in (-1,0,1)] for w in clips]
    print('arbitrary phase, file shifts',[score(stable(i,j)) for i,j in product(*shift)])

    grid=np.array([[stable(i,j) for j in shift[1]] for i in shift[0]])
    worst=[]
    for i,j in combinations(range(len(x)),2):
        worst.append(min(grid[p,r,i,i]+grid[q,t,j,j]-grid[p,t,i,j]-grid[q,r,j,i]
                         for p,q,r,t in product(range(3),repeat=4)))
    margins=[]
    for i in range(len(x)):
        alt=base.copy()
        alt[i,i]=-100
        margins.append(base.trace()-hungarian(alt)[0])
    print("minimum assignment margin, minimum perturbed swap, losing swaps",
          min(margins),min(worst),sum(w<=EPS for w in worst))
    bound=cycle_gap(grid)
    assert bound>EPS and bound<=min(worst)+EPS
    print("minimum cycle cost for independent shifts of one sample",bound)
    return wins


def timing(loc,truth,options,marks,scope):
    """Minimum absolute timing error with an unknown common shift, ordered matches."""
    def tick(v):
        return int(marks[v[0]][v[1]])
    x=sorted(range(len(loc)),key=lambda i:tick(loc[i]))
    y=sorted(options,key=tick)
    shifts=sorted({tick(b)-tick(a) for a,b in product(loc,y)})
    def merge(items):
        cost=min(t[0] for t in items)
        return (cost,min(t[1] for t in items if t[0]==cost),
                max(t[2] for t in items if t[0]==cost))
    def solve(d):
        # row[j] covers the first j queries using the candidates processed so far.
        row=[(0,0,0)]
        for b in y:
            for j in range(min(len(x),len(row)),0,-1):
                i=x[j-1]
                err=abs(tick(b)-tick(loc[i])-d)
                hit=int(b==truth[i])
                cost,low,high=row[j-1]
                new=(cost+err,low+hit,high+hit)
                if j==len(row):
                    row.append(new)
                else:
                    row[j]=merge([row[j],new])
        return row[-1]
    result=[solve(d) for d in shifts]
    cost,low,high=merge(result)
    opt=[d for d,t in zip(shifts,result) if t[0]==cost]
    # On the smaller fourth-mark sets, verify by full enumeration.
    if scope=='fourth':
        costs=[]
        for selection in combinations(y,len(loc)):
            delta=sorted(tick(b)-tick(loc[i]) for i,b in zip(x,selection))
            shift=delta[len(delta)//2]
            hits=sum(b==truth[i] for i,b in zip(x,selection))
            costs.append((sum(abs(t-shift) for t in delta),hits,hits))
        assert merge(costs)==(cost,low,high)
    print('clock-only',scope,'cost ticks, low/high hits and optimal offset range ticks',
          cost,low,high,min(opt),max(opt))


def confusion(m,options,truth,assigned,found):
    truth_series=[v[0] for v in truth]
    series=sorted({v[0] for v in options})
    maxima=np.column_stack([m[:,[v[0]==k for v in options]].max(axis=1) for k in series])
    target=np.array([series.index(k) for k in truth_series])
    best=unique(maxima)
    assert np.min(np.diff(np.sort(maxima,axis=1)[:,-2:],axis=1))>EPS
    first=maxima.argmax(axis=1)==target
    same=np.array([options[j][0]==k for j,k in zip(assigned,truth_series)])
    found['first series'].append(first)
    found['assigned click in series'].append(same)
    found['assigned series'].append(best==target)
    print('series offered, first, assigned click in series, distinct series assignment',
          len(series),int(first.sum()),int(same.sum()),int((best==target).sum()))


def copies(cases,files):
    """Test literal 4 ms sample reuse across contexts including each original file."""
    streams={k:v.tobytes() for k,v in files.items()}
    cuts=defaultdict(list)
    for _,_,_,_,pairs,marks,_ in cases:
        for i,j in pairs:
            for file,line in (i,j):
                for offset in (*range(-6,-1),*range(1,6)):
                    t=int(marks[file,line][3])+240*offset
                    cuts[file].append(t)
    overlap=copied=0
    for file,times in cuts.items():
        overlap+=sum(abs(i-j)<240 for i,j in combinations(times,2))
        for t in times:
            needle=streams[file][2*t:2*(t+240)]
            assert len(needle)==480
            repeated=False
            for key,buffer in streams.items():
                k=buffer.find(needle)
                while k>=0:
                    if k%2==0 and (key!=file or k!=2*t):
                        repeated=True
                        break
                    k=buffer.find(needle,k+1)
            copied+=int(repeated)
    print("cuts, overlapping pairs, copied cuts",sum(map(len,cuts.values())),overlap,copied)


def larger(keys,pairs,marks,files):
    """Offer labelled ranks or any marked click, also from the other excerpt."""
    catalog={}
    for file,samples in files.items():
        times=np.concatenate([m for (k,_),m in marks.items() if k==file])
        for series,row in marks.items():
            if series[0]!=file:
                continue
            for index,t in enumerate(row):
                if t>=1440 and t+1440<=len(samples) and np.count_nonzero(abs(times-t)<=1560)==1:
                    catalog[series,index]=samples[t-1440:t+1440]
    for clear in (False,True):
        def include(v):
            return not clear or np.all((catalog[v]>-32768)&(catalog[v]<32767))
        kept=[p for p in pairs if all(include((v,3)) for v in p)]
        assert len(kept)>0
        for scope in ('given','fourth','all','pooled fourth','pooled all'):
            found=defaultdict(list)
            for i in [0,1]:
                loc=[(p[i],3) for p in kept]
                truth=[(p[1-i],3) for p in kept]
                options=[v for v in catalog if v[0][0][5]==keys[1-i][5] and
                         (scope.startswith('pooled') or v[0][0]==keys[1-i]) and
                         ('fourth' not in scope or v[1]==3) and include(v)]
                if scope=='given':
                    options=truth
                target=np.array([options.index(v) for v in truth])
                if scope in ('fourth','all') and not clear:
                    timing(loc,truth,options,marks,scope)
                def build(labels):
                    cuts=np.array([catalog[v][1680:] for v in labels],float).reshape(-1,5,240)
                    power=abs(np.fft.rfft(cuts*np.hanning(240),256)[...,BINS]).reshape(len(labels),-1)
                    return unit(cuts,'hann'),power/np.linalg.norm(power,axis=1)[:,None]
                a,f=build(loc)
                b,g=build(options)
                for label,m in [('phase',stable(a,b)),('magnitude',f@g.T)]:
                    wins=m[np.arange(len(loc)),target]
                    alternatives=m.copy()
                    alternatives[np.arange(len(loc)),target]=-np.inf
                    margin=wins-alternatives.max(axis=1)
                    gap=np.diff(np.sort(m,axis=1)[:,-2:],axis=1).ravel()
                    first=margin>EPS
                    found[label].append(first)
                    # Each row gets one distinct candidate.
                    assigned=unique(m)
                    if scope=='all' and not clear and label=='phase':
                        confusion(m,options,truth,assigned,found)
                    correct=assigned==target
                    found[label+' assigned'].append(correct)
                    print(scope,clear,i,label,'queries/candidates, first, ties, distinct assignment,',
                          'min truth margin, median top gap',len(loc),len(options),int(first.sum()),
                          int((gap<=EPS).sum()),int(correct.sum()),round(margin.min(),7),
                          round(np.median(gap),7))
            print('reciprocal',scope,clear,{label:int(np.logical_and(*both).sum())
                                            for label,both in found.items()})


def background(keys,pairs,marks,files):
    all_marks={k:np.concatenate([m for (file,_),m in marks.items() if file==k]) for k in keys}
    def read_rows(t):
        values=[]
        for file in keys:
            indices=t[:,keys.index(file),None]+np.arange(240,1440)
            values.append(files[file][indices].reshape(-1,5,240).astype(float))
        return score(stable(*unit(np.stack(values),'hann')))
    original=np.array([[marks[v][3] for v in p] for p in pairs])
    for gap in (26,100):
        for delta in (-2000,-1250,-500,-250,250,500,1250,2000):
            moved=original+delta*60
            take=np.array([all(1440<=t<=len(files[k])-1440 and min(abs(all_marks[k]-t))>gap*60
                               for k,t in zip(keys,row)) for row in moved])
            active=int(take.sum())
            print('background guard and shift ms',gap,delta,active,
                  'mark, moved',read_rows(original[take]) if active else None,
                  read_rows(moved[take]) if active else None)


def checks():
    # A cycle beats the correct assignment despite three true pairwise wins.
    example=.5*np.eye(3)+.9*np.roll(np.eye(3),1,axis=1)
    assert score(example)==(3.,0) and cycles(example)==(1,1)
    assert cycle_gap(example[None,None])<0
    assert abs(cycle_gap(np.eye(3)[None,None])-2)<EPS
    rng=np.random.default_rng(42)
    for n in range(2,7):
        a=rng.standard_normal((n,n))
        best=max(a[np.arange(n),list(p)].sum() for p in permutations(range(n)))
        assert abs(hungarian(a)[0]-best)<EPS
    for n in range(2,6):
        a=rng.standard_normal((n,n+2))
        best=max(a[np.arange(n),list(p)].sum() for p in permutations(range(n+2),n))
        assert abs(hungarian(a)[0]-best)<EPS
    # Compare circular search with explicit phase ramps.
    q=np.exp(1j*rng.uniform(-np.pi,np.pi,(3,60)))
    samples=np.arange(0,2048,13)
    direct=q@np.exp(2j*np.pi*np.outer(BINS,samples)/DELAYS)/60
    assert np.max(abs(sweep(q)[:,samples]-direct))<EPS
    s=rng.random((3,2048))
    x,y,z=s
    exhaustive=max(x[k]+max(np.roll(y,-k)+z) for k in range(2048))/3
    assert abs(closed(s)-exhaustive)<EPS


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('--decoder',required=True,type=Path,help='Trusted local FLAC decoder')
    args=parser.parse_args()
    decoder=args.decoder.resolve(strict=True)
    assert decoder.name=='flac' and decoder.is_file()
    checks()
    print('Scores give swaps won with half ties, then exact individual links.')
    print('Cycles give profitable wrong cycles, then triples winning every swap.')
    cases=list(inputs(args.data,decoder))
    files={k:v for row in cases for k,v in row[-1].items()}
    copies(cases,files)
    perfect=[]
    for group,opening,recordings,screen,pairs,marks,_ in cases:
        print('File pair',group)
        for option in ('raw','center','hann','center hann'):
            check_opening(opening,option)
            fourth(recordings,screen,option)
        perfect.append(phase_checks(recordings))
        larger(group,pairs,marks,files)
        background(group,pairs,marks,files)
    print("common perfect cut orders",sorted(set.intersection(*perfect)))
