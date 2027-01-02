"""Recompute the Steer table. Share timing.build only, score without steer."""
from pathlib import Path
from multiprocessing import Pool
import math
import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing

if not __debug__:
    raise RuntimeError("Enable assertions")
timing.CAL, timing.TEST, timing.SHIFTS = 29126901, 29126902, 29126903
D = np.cumsum([[35,45,55], [65,55,45], [42,48,52], [58,52,48]], axis=1)*16
w = math.pi*17/40
u = np.arange(-7,8)
p = np.cos(w*u+.012*u*u)*np.exp(-u*u/24.5)
a, b = [np.add.outer(rows.ravel(), np.arange(585,906)).ravel() for rows in [D[::2],D[1::2]]]
edges = coo_matrix((np.ones(len(a)), (a,b)), shape=(4080,4080))
_, idx = connected_components(edges, directed=False)
counts = np.bincount(idx)
order = np.argsort(idx)
begins = np.cumsum(counts)-counts
den = np.sqrt(np.convolve(1/counts[idx], p[::-1]**2, 'valid'))
slopes = np.array([0.,-.15,.15,-.30,.30])[:,None]
rot = np.exp(1j*w*slopes*(np.arange(4)-1.5))
coeff = np.column_stack((rot.real, rot.imag))
grid = np.arange(-20,21)


def scores(raw):
    """Apply five real phase rotations by a matrix on analytic components."""
    periods = []
    for k in range(4):
        channel = np.pad(raw[:,k].astype(float), ((0,0), (1,0)))
        periods.append(np.lib.stride_tricks.sliding_window_view(channel[:,k:k+4082], 3, axis=1))
    v = np.stack(periods,axis=1)
    parts = np.concatenate((v[...,1], (v[...,2]-v[...,0])/(2*math.sin(w))),axis=1)
    # Calculate endpoints independently on every row (including hybrids).
    prefix = (coeff @ parts[:,:,:512])/2
    rms = np.linalg.norm(prefix, axis=2)/math.sqrt(512)
    first_last = parts[:,:,613:858]+parts[:,:,3813:4058]
    endpoints = (coeff @ (np.lib.stride_tricks.sliding_window_view(first_last,15,axis=2) @ p))/2
    # shape needed: for each slope, add the channel template responses
    best = (endpoints.max(axis=2)/rms).argmax(axis=1)
    row = np.arange(len(raw))
    out = []
    for slope in [np.zeros(len(raw),int),best]:
        x = np.einsum("nk,nki->ni",coeff[slope],parts)/2
        e = endpoints[row,slope]
        t = np.sort(np.argsort(-e,kind='stable')[:,:3],axis=1)
        rel = t[:,:,None,None,None]+613+D[:,:,None]+grid
        r = rms[row,slope]
        folded = np.add.reduceat(x[:,order],begins,axis=1)[:,idx]/counts[idx]
        def scan(z):
            return np.lib.stride_tricks.sliding_window_view(z,15,axis=1) @ p
        freq = scan(folded)/den
        batch = row[:,None,None,None,None]
        gate = freq[batch,rel[:,:,::2]].max(-1).sum(-1).max((1,2))/r
        raw_peaks = scan(x)[batch,rel].max(-1)
        winners = raw_peaks.max(axis=2)
        origin = np.argmax(e[row[:,None],t]+winners.sum(axis=2),axis=1)
        votes = raw_peaks[row,origin].argmax(axis=1)
        label = np.where(np.ptp(votes,axis=1)==0,votes[:,0],-1)
        scale = np.linalg.norm(p)*r
        out.append(np.array([gate,label,winners[row,origin].min(axis=1)/scale,
                             winners.max(axis=(1,2))/scale]).T)
    return np.stack(out,axis=1)


def task(job):
    mode, i, seed = job
    x = timing.build(mode,i,seed)[:30]
    return scores(x)


