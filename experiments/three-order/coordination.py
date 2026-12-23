"""Count and challenge period-three orders in the Dominica tag records."""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import argparse
import csv
import numpy as np
from openpyxl import load_workbook

CHECKS = {
    'Results.xlsx': 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29',
    'dswp-2014-2016-retagged-maor-2025.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
}
TAGS = 'dswp-2014-2016-retagged-maor-2025.csv'


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def book(path, sheet):
    wb = load_workbook(path, read_only=True, data_only=True)
    data = wb[sheet].values
    keys = next(data)
    for row in data:
        if row[0]:
            yield dict(zip(keys, row))
    wb.close()


def write(folder, name, fields, rows):
    with (folder / name).open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)


DIALOG = 'S01/sperm-whale-dialogues.csv'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
US = 1_000_000
N = 1999


@dataclass
class Call:
    line: int
    rec: str
    time: int   # microseconds
    role: int
    n: int
    dur: float
    gaps: tuple
    ipi: float = None
    conflict: bool = False


def fmt(x):
    return ' '.join(map(str, x))


def read_views(folder):
    for name, digest in {**CHECKS, DIALOG:
            '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'}.items():
        assert sha256((folder/name).read_bytes()).hexdigest() == digest
    for src, name in [('S19A', TAGS), ('S01', DIALOG)]:
        views = defaultdict(list)
        for i, r in enumerate(table(folder/name), 2):
            t = float(r['TsTo'])*US
            assert abs(t-round(t)) < 1e-4
            n = int(r['nClicks'])
            gaps = tuple(float(r[f'ICI{k}']) for k in range(1,n) if f'ICI{k}' in r)
            ipi = [float(r.get(f'IPI{k}') or 0) for k in range(1,5)]
            ipi = [x for x in ipi if 1 <= x <= 10]
            views[r['REC'][:6]].append(Call(i, r['REC'], round(t), int(r['Whale']), n,
                float(r['Duration']), gaps, median(ipi) if len(ipi)>=3 else None))
        for q in views.values():
            q.sort(key=lambda r:r.time)
            marks = sorted((round(t*1e7), j) for j,r in enumerate(q)
                           for t in (r.time/US + np.cumsum([0,*r.gaps])))
            for (a,i),(b,j) in zip(marks, marks[1:]):
                if i != j and b-a <= 20_000:
                    q[i].conflict = q[j].conflict = True
        yield src, views


def matrices(rows):
    t = np.array([x.time for x in rows])
    role = np.array([x.role for x in rows])
    rec = np.unique([x.rec for x in rows],return_inverse=True)[1]
    n = np.array([x.n for x in rows])
    return tuple(x[None,:] for x in (t,role,rec,n))


def windows(t,w,rec,n):
    """One view per matrix row. Keep every intervening mark and reject tied boundaries."""
    s = t.shape[1]-5
    ok = (t[:,5:]-t[:,:s] <= 10*US) & (n[:,:s]>=4)
    for k in range(1,6):
        ok &= ((n[:,k:k+s]>=4) & (rec[:,k:k+s]==rec[:,:s])
               & (t[:,k:k+s]>t[:,k-1:k+s-1]))
    ok[:,1:] &= t[:,1:s]>t[:,:s-1]
    ok[:,:-1] &= t[:,6:]>t[:,5:-1]
    same = ok.copy()
    for k in range(3):
        same &= ((w[:,k:k+s]==w[:,k+3:k+3+s])
                 & (w[:,k:k+s]!=w[:,k+1:k+1+s]))
    p = t[:,3:]-t[:,:-3]
    periods = [p[:,k:k+s] for k in range(3)]
    close = same & (30*(np.maximum.reduce(periods)-np.minimum.reduce(periods))<=sum(periods))
    return ok,same,close


def runs(b):
    pos = np.flatnonzero(b)
    if not len(pos):
        return 0,0
    return 1+int(np.sum(np.diff(pos)>5)), max(map(len,np.split(pos,np.flatnonzero(np.diff(pos)>1)+1)))+5


def controls(rows, rng, method):
    """Keep gap and arriving mark together, or permute labels at fixed times."""
    t,w,rec,n = [x[0] for x in matrices(rows)]
    group = defaultdict(list)
    for i,key in enumerate(zip(rec,w) if method=='pace' else rec):
        group[key].append(i)
    blocks = []
    for a in map(np.array,group.values()):
        if method=='labels':
            blocks.append(a)
        else:
            blocks.extend(np.split(a,1+np.flatnonzero(np.diff(t[a])>10*US)))
    results = []
    for start in range(0,N,100):
        m = min(100,N-start)
        ts,ws,rs,ns = [np.tile(x,(m,1)) for x in (t,w,rec,n)]
        for a in blocks:
            if method=='labels':
                if len(set(w[a]))>1:
                    ws[:,a] = rng.permuted(ws[:,a],axis=1)
            elif len(a)>2:
                idx = rng.permuted(np.tile(np.arange(1,len(a)),(m,1)),axis=1)
                ts[:,a[1:]] = t[a[0]] + np.cumsum(np.diff(t[a])[idx-1],axis=1)
                ns[:,a[1:]] = n[a[idx]]
                assert np.all(ts[:,a[-1]]==t[a[-1]])
        order = np.argsort(ts,axis=1,kind='stable')
        data = (np.take_along_axis(x,order,axis=1) for x in (ts,ws,rs,ns))
        ok,same,close = windows(*data)
        clusters, longest = zip(*(runs(x) for x in same))
        results.extend(zip(ok.sum(1), same.sum(1), close.sum(1), longest, clusters))
    return np.array(results)


