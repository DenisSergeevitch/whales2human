"""Paired changes after treating crop edges on the fixed mono panel."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


mono = Path(sys.argv[3])
raw = mono.read_bytes()
if sha256(raw).hexdigest()!='9095f64e87274ca1d710dcbcc6ce7b42979c498860349f3c9c0ec7d555495e1f':
    raise ValueError('Expected the original #3306 mono script')
s = {}
exec(compile(raw.split(b'\nrecords = []')[0],str(mono),'exec'),s)
m = s['parent']
ref = s['checked'](mono.with_suffix('.csv').read_bytes(),
                   'bb2fa17f28e775e8482db8684782ae793d4809350e762cc764a30e5dfc016f87')
reference = {(r.pop('subset'),r.pop('panel')):r for r in csv.DictReader(ref.decode().splitlines())}


def evaluate(x,row,arm):
    pad = {'padtype':'line'} if arm=='line' else {}
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,320,147,**pad))
    t = m['detect'](y,24,960)
    edge = (t<=960)|(len(y)-1-t<=960)
    if arm=='trim':
        t = t[~edge]
    groups,stats = m['proposals'](y,t,None)
    gap = groups['inclusive','gap']
    rms = groups['inclusive','level']
    sums = Counter(clips=1,peaks=len(t),edge_before=int(edge.sum()),
                   edge_after=0 if arm=='trim' else int(edge.sum()),groups=len(gap),
                   large=0,blocked=0,cuts=stats['inclusive','level']['accepted'])
    for ix in gap:
        if len(ix)<8:
            continue
        sums['large']+=1
        loc = []
        for p in t[ix]:
            start = max(0,p-144)
            loc.append(start+np.argmax(abs(y[start:p+145])))
        sums['blocked']+=int(min(loc)<48 or max(loc)+144>len(y))
    assert len(rms)==len(gap)+sums['cuts']
    assert sums['cuts']<=sums['large']-sums['blocked']
    sums['blocked_clips'] = int(sums['blocked']>0)
    marks = np.rint((.5+s['a']['pattern'](row['ici']))*96000).astype(int)
    sums['eligible'] = int(s['screen'](marks))
    screened = [ix for ix in rms if s['screen'](t[ix])]
    for name,offset in [('nominal',0),('minus',-24000),('plus',24000)]:
        target = marks+offset
        links = m['align'](t,target)
        full = len(links)==len(target)
        sums[name+'_complete'] = int(full)
        for label,seq in [('gap',gap),('level',rms),('screen',screened)]:
            hit = full and any(set(ix)==set(links.values()) for ix in seq)
            assert hit==any(len(ix)==len(target) and max(abs(t[ix]-target))<=192 for ix in seq)
            sums[name+'_'+label] = int(hit)
    return sums


records = []
arms = ('original','line','trim')
for c,path in s['paths'].items():
    row = s['dc'][s['lines'][c]]
    ok = s['supported'](c,path,row)
    x,fs = m['sf'].read(path)
    assert fs==44100 and x.ndim==1
    counts = {arm:evaluate(x,row,arm) for arm in arms}
    base = counts['original']
    for v in counts.values():
        for key in ('complete','gap','level','screen'):
            diff = v['nominal_'+key]-base['nominal_'+key]
            v[key+'_gain'] = int(diff>0)
            v[key+'_loss'] = int(diff<0)
            v[key+'_gain_blocked'] = int(diff>0 and base['blocked']>0)
    records.append((row['date'],ok,counts))

out = []
for (subset,panel),expected in reference.items():
    for arm in arms:
        totals = Counter(dict.fromkeys(records[0][2][arm],0))
        for d,ok,r in records:
            if subset=='supported' and not ok:
                continue
            if panel in ('all','only_'+d) or (panel.startswith('omit_') and panel!='omit_'+d):
                totals.update(r[arm])
        if arm=='original':
            assert all(totals[k]==int(v) for k,v in expected.items())
        out.append(dict(subset=subset,panel=panel,arm=arm,**totals))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
