"""Fit unconstrained spacing within a 33-frame causal response."""
from pathlib import Path
import csv
import sys
from types import FunctionType

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import align
from align import parent, np


def design(x):
    return np.lib.stride_tricks.sliding_window_view(np.pad(x,(32,0)),33)[:,::-1].copy()


def evaluate(case):
    direct,echo,other = case
    predictions = []
    for c in range(2):
        x = np.vstack([design(p[:,c]) for p in direct[:2]])
        y = echo[:2,:,c].reshape(-1)
        gram = x.T@x
        w = np.linalg.solve(gram+.001*np.trace(gram)/33*np.eye(33),x.T@y)
        predictions.append([np.convolve(p[:,c],w)[:len(p)] for p in direct[2:]])
    predicted = np.stack(predictions,axis=-1)
    return [np.mean([parent.local_scores(x,y)[1] for x,y in zip(predicted,z[2:])])
            for z in (echo,other)]


def scenes(donors,taps):
    def synthesize(patch,weights):
        return sum(parent.shift(patch,t)*w for t,w in zip(taps,weights.T))
    fn = parent.paired_scenes
    source = FunctionType(fn.__code__,dict(fn.__globals__,filter_window=synthesize))
    panels = {'fixed':{},'drift':{}}
    for panel,a,b,case in source(donors):
        assert case is not None
        panels[panel][a,b] = np.column_stack((align.evaluate(case)[:,0],evaluate(case)))
    return panels


def main(directory,manifest):
    if align.hashlib.sha256(manifest.read_bytes()).hexdigest()!=align.MANIFEST:
        raise ValueError('manifest')
    donors,_,_ = parent.inventory(directory,manifest)
    original = scenes(donors,parent.TAPS)
    rows = []
    for h in (6,5,7,'unequal'):
        taps = (0,4,13,19,32) if h=='unequal' else tuple(i*h for i in range(5))
        panels = original if h==6 else scenes(donors,taps)
        for panel,scores in panels.items():
            for row in align.summarize(panel,scores,original['fixed'],('aligned','dense')):
                rows.append(dict(spacing=h,**row))
    with (HERE/'dense.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
