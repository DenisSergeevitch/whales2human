"""Audit clearance and ascent as candidate endpoints on paired descending minutes."""
import hashlib
import sys
from collections import Counter
from datetime import UTC, datetime
from itertools import permutations
from pathlib import Path

import numpy as np
import rdata

FILES = (
    ('S148M/Manuscript_mtab_etab.Rd','966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'),
    ('S160W/Supplementary_data.Rdata','aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'))
GROUPS = (
    ('05_199a 05_199b 05_199c', '17_182a 17_182b', '17_186a 17_186b'),
    ('19_241a 19_241b', '19_244a 19_245a', '19_255b 19_255c', '19_259a 19_259b'))


def tracks(root,index):
    filename,pin = FILES[index]
    src = root/filename
    with src.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != pin:
            raise ValueError('Wrong source revision')
    archive = rdata.read_rda(src)
    frame = archive['mtab']
    if index:
        name,time,flag = 'ind','datetime','BUZZ_pres'
        frame['use'] = archive['fitBool_baseline']
    else:
        name,time,flag = 'Tag_ID','Start_UTC','nBUZZ'
        frame['use'] = frame.Session == 'Baseline'
    for names in GROUPS[index]:
        data = {}
        for k in names.split():
            tags = frame[frame[name] == 'sw'+k]
            a = tags[[time,'depth_first','Bathy_First',flag,'use']]
            clock,z,bathy,buzz,mask = a.to_numpy(dtype=float,na_value=np.nan).T
            t = np.rint(clock*10).astype(np.int64)
            assert np.all(abs(clock*10-t)<1e-4) and np.all(np.diff(t)==600)
            use = mask == 1
            if k.startswith('17_182'):
                use &= clock < datetime(2017,7,1,22,18,tzinfo=UTC).timestamp()
            if k.startswith('17_186'):
                use &= clock < datetime(2017,7,6,4,12,tzinfo=UTC).timestamp()
            valid = np.isfinite(buzz)
            assert min(buzz[valid])>=0 and (not index or max(buzz[valid])<=1)
            data[k] = t,z,-bathy,buzz,use,np.array(tags.index,dtype=int)
        yield data


def audit(data):
    drop = Counter()
    records = []
    for k,(t,z,h,b,m,row) in data.items():
        known = np.isfinite(h)
        c = h-z
        finite = np.isfinite(c)
        neg = np.flatnonzero(c < 0)
        worst = int(row[np.nanargmin(c)]) if len(neg) else '-'
        print('track', k, len(t), int(known.sum()), len(set(h[known])), int(finite.sum()),
              len(neg), int((c < -10).sum()), worst)
    for a,b in permutations(data,2):
        ta,za,_,buzz,ma,ra = data[a]
        tb,zb,hb,_,mb,rb = data[b]
        j = np.searchsorted(ta,tb-600,side='right')-1
        for i,u in enumerate(j):
            if u < 1 or i < 1 or tb[i]-ta[u] >= 1200:
                drop['history_or_clock'] += 1
                continue
            if not (ma[u-1:u+1].all() and mb[i-1:i+1].all()
                    and np.isfinite(za[u-1:u+1]).all() and np.isfinite(zb[i-1:i+1]).all()):
                drop['mask_or_depth'] += 1
                continue
            if not np.isfinite(buzz[u-1]):
                drop['missing_flag'] += 1
                continue
            if min(za[u],zb[i]) < 100:
                drop['shallow'] += 1
                continue
            if zb[i]-zb[i-1] < 5:
                drop['no_descent'] += 1
                continue
            if i+1 >= len(tb) or not mb[i+1] or not np.isfinite(zb[i+1]):
                drop['followup'] += 1
                continue
            records.append((a,int(ra[u]),b,int(rb[i]),int(rb[i+1]),int(buzz[u-1]>0),
                            int(tb[i]-ta[u]),*map(float,(zb[i],zb[i+1],hb[i],hb[i+1]))))
    total = (len(data)-1)*sum(len(v[0]) for v in data.values())
    assert len(records)+sum(drop.values()) == total
    print('flow', min(data), total, dict(drop))
    return sorted(records)


def describe(r):
    z,y,h,k = r[-4:]
    dz = y-z
    status = 'missing' if not np.isfinite(h+k) else 'fixed' if h==k else 'changed'
    c,d = h-z,k-y
    dc = d-c
    def stats(cut):
        if status == 'missing':
            return int(-dz>=cut), int(dz>=cut), 0,0,0,0,0
        return (int(-dz>=cut), int(dz>=cut), int(dc>=cut), int(-dz>=cut),
                int((dc>=cut)!=(-dz>=cut)), int(dz>=cut), int(dz>=cut and dc>=cut))
    return status,c,d,dz,dc,[stats(x) for x in (1,5,10)]


def show(day, rows):
    known = {}
    for r in rows:
        status,c,d,dz,dc,counts = describe(r)
        if c == c:
            known[r[2],r[3]] = c
        if d == d:
            known[r[2],r[4]] = d
        if '--cases' in sys.argv and day != 'total':
            print('case',day,*r[:7],status,*(f'{v:.9f}' for v in (c,d,dz,dc)))
    print('boundaries',day,len(known),sum(v<0 for v in known.values()),
          sum(v < -10 for v in known.values()))
    for cue in (0,1,'all'):
        subset = [r for r in rows if cue == 'all' or r[5] == cue]
        results = [describe(r) for r in subset]
        resid = [abs(dc+dz) for status,c,d,dz,dc,counts in results if status != 'missing']
        print('support',day,cue,len(subset),len({(r[2],r[3]) for r in subset}),
              *(sum(v[0]==key for v in results) for key in ('missing','fixed','changed')),
              f'{max(resid):.12g}' if resid else '-')
        for i,cut in enumerate((1,5,10)):
            sums = [sum(v[-1][i][k] for v in results) for k in range(7)]
            print('test',day,cue,cut,*sums)


if __name__ == '__main__':
    all_rows = []
    for index in (0,1):
        for data in tracks(Path(sys.argv[1]),index):
            rows = audit(data)
            show(min(data)[3:6],rows)
            all_rows.extend(rows)
    show('total',all_rows)
