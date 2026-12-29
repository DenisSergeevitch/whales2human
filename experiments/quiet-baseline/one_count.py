"""Review sensitivity. Fit each count alone using the original training weights."""
from datetime import datetime,timezone
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from windows import data
from run import fit, group, pack, evaluate, bounds, display


def methods(train):
    cross=train[...,:9].reshape(*train.shape[:-1],3,3)
    both=fit(cross)
    last=cross[...,0,2]/cross[...,0,0]
    early=cross[...,1,2]/cross[...,1,1]
    zero=np.zeros_like(last)
    v=np.stack([both,np.stack([last,zero],axis=-1),
                np.stack([zero,early],axis=-1),np.stack([zero,zero],axis=-1)],axis=-2)
    return np.concatenate([-v,np.ones_like(v[...,0:1])],axis=-1)


def saving(mse):
    return 100*(1-mse[...,:3]/mse[...,3:])


def main():
    seasons=data()
    train=[c for c in seasons[2023] if c.state()=='keep']
    test=[c for y in [2022,2024] for c in seasons[y] if c.state()=='keep']
    assert {c.wk for c in test}.isdisjoint(c.wk for c in train)
    weeks=group(test)
    chunks=np.stack([pack(g) for g in weeks])
    tr=np.stack([pack(g) for g in group(train)])
    v=methods(tr.sum(0))
    print('weights 2023 joint / last alone / earlier alone',display(-v[:3,:2].ravel()))
    print('order joint / last alone / earlier alone / no adjustment')
    for label,cases in [('pooled',test),('2022',[c for c in test if c.year==2022]),
                        ('2024-25',[c for c in test if c.year==2024])]:
        block=pack(cases)
        mse,change,_=evaluate(block,v)
        print(label,'MSE',display(mse),'savings %',display(saving(mse)))
        print('onset %',display(change),'descriptive in-sample weights',display(-methods(block)[0,:2]))
    losses,_,_=evaluate(chunks.sum(0)-chunks,v)
    deleted=saving(losses)
    for i in np.flatnonzero(deleted[:,0]<5):
        first=datetime.fromtimestamp(weeks[i][0].wk*604800,timezone.utc).date()
        print('joint below 5% without week starting',first,'removed',len(weeks[i]),display(deleted[i]))
    print('deletions below 5%',*(deleted<5).sum(0),'of',len(weeks))
    rng=np.random.default_rng(327427)
    def resample(blocks):
        indices=rng.integers(len(blocks),size=(9999,len(blocks)))
        return blocks[indices].sum(axis=1)
    refits=methods(resample(tr))
    error,contrast,_=evaluate(resample(chunks),refits)
    a=saving(error)
    if not np.isfinite(a).all() or not np.isfinite(contrast).all():
        raise ValueError('Unsupported sample')
    difference=a[:,1]-a[:,0]
    print('last minus joint saving, 95% interval (pp)',display(bounds(difference)))
    print('better draws',int((difference>0).sum()),'of',len(a))
    print('draws below 5%',*(a<5).sum(0),'of',len(a))
    print('last alone, onset interval (%)',display(bounds(contrast[:,1])))
    print('earlier alone, onset interval (%)',display(bounds(contrast[:,2])))


if __name__=='__main__':
    main()
