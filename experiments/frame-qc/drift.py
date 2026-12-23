"""Measure variation of the applied conversion. No attribution of its cause."""
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
audit = run_path(str(HERE/'audit.py'))
frame, angle, mapping, tr, unit = [audit[x] for x in ('frame', 'angle', 'mapping', 'tr', 'unit')]


def fit(x, y):
    # Kabsch fit for column vectors. x,y store the two observations as rows.
    u, _, vt = np.linalg.svd(tr(unit(y)) @ unit(x))
    u[:, :, -1] *= np.sign(np.linalg.det(u @ vt))[:, None]
    return u @ vt


def analyze(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    d = loadmat(path, squeeze_me=True)
    name, fs = path.name[:9], d['fs']
    n = min(int(len(d['p'])/fs), audit['RELEASE'].get(name[5:], 999999)-30)
    end = int(n*fs)
    ix = np.ceil(np.arange(n)*fs).astype(int)
    tag = np.stack((d['A'][:end], d['M'][:end]), axis=1)
    body = np.stack((d['Aw'][:end], d['Mw'][:end]), axis=1)
    C, geom, err = mapping(tag, body)
    good = geom & (err <= 1e-4)
    ok = good[ix]
    t, b = tag[ix], body[ix]
    R = np.full((n, 3, 3), np.nan)
    R[ok] = fit(t[ok], b[ok])
    disagreement = angle(C[ix[ok]], R[ok]).max()
    resid = np.linalg.norm(t[ok] @ tr(R[ok])-b[ok], axis=-1)/audit['norm'](b[ok])
    if disagreement > 1e-4 or resid.max() > 1e-4:
        raise ValueError((name, disagreement, resid.max()))
    step = angle(R[1:], R[:-1])
    walking = ok[1:] & ok[:-1] & (step > .01)
    starts, ends = np.flatnonzero(np.diff(np.r_[False, walking, False])).reshape(-1, 2).T
    runs = []
    for i, j in zip(starts, ends):
        if j-i >= 10:
            runs.append(dict(file=name, start_s=i, end_s=j, seconds=j-i, net=angle(R[i], R[j]),
                             path=step[i:j].sum(), peak_step=step[i:j].max(),
                             max_excursion=angle(R[i:j+1], R[i]).max(),
                             has_ge1=int(np.any(step[i:j] >= 1))))
    size = int(fs*40)
    idx = np.arange(1, n//40)*40
    finite = np.logical_and.reduce([np.isfinite(d[k][:end]) for k in ['head','roll','pitch','p']])
    passing = good & finite & (d['p'][:end] >= 10)
    idx = idx[passing[size:(len(idx)+1)*size].reshape(-1, size).all(axis=1)]
    drift = angle(C[ix[idx, None]+np.arange(size)], C[ix[idx, None]]).max(axis=1)
    ft, fb = frame(t)[0], frame(b)[0]
    stats, pairs = [], []
    for lag, offsets in [(10, [0, 10, 20]), (39, [0])]:
        i = (idx[:, None]+np.array(offsets)).ravel()
        j = i+lag
        raw, converted, change = [angle(x[i], x[j]) for x in [ft, fb, R]]
        delta = abs(converted-raw)
        assert (delta <= change+1e-4).all()
        table = pd.DataFrame(dict(file=name, lag=lag, start_s=i, tag_deg=raw,
                                  converted_deg=converted, map_deg=change, abs_delta=delta,
                                  varying=np.repeat(drift > .5, len(offsets))))
        pairs.append(table[table.varying])
        for varying in [False, True]:
            sub = table[table.varying == varying]
            peak = sub.loc[sub.abs_delta.idxmax()] if len(sub) else None
            stats.append(dict(file=name, lag=lag, varying=varying, n=len(sub),
                              ge1=(sub.abs_delta >= 1).sum(), max_delta=sub.abs_delta.max(),
                              max_map=sub.map_deg.max(), at=int(peak.start_s) if len(sub) else -1,
                              kabsch_deg=disagreement, kabsch_fit=resid.max()))
    return runs, stats, pairs


def main(src, out, panel):
    assert panel in ('early', 'later')
    out = out/panel
    out.mkdir(exist_ok=True, parents=True)
    runs, stats, pairs = [], [], []
    for name, digest, *_ in csv.reader((HERE/'files.tsv').read_text().splitlines(), delimiter='\t'):
        if (name[:8] <= 'sw15_090') == (panel == 'early'):
            r, s, p = analyze(src/name, digest)
            runs.extend(r)
            stats.extend(s)
            pairs.extend(p)
    drift = pd.DataFrame(runs, columns='file start_s end_s seconds net path peak_step max_excursion has_ge1'.split())
    stats = pd.DataFrame(stats)
    for label, df in [('drift_runs', drift), ('impact', stats), ('varying_pairs', pd.concat(pairs))]:
        df.to_csv(out/(label+'.csv'), index=False, float_format='%.12g')
    print(drift.groupby('file').agg({'seconds':['count','sum'],'net':'max'}))
    print(stats.groupby(['lag', 'varying']).agg({'n':'sum','ge1':'sum','max_delta':'max','max_map':'max'}))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