def main():
    with Pool(3) as pool:
        def replay(seed,n):
            return np.array(pool.map(task, [(m,i,seed) for m in range(4) for i in range(n)], 10))
        cal = replay(timing.CAL,1000)
        data = replay(timing.TEST,4000)
    lines = (HERE/'steer.txt').read_text().splitlines()
    labels = []
    print("Post hoc: method family subset n | gate pair, gate + votes, "
          "gate + votes + floor, votes + floor without gate")
    estimates = {}
    for j in range(2):
        cut, floor = [np.partition(cal[:,:,j,col].max(1),pos)[pos] for col,pos in [(0,3919),(3,3799)]]
        report = lines[j+1].split()
        np.testing.assert_allclose([cut,floor],list(map(float,report[1:3])),atol=5.1e-10,rtol=0)
        g,lab,weak,_ = data[:,:,j].transpose(2,0,1)
        y = lab.copy()
        y[weak<=floor] = -1
        y[g<=cut] = -2
        labels.append(y)
        c = [np.sum((y[:,:2]>level).any(1)) for level in [-2,-1]]
        assert c == list(map(int,report[3:]))
        estimates['control'] = c[0]/16000
        # Diagnostic only, picked after seeing the primary outcome.
        # Hard modes 1 and 2 have an alternating low/high amplitude schedule.
        for f, name in enumerate(('W2','P5')):
            sel = slice(2+2*f,4+2*f)
            accepted = (g[:,sel]>cut).all(1)
            votes = (lab[:,sel] == [2*f,2*f+1]).all(1)
            safe = votes & (weak[:,sel]>floor).all(1)
            for i, sub in enumerate(('low','high')):
                rows = slice(4000+i,12000,2)
                print(report[0],name,sub,4000,*(mask[rows].sum() for mask in
                      [accepted,accepted & votes,accepted & safe,safe]))
    valid = True
    for f,family in enumerate(['W2','P5']):
        pos = next(i for i,s in enumerate(lines) if s.startswith(family+' subset'))
        modes = np.repeat(np.arange(4),4000)
        for key in ['all','difficult','0','1','2','3','omit0','omit1','omit2','omit3']:
            if key=='all':
                keep = modes>=0
            elif key=='difficult':
                keep = np.isin(modes,[1,2])
            else:
                keep = (modes==int(key[-1])) ^ key.startswith('omit')
            right, summary = [], []
            for y in labels:
                z = y[keep]
                left,rightward = z[:,2+2*f:4+2*f].T
                hits = (left==2*f) & (rightward==2*f+1)
                right.append(hits)
                switch = np.count_nonzero((left==-2) != (rightward==-2))
                no_left, no_right = left<0, rightward<0
                wrong = ((~no_left & (left!=2*f)) | (~no_right & (rightward!=2*f+1))).sum()
                mix,omit = [(z[:,i+6*f:i+6*f+6]>=0).sum() for i in [6,18]]
                summary.extend([switch, (~no_left & no_right).sum(), (~no_right & no_left).sum(),
                                (no_left & no_right).sum(), wrong, mix, omit])
            wins = np.count_nonzero(right[1] & ~right[0])
            losses = np.count_nonzero(right[0] & ~right[1])
            row = [keep.sum(),right[0].sum(),right[1].sum(),wins,losses]+summary
            expected = next(s for s in lines[pos+1:] if s.startswith(key+' '))
            assert row == list(map(int,expected.split()[1:])), (family,key)
            if key=='difficult':
                estimates[family+'_gain'] = (wins-losses)/8000
            if key=='all':
                valid &= switch==0
                for name,val in [('both', hits.mean()), ('one', np.mean(no_left!=no_right)),
                                 ('wrong', wrong/16000), ('mixed', mix/96000), ('omitted', omit/96000)]:
                    estimates[family+'_'+name]=val
    assert len(estimates)==13
    for key,est in estimates.items():
        margin = math.sqrt(math.log(13/.05)/32000)
        if key.endswith('_gain'):
            bound, passed = est-math.sqrt(8)*margin, est-math.sqrt(8)*margin>=.02
        elif key.endswith('_both'):
            bound, passed = est-margin, est-margin>=.50
        else:
            bound, passed = est+margin, est+margin<=.05
        line = next(s.split() for s in lines if s.startswith(key+' '))
        assert (line[1],line[3],line[4])==(f"{est:.6f}",f"{bound:.6f}",str(passed))
        valid &= passed
    assert str(valid)==lines[-1].split()[-1]
    print('PASS: 4 cutoffs, 20 subsets, 13 bounds, decision',valid)


if __name__ == '__main__':
    main()
