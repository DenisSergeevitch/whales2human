"""One horizontal rotation across marks, removing each recorded angle."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
LIMIT = 1.605


def summarize(err, groups):
    def stats(x):
        worst = x.max(axis=1)
        n = (x <= LIMIT).sum(axis=1)
        i = worst.argmin()
        return worst[i], n[i], n.max()

    loss, at_min, best = stats(err)
    omitted = [stats(err[:, ~g]) for g in groups]
    minima, cover, maxima = zip(*omitted)
    return dict(marks=err.shape[1], minimax_m=f'{loss:.6f}', at_minimax=at_min,
                max_inside=best, omit_min_m=f'{min(minima):.6f}',
                omit_max_m=f'{max(minima):.6f}', omit_at_minimax_low=min(cover),
                omit_at_minimax_high=max(cover), omit_inside_low=min(maxima),
                omit_inside_high=max(maxima),
                omit_pass=sum(x <= LIMIT for x in minima))


def main(root, folder=HERE):
    load = runpy.run_path(str(folder/'axis.py'))['load']
    r, target, head, pitch, labels = load(root)
    assert r.shape == (70,3) and target.shape == head.shape == pitch.shape == (70,)
    assert all(np.isfinite(v).all() for v in (r, target, head, pitch))
    labels = np.asarray(labels)
    groups = [labels == x for x in np.unique(labels)]
    assert len(groups) == 16 and sum(g.sum() for g in groups) == 70
    grid = np.deg2rad(np.arange(3600)/10)[:, None]
    fixed = np.abs(np.linalg.norm(r - [5.,0.,0.], axis=1)-target)
    assert fixed.max() <= LIMIT
    rows = [dict(mode='fixed', sign=0, **summarize(fixed[None,:], groups))]
    for mode in ('full', 'heading', 'pitch'):
        h = head if mode != 'pitch' else np.zeros_like(head)
        p = pitch if mode != 'heading' else np.zeros_like(pitch)
        x = r[:,0]-5*np.cos(p)*np.cos(h+grid)
        y = r[:,1]-5*np.cos(p)*np.sin(h+grid)
        for sign in (-1, 1):
            z = r[:,2]-5*sign*np.sin(p)
            err = np.abs(np.sqrt(x*x+y*y+z*z)-target)
            rows.append(dict(mode=mode, sign=sign, **summarize(err, groups)))
    with (HERE/'parts.csv').open('w', newline='') as h:
        out = csv.DictWriter(h, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
