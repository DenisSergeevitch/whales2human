"""Train exclusively from shams, freeze thresholds, score once; gzip CSV outputs."""
import csv
import gzip
import io
import json
import sys
from pathlib import Path
import numpy as np
from generate import (METHODS, PATHS, VARIANTS, T, scene, contrast, controls, grids, scan)


def gsave(path, fields, rows):
    with open(path, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as g, io.TextIOWrapper(g, encoding='utf-8', newline='') as t:
        writer = csv.writer(t, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def train(regime):
    maxima = np.empty((600, 4, 3))
    for i in range(600):
        _, ph, x = scene(0, regime, i)  # sham only
        for m, (w, tick) in enumerate(grids(ph)):
            v = contrast(x, w, tick)[0]
            maxima[i, :, m] = np.where(np.isfinite(v), np.abs(v), -np.inf).max(-1)
    theta = np.sort(maxima, axis=0)[570]
    if not np.all(np.isfinite(theta)):
        raise ValueError('Non-finite training cutoff')
    return maxima, theta


FIELDS = ('regime','scene','s','duration','direction','path','method',
          'nticks','valid','in_event','emitted_t','emitted_sign','outcome',
          'common_t','common_sign','common_outcome','maxabs_deg','peak_paired_deg')


def score(regime, theta):
    for i in range(900):
        s, ph, x = scene(1, regime, i)
        for m, (w, tick) in enumerate(grids(ph)):
            v = contrast(x, w, tick)
            for k, (d, sign) in enumerate(VARIANTS):
                response = (tick >= s) & (tick <= s+d)
                for p, path in enumerate(PATHS):
                    y = v[k, p]
                    finite = np.isfinite(y)
                    a = scan(y, tick, theta[p,m], s, d, sign)
                    common = a if p==3 else scan(y, tick, theta[3,m], s, d, sign)
                    peak = float(np.max(np.abs(y[finite]))) if np.any(finite) else None
                    mask = finite & np.isfinite(v[0, p]) & response
                    paired = (float(np.max(sign*(y-v[0,p])[mask])) if d and np.any(mask) else None)
                    yield (regime,i,s,d,sign,path,METHODS[m],len(tick),finite.sum(),
                           (finite & response).sum() if d else 0,*a,*common,peak,paired)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    print(controls(), flush=True)
    th, cal = [], []
    for r in (0,1):
        maxima, theta = train(r)
        th.append(theta)
        for i in range(600):
            for p, path in enumerate(PATHS):
                for m, method in enumerate(METHODS):
                    cal.append((r,i,path,method,float(maxima[i,p,m])))
    gsave(out/'calibration.csv.gz', ('regime','scene','path','method','sham_max'), cal)
    (out/'thresholds.json').write_text(json.dumps({str(r):{path:{
        method:float(th[r][p,m]) for m,method in enumerate(METHODS)}
        for p,path in enumerate(PATHS)} for r in (0,1)},indent=2)+'\n')
    for r in (0,1):
        gsave(out/f'held-{r}.csv.gz',FIELDS,score(r, th[r]))
    from summarize import write
    write(out)


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: python run.py OUTDIR')
    main(Path(sys.argv[1]))
