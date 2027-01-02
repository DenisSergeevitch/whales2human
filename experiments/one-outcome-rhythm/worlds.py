"""Ten constructed mechanisms. The estimator never receives world, hidden state or unassigned outcomes."""
from pathlib import Path
import numpy as np
import hashlib, json
from concurrent.futures import ProcessPoolExecutor
D = Path(__file__).resolve().parent
N, B, K = 2000, 1024, 6
NAMES = ['train', 'form', 'sound', 'food', 'danger', 'phase',
         'movement', 'third', 'chance', 'mix']
ARMS = ['original', 'mute', 'late', 'inverted', 'louder', 'other']
GAPS = np.array([[35,45,55,65],[65,55,45,35]])


def draw(world, stress, rep):
    passive = rep < 0
    size = (8192,) if passive else (B,K)
    rng = np.random.default_rng([29120508, 5 if passive else 6,
                                 2 if world==4 else world, int(stress), rep+1])
    def coin(p):
        return rng.random(size)<p
    def sign():
        return rng.integers(0,2,size,dtype=np.int8)*2-1
    def flip(a,p):
        return np.where(coin(p),-a,a)

    h,e,z = sign(),sign(),sign()
    x,m,k = flip(h,.35),flip(h,.15),flip(h,.25)
    f = sign() if world==9 else h.copy()
    # Assign after eligibility. Keep exactly one realized condition per record.
    if passive:
        arm = np.zeros(size,dtype=np.int8)
    else:
        arm = rng.permuted(np.broadcast_to(np.arange(K,dtype=np.int8),size),axis=1)
    heard = (arm!=1)&(arm!=2)
    if stress:
        heard &= ~coin(.10)
    intact = heard & (arm!=5)
    louder = heard & (arm==4)
    form = intact*np.where(arm==3,-f,f)
    # The inversion is the time reversal of the four declared intervals.
    p = .46 + .08*x + .04*e
    if world==1: p += .16*intact + .04*louder
    elif world==2: p += .11*form
    elif world==3: p += .16*heard + .04*louder
    elif world==4: p += .11*h
    elif world==5: p -= .11*h
    elif world==6: p += .10*h + .05*h*e
    elif world==7: p += .13*m
    elif world==8: p += .15*k
    elif world==9: p += .11*z
    elif world==10: p += .10*h + .11*form
    else: raise ValueError(world)
    assert p.min()>=0 and p.max()<=1
    y = coin(p).astype(np.int8)
    measured=f.copy()
    if stress:
        measured=flip(f,.05)
        measured=np.where(coin(.1),sign(),measured)
        y=np.where(coin(.1),coin(.46),y).astype(np.int8)
    if passive:
        return np.stack((x,e,measured,y),axis=1)
    # Design columns, measured sent form, received form for IV, recorded outcome.
    return np.stack((arm,measured,form,y),axis=2)


def ordinary():
    assert np.array_equal(GAPS[0],GAPS[1,::-1]) and GAPS[0].sum()==200
    a=np.stack([draw(i,False,-1) for i in range(1,11)])
    assert np.array_equal(a[1],a[3])
    assert np.all(abs(a[:,:,:3])==1) and set(np.unique(a[:,:,3]))=={0,1}
    np.save(D/'passive.npy',a)
    rows=[]
    for name,q in zip(NAMES,a):
        rows.append(dict(world=name,n=len(q),events=int(q[:,3].sum()),
                         sha256=hashlib.sha256(q.tobytes()).hexdigest()))
    (D/'passive.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS ten worlds, two exactly equal passive matrices,',a.shape)


def run_one(key):
    dest, w, stress = key
    path = Path(dest)/(f'r{w}_{stress}.npy')
    out = np.lib.format.open_memmap(path,mode='w+',dtype='i1',shape=(N,B,K,4))
    ct=0
    for i in range(N):
        a=draw(w,stress,i)
        assert np.all(np.sort(a[:,:,0],axis=1)==np.arange(K))
        assert np.all(abs(a[:,:,1])==1) and np.all(abs(a[:,:,2])<=1)
        assert np.all((a[:,:,3]==0)|(a[:,:,3]==1))
        assert not a[:,:,2][np.isin(a[:,:,0],[1,2,5])].any()
        out[i]=a
        ct+=int(a[:,:,3].sum())
    out.flush()
    return dict(world=w,stress=stress,reps=N,events=ct,
                counts=[N*B]*6,sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def experiment(dest):
    Path(dest).mkdir(exist_ok=True,parents=True)
    jobs=[(str(dest),w,s) for s in (0,1) for w in range(1,11)]
    with ProcessPoolExecutor(5) as pool:
        a=list(pool.map(run_one,jobs))
    assert len(set(q['sha256'] for q in a))==20
    (D/'assignments.json').write_text(json.dumps(a,indent=2)+'\n')
    print('PASS',len(a), 'world-setting combinations,',N*len(a),'runs,',N*len(a)*B*K,'rows')

if __name__=='__main__':
    import sys
    if len(sys.argv)==1: ordinary()
    else: experiment(sys.argv[1])