def difference(g,h):
    """Worst gap discrepancy at the best contiguous alignment of the shorter train."""
    a,b = sorted((g,h),key=len)
    return min(max(abs(v-u) for u,v in zip(a,b[i:])) for i in range(len(b)-len(a)+1))


def receivers(views, selected, out):
    tags = {k:{x.line:x for x in views['sw078'+k]} for k in 'abc'}
    anchors = [range(1342,1347),range(1472,1477),[1492,1494,1495,1496,1497]]
    shifts = {k:median(tags[k][i].time-tags['c'][j].time for i,j in zip(block,anchors[-1]))
              for k,block in zip('abc',anchors)}
    assert shifts == {'a':2466886600, 'b':1242615700, 'c':0}
    data = []
    for i in sorted(selected):
        a = tags['a'][i]
        for k in 'bc':
            hits = []
            for j,b in tags[k].items():
                dt = (b.time-shifts[k])-(a.time-shifts['a'])
                if abs(dt)<=200000:
                    diff = [round((v-u)*1000,5) for u,v in zip(a.gaps,b.gaps)]
                    strict = a.n==b.n and max(map(abs,diff))<=2
                    hits.append((i,k,j,dt/1000,a.role,b.role,a.n,b.n,fmt(diff),
                               round(1000*(sum(b.gaps)-sum(a.gaps)),5),int(strict)))
            data.extend(hits or [(i,k,'','',a.role,'',a.n,'','','',0)])
    write(out,'receivers.csv','line_A tag line_other adjusted_ms role_A role_other n_A n_other '
          'gap_changes_ms span_change_ms match',data)
    print('078a starts, anchor shifts us, pairs within 200ms, matches',len(selected),shifts,
          sum(bool(r[2]) for r in data),sum(r[-1] for r in data))


def main(folder,out):
    summary,ledger,nulls = [],[],[]
    rng = np.random.default_rng(826)
    pooled = np.zeros((N, 2), dtype=np.int64)
    for src,views in read_views(folder):
        for tag,q in sorted(views.items()):
            split = 'dev' if tag in DEV else 'transfer' if tag=='sw103a' else 'inventory'
            if len(q)<6:
                summary.append((src,split,tag,len(q),*([0]*7),len(set(r.rec for r in q))))
                continue
            ok,b,c = [x[0] for x in windows(*matrices(q))]
            selected = set()
            for i in np.flatnonzero(b):
                a = q[i:i+6]
                assert all(len(r.gaps)==r.n-1 and min(r.gaps)>0 for r in a)
                selected.update(r.line for r in a)
                t = np.array([r.time for r in a])
                z = [r.ipi for r in a]
                pairs = [z[k::3] for k in range(3)]
                sep = ''
                if None not in z:
                    sep = int(all(abs(x-y)<=.15+1e-9 for x,y in pairs) and
                              min(abs(x-y) for x,y in combinations(map(median,pairs),2))>.30+1e-9)
                p = t[3:]-t[:3]
                ledger.append((src,tag,a[0].rec,fmt(r.line for r in a),fmt(r.role for r in a),
                    fmt(t/US),fmt(p/US),round(100*np.ptp(p)/np.mean(p),3),int(c[i]),
                    sum(dt/US<x.dur for x,dt in zip(a,np.diff(t))),int(any(r.conflict for r in a)),
                    sep,round(min(np.diff(t))*.0015,4),
                    round(1000*min(difference(x.gaps,y.gaps) for x,y in zip(a,a[1:])),4)))
            if tag=='sw078a' and src=='S01':
                receivers(views, selected, out)
            groups,longest = runs(b)
            observed = (ok.sum(), b.sum(), c.sum(), longest)
            summary.append((src,split,tag,len(q),*observed,groups,runs(c)[0],len(selected),len(set(r.rec for r in q))))
            if src=='S19A' and split!='inventory':
                print(tag, 'eligible, repeat, close, longest', *observed)
                for method in ('pace','labels'):
                    samples = controls(q,rng,method)
                    # Post-review summaries reuse the existing draws, with no new RNG calls.
                    if split == 'dev' and method == 'pace':
                        pooled += samples[:, [1, 4]]
                    for key,v,draws in zip(('eligible','repeat','close','longest'),observed,samples[:, :4].T):
                        lo,hi = np.quantile(draws,[.025,.975],method='inverted_cdf')
                        nulls.append((tag,method,key,v,round(draws.mean(),4),lo,hi,
                                      (1+sum(draws>=v))/(N+1)))
    write(out, 'pace_draws.csv', 'repeat clusters', pooled)
    write(out,'summary.csv','source split tag rows eligible repeat close longest clusters close_clusters '
          'unique_starts recordings',summary)
    write(out,'motifs.csv','source tag REC lines roles starts_s returns_s spread_pct close overlap_pairs '
          'click_conflict ipi_pass order_margin_m best_adjacent_gap_error_ms',ledger)
    write(out,'controls.csv','tag control statistic observed mean lo hi tail',nulls)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path)
    parser.add_argument('out',type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    main(args.inputs,args.out)
