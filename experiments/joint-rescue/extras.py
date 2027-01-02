"""Reproduce three distinct synthetic checks after training. No field data."""
import argparse
import json
import os
from pathlib import Path
from multiprocessing import Pool
import sys
for env in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[env] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from beam import detector
from instrument import synth, MODES
from legacy import features
from model import fit
import context

REPS = 5000


def order(p, tie):
    return np.lexsort((tie, -abs(p-.5)))


def keep(indices):
    mask = np.zeros(len(indices), bool)
    mask[indices[:4*len(indices)//5]] = True
    return mask


def scores(models, a, direction=None):
    out = {}
    for name in ('S','X','R'):
        clf, col, _ = models[name]
        data = direction if name == 'R' and direction is not None else a[:, col]
        out[name] = clf.predict_proba(data)[:,1]
    return out


def batch(key):
    tag, start = key
    x, delays, _ = zip(*(synth(tag,8,j) for j in range(start,start+12)))
    x = np.concatenate(x)
    tau = np.repeat(np.array(delays),2,axis=0)
    return np.column_stack((features(x), detector(x,tau)[0], detector(x,-tau)[0]))


def draw_nv(pred, ordered):
    # Whole pairs, stratified by condition and strength. Duplicates retain
    # their original tie key. Recompute the 80% selection in each draw.
    s, x, r = (pred[k].reshape(-1,2).astype(int) for k in ('S','X','R'))
    n = len(s)
    per = n//9
    d = np.column_stack(((1-s[:,1])*(r[:,1]-x[:,1]), s[:,0]*(r[:,0]-x[:,0])))
    sequences = []
    for k in ('X','R'):
        o = ordered[k]
        sequences.append([(j//2, (pred[k][j] != j%2).astype(int), len(j)*4//5)
                          for j in (o, o[o >= 16*per])])

    def totals(w):
        a,b = [np.array([np.repeat(e,w[ix])[:quota].sum()/quota for ix,e,quota in comp])
               for comp in sequences]
        return np.r_[w@d/n, a-b]

    observed = totals(np.ones(n,int))
    rng = np.random.default_rng(890522)
    offsets = per*np.arange(9)[:,None,None]+np.arange(2)[None,:,None]
    draws = np.empty((REPS,4))
    for j in range(REPS):
        draw = (2*rng.integers(0,per//2,size=(9,2,per//2))+offsets).ravel()
        draws[j] = totals(np.bincount(draw,minlength=n))
    names = ('joint_miss_reduction','joint_false_increase','gain80','gain_mix80')
    stats = {}
    for k, (name, threshold) in enumerate(zip(names, (0.,.01,.02,.02))):
        q = 1-.05/8 if k == 1 else .05/8
        edge = float(np.quantile(draws[:,k],q))
        valid = np.isfinite(draws[:,k]).all() and np.ptp(draws[:,k]) > 0
        stats[name] = dict(observed=float(observed[k]), q=q, bound=edge,
                           threshold=threshold, ok=bool(valid and
                           (edge < threshold if k == 1 else edge > threshold)))
    return stats


def nv_report(p):
    y = np.arange(len(p['S']))%2
    mode = np.arange(len(y))//2500
    assert len(y) == 22500
    tie = np.random.default_rng(291229).random(len(y))
    ordered = {k:order(v,tie) for k,v in p.items()}
    pred = {k:v >= .5 for k,v in p.items()}
    report = dict(bootstrap=draw_nv(pred,ordered))
    for policy in ('all','global80','within80'):
        calls = {}
        for k, o in ordered.items():
            t = np.ones(len(y),bool)
            if policy == 'global80':
                t = keep(o)
            if policy == 'within80':
                t[:] = False
                for m in range(9):
                    t[o[mode[o]==m][:2000]] = True
            calls[k] = np.where(t,pred[k],2)
        report[policy] = {}
        for m,name in enumerate([*MODES,'total']):
            subset = mode == m if m < 9 else mode >= 0
            # Each table is flattened by rows. S first, then X or R.
            # Codes: 0 negative, 1 positive, 2 abstain.
            tables = {}
            for k in ('X','R'):
                cell = 3*calls['S'] + calls[k]
                tables['S'+k] = {label:np.bincount(cell[subset & (y==z)],minlength=9).tolist()
                                 for z,label in enumerate(('background','target'))}
            report[policy][name] = tables
    return report


def nv(models, work):
    summary = {}
    for tag in 'NV':
        a = np.load(work/(tag+'_features.npy'),allow_pickle=False)
        assert a.shape == (22500,74) and np.isfinite(a).all()
        summary[tag] = nv_report(scores(models,a))
    return summary


def reallocate(p, column=2, rare=False, repeat=False):
    # Keep every positive of S. Rank the other windows by R, assigning
    # exactly as many extra positives as X did among S negatives.
    y = np.arange(len(p))%2
    pair = np.arange(len(p))//2
    use = ((y==0)|(pair%20<2)) if rare else np.ones(len(y),bool)
    s, x = p[:,0] >= .5, p[:,1] >= .5
    i = np.flatnonzero((~s)&use)
    idx = i[np.lexsort((np.random.default_rng(625713).random(len(i)),-p[i,column]))]
    k = int(x[idx].sum())
    base = s|x
    new = s.copy()
    new[idx[:k]] = True
    assert (use&base).sum() == (use&new).sum()
    assert ((new.astype(int)-base)*y*use).sum() == ((base.astype(int)-new)*(1-y)*use).sum()
    out = {}
    for sub,sel in [('all',use),('weak',use&(pair%2==0)),('strong',use&(pair%2==1))]:
        target,bg = sel&(y==1),sel&(y==0)
        def n(mask):
            return int(mask.sum())
        out[sub] = dict(n_sig=n(target),n_bg=n(bg),accepted_old=n(sel&base),
            accepted_new=n(sel&new),first_miss=n(target&~s),old_miss=n(target&~base),
            new_miss=n(target&~new),new_gains=n(target&new&~base),new_losses=n(target&~new&base),
            old_fp=n(bg&base),new_fp=n(bg&new))
    if repeat:
        assert len(y)==6000 and not rare and column == 2
        rng = np.random.default_rng(93715)
        rank,label = pair[idx],y[idx]
        old = label*x[idx]
        draws = np.empty(REPS)
        for t in range(REPS):
            ix = (rng.integers(0,1500,size=(2,1500))*2+np.arange(2)[:,None]).ravel()
            weight = np.bincount(ix,minlength=3000)[rank]
            size = int(weight@x[idx])
            draws[t] = (np.repeat(label,weight)[:size].sum()-weight@old)/3000
        edge = float(np.quantile(draws,.025))
        out['bootstrap'] = dict(point=(out['all']['old_miss']-out['all']['new_miss'])/3000,
                                lower=edge, passed=bool(edge>0 and np.ptp(draws)>0))
    return out


def rescue(models, mapper):
    data = {}
    for tag in 'NV':
        work = [(tag,i) for i in range(5000,8000,12)]
        a = np.concatenate(mapper(batch,work))
        assert a.shape == (6000,112) and np.isfinite(a).all()
        p = scores(models, a[:,:12], a[:,12:62])
        flip = models['R'][0].predict_proba(a[:,62:])[:,1]
        data[tag] = np.column_stack((p['S'],p['X'],p['R'],flip))
    data['pooled'] = np.concatenate(list(data.values()))
    return {tag:dict(normal=reallocate(p,repeat=tag!='pooled'),
                     rare=reallocate(p,rare=True), flipped=reallocate(p,column=3))
            for tag,p in data.items()}


def history_report(models, h, a, metadata):
    short = scores(models, a[:,:12], a[:,12:62])
    y = np.arange(len(a))%2
    mode = np.arange(len(a))//1000
    assert len(y) == 4000
    for p in short.values():
        assert np.array_equal(p[::2],p[1::2])
        assert ((p >= .5) != y).sum() == len(y)//2
    # In every grid phase, the first pulse is outside a one-frame history
    # and inside the last eight frames, assuming all preceding frames exist.
    for span in np.unique(metadata[:,0]):
        distance = span + np.arange(4096)
        assert np.all((4096 <= distance) & (distance < 32768))
    p = h.predict_proba(a[:,62:])[:,1]
    d = p[1::2]-p[::2]
    error = (p >= .5) != y
    swapped = (p.reshape(-1,2)[:,::-1].ravel() >= .5) != y
    assert swapped.sum() + error.sum() == len(y)
    loss = error.reshape(-1,2).mean(axis=1)
    rng = np.random.default_rng(862313)
    draw = rng.integers(0,500,(REPS,4,500),dtype=np.int32)+np.arange(4,dtype=np.int32)[None,:,None]*500
    boost = .5-loss[draw].mean(axis=(1,2))
    edge = float(np.quantile(boost,.025))
    result = dict(n=len(y),risk=float(error.mean()),lower_gain=edge,ok=bool(edge>.02 and np.ptp(boost)>0),
                  wins=int((d>0).sum()),ties=int((d==0).sum()),losses=int((d<0).sum()),
                  swapped_risk=float(1-error.mean()))
    masks = {k:mode==j for j,k in enumerate(context.MODES)}
    masks.update(total=mode>=0, weak=(np.arange(len(y))//2)%2==0,
                 under700ms=np.repeat(metadata[:,0]<11200,2), over700ms=np.repeat(metadata[:,0]>11200,2))
    tie = np.random.default_rng(1287).random(len(y))
    tables = {}
    for k,v in {**short,'H':p}.items():
        # Short methods must take the entire pair when breaking ties.
        step = 1 if k=='H' else 2
        value, key, group = v[::step], tie[::step], mode[::step]
        accept = dict(all=np.ones(len(value),bool), global80=keep(order(value,key)),
                      within80=np.concatenate([keep(order(value[group==j],key[group==j])) for j in range(4)]))
        cells = 2*y+(v>=.5)
        for policy,t in accept.items():
            use = np.repeat(t,step)
            tables[k+'_'+policy] = {sub:np.bincount(cells[use&mask],minlength=4).tolist()
                                     for sub,mask in masks.items()}
    return dict(summary=result, tn_fp_fn_tp=tables)


def history(models, mapper):
    e,_ = context.build('E',mapper)
    h = HGB(learning_rate=.08,max_iter=75,max_leaf_nodes=9,min_samples_leaf=65,
            l2_regularization=1.,early_stopping=False,random_state=20261229).fit(e[:,62:],np.arange(len(e))%2)
    return {tag:history_report(models,h,*context.build(tag,mapper)) for tag in 'QW'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('check',choices=['all','nv','rescue','history'])
    parser.add_argument('--work',type=Path,required=True)
    parser.add_argument('--jobs',type=int,default=1)
    args = parser.parse_args()
    if not __debug__ or args.jobs < 1:
        parser.error('Use a positive job count and run without -O')
    models = fit(args.work)
    selected = ('nv','rescue','history') if args.check == 'all' else [args.check]
    results = {}
    if 'nv' in selected:
        results['nv'] = nv(models,args.work)
    if 'rescue' in selected or 'history' in selected:
        with Pool(args.jobs) as pool:
            if 'rescue' in selected:
                results['rescue'] = rescue(models,pool.map)
            if 'history' in selected:
                results['history'] = history(models,pool.map)
    print(json.dumps(results,sort_keys=True,allow_nan=False))


if __name__ == '__main__':
    main()
